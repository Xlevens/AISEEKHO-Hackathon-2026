import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

try:
    from groq import Groq
except ImportError:
    print("Please install the groq package: pip install groq")
    sys.exit(1)

from db_models import Database
from google_maps_handler import GoogleMapsHandler


MODEL = "llama-3.3-70b-versatile"
db = Database()

groq_api_key = os.environ.get("GROQ_API_KEY")
maps_api_key = os.environ.get("GOOGLE_MAPS_API_KEY")

client = Groq(api_key=groq_api_key) if groq_api_key else None
maps_handler = GoogleMapsHandler(maps_api_key) if maps_api_key else None


class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

KNOWN_LOCATION_COORDS = {}
SERVICE_KEYWORDS = {
    "ac technician": ["ac technician", "ac tech", "air conditioner", "ac repair", "ac service", "ac"] ,
    "electrician": ["electrician", "electric", "wiring", "electrical"],
    "plumber": ["plumber", "plumbing", "pipe", "drain"],
    "tutor": ["tutor", "tuition", "teacher", "home tutor"],
    "beautician": ["beautician", "beauty", "salon", "makeup"],
}


def print_agent_trace(agent_name: str, action: str, details: str, color: str = Colors.OKCYAN) -> None:
    print(f"\n{color}{Colors.BOLD}[AGENT: {agent_name}]{Colors.ENDC} {action}")
    print(f"{color}-> {details}{Colors.ENDC}")
    time.sleep(0.8)


def get_google_maps_link(provider: Dict) -> str:
    return f"https://www.google.com/maps?q={provider['latitude']},{provider['longitude']}"


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s-]", " ", str(text).lower())).strip()


def _flatten_service_tokens() -> set:
    tokens = set()
    for canonical, aliases in SERVICE_KEYWORDS.items():
        tokens.update(_normalize(canonical).split())
        for alias in aliases:
            tokens.update(_normalize(alias).split())
    return tokens


def _extract_location_from_text(text: str) -> str:
    """Extract likely location phrase from free text input."""
    normalized_text = _normalize(text)
    if not normalized_text:
        return ""

    service_tokens = _flatten_service_tokens()

    # Extract quoted location first if user explicitly quoted it.
    quoted = re.search(r'"([a-z0-9\s-]{3,80})"', normalized_text)
    if quoted:
        return quoted.group(1).strip(" ,-.")

    # Fallback: capture text after common location indicators.
    patterns = [
        r"(?:in|at|near|around|from)\s+([a-z0-9\s-]{3,80})",
        r"(?:mein|main|me|par)\s+([a-z0-9\s-]{3,80})",
        r"([a-z0-9\s-]{3,80})\s+(?:mein|main|me|par)\b",
    ]
    stop_words = {
        "today", "tomorrow", "kal", "aaj", "night", "morning", "evening",
        "subah", "shaam", "raat", "am", "pm", "baje", "bajay", "bj",
        "i", "need", "mujhe", "chahiye", "please", "book", "booking",
        "for", "with", "on", "by", "the", "a", "an", "in", "at", "near", "around", "from", "mein", "main", "me", "par",
    }

    def clean_location_candidate(candidate: str) -> str:
        candidate = candidate.strip(" ,-.")
        if not candidate:
            return ""

        words = candidate.split()
        cleaned_words = []
        for word in words:
            if word in stop_words:
                if cleaned_words:
                    break
                continue
            if word in service_tokens:
                if cleaned_words:
                    break
                continue
            # Break on specific time formats like 10:30, 10am, but NOT on simple numbers like 6
            # which could be block numbers. If it's just 1-12, we rely on time indicator words to break.
            if re.fullmatch(r"\d{1,2}:\d{2}(am|pm)?", word) or re.fullmatch(r"\d{1,2}(am|pm)", word):
                break
            cleaned_words.append(word)

        while cleaned_words and cleaned_words[0] in stop_words:
            cleaned_words.pop(0)

        return " ".join(cleaned_words[:10]).strip()

    for pattern in patterns:
        match = re.search(pattern, normalized_text)
        if not match:
            continue

        location = clean_location_candidate(match.group(1))
        if location:
            return location

    # Final fallback: remove service/time filler and keep remaining place-like text.
    residual = f" {normalized_text} "
    removable_phrases = [
        "day after tomorrow", "tomorrow", "today", "next day", "morning", "evening", "night",
        "subah", "shaam", "raat", "kal", "aaj", "baje", "bajay", "bj",
        "in", "at", "near", "around", "from", "mein", "main", "me", "par",
        "i", "need", "mujhe", "chahiye", "please", "book", "booking", "for", "with", "on", "by",
        "the", "a", "an",
    ]
    for phrase in sorted(removable_phrases, key=len, reverse=True):
        residual = residual.replace(f" {phrase} ", " ")

    residual = re.sub(r"\b\d{1,2}(:\d{2})?\s*(am|pm)?\b", " ", residual)
    for token in service_tokens:
        residual = re.sub(rf"\b{re.escape(token)}\b", " ", residual)
    residual = re.sub(r"\s+", " ", residual).strip(" ,-.")

    if residual and len(residual.split()) <= 10:
        return residual

    return ""


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    import math

    r = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    return r * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def _service_key(user_service: str) -> str:
    normalized = _normalize(user_service)
    for canonical, aliases in SERVICE_KEYWORDS.items():
        if canonical in normalized:
            return canonical
        if any(alias in normalized for alias in aliases):
            return canonical
    return normalized


def normalize_booking_datetime(user_input: str, extracted_time: str = "", extracted_location: str = "") -> Dict[str, str]:
    """Normalize Urdu/Roman Urdu/English date and time into date + 24h time."""
    text = f"{user_input} {extracted_time}".lower()
    today = datetime.now().date()
    time_text = text

    # Remove known location fragments so numbers like "G-13" or "Block 6" are
    # not mistaken for appointment times.
    if extracted_location:
        time_text = time_text.replace(_normalize(extracted_location), " ")
        time_text = time_text.replace(extracted_location.lower(), " ")

    booking_date = today
    if any(keyword in text for keyword in ["day after tomorrow", "parson", "parso"]):
        booking_date = today + timedelta(days=2)
    elif any(keyword in text for keyword in ["kal", "tomorrow", "next day"]):
        booking_date = today + timedelta(days=1)
    elif any(keyword in text for keyword in ["aaj", "today"]):
        booking_date = today

    hour = None
    minute = 0
    meridian = None

    # Prefer explicit meridian times like 6pm over stray numbers in location names.
    match = re.search(r'(?<!\d)(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)\b', time_text)
    if not match:
        match = re.search(r'(?<!\d)(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.|baje|bajay|bj)?', time_text)
    if match:
        hour = int(match.group(1))
        if match.group(2):
            minute = int(match.group(2))

        token = (match.group(3) or "").replace(".", "")
        if token in {"am"}:
            meridian = "am"
        elif token in {"pm"}:
            meridian = "pm"
        elif any(keyword in time_text for keyword in ["subah", "subha", "morning"]):
            meridian = "pm" if hour == 12 else "am"
        elif any(keyword in time_text for keyword in ["shaam", "evening", "raat", "night"]):
            meridian = "pm"
        else:
            meridian = "pm" if hour == 12 else None

        if meridian == "pm" and hour < 12:
            hour += 12
        elif meridian == "am" and hour == 12:
            hour = 0

        time_24h = f"{hour:02d}:{minute:02d}"
        display_time = datetime.strptime(time_24h, "%H:%M").strftime("%I:%M %p").lstrip("0")
    else:
        time_24h = ""
        display_time = ""

    return {
        "booking_date": booking_date.isoformat(),
        "booking_time_24h": time_24h,
        "display_time": display_time,
    }


def _fallback_extract_intent(user_input: str) -> Dict:
    text = _normalize(user_input)
    service = None
    for canonical, aliases in SERVICE_KEYWORDS.items():
        if any(alias in text for alias in aliases):
            service = canonical
            break

    location = _extract_location_from_text(user_input)

    normalized = normalize_booking_datetime(user_input, "", location)
    missing_parts = [
        None if service else "service",
        None if location else "location",
        None if normalized["booking_time_24h"] else "time",
    ]
    missing_info = ", ".join(part for part in missing_parts if part)
    return {
        "service": service or "",
        "location": location,
        "time": normalized["display_time"],
        "is_complete": bool(service and location and normalized["booking_time_24h"]),
        "missing_info": missing_info,
        **normalized,
    }


def _resolve_location_coordinates(location: str) -> Optional[Tuple[float, float]]:
    location_text = _normalize(location)
    if not location_text:
        return None

    if maps_handler:
        geocoded = maps_handler.geocode_address(location)
        if geocoded.get("success"):
            return float(geocoded["latitude"]), float(geocoded["longitude"])
        else:
            print_agent_trace(
                "DiscoveryAgent",
                "Google Maps API Error:",
                geocoded.get("error", "Unknown error"),
                Colors.WARNING,
            )
    else:
        print_agent_trace(
            "DiscoveryAgent",
            "Google Maps API Missing:",
            "GOOGLE_MAPS_API_KEY environment variable is not set. Cannot search location on Google Maps.",
            Colors.WARNING,
        )

    for provider in db.get_all_providers():
        address = _normalize(provider.get("address", ""))
        if address and (location_text in address or address in location_text):
            return float(provider["latitude"]), float(provider["longitude"])

    return None


def extract_intent(user_input: str) -> Dict:
    print_agent_trace("IntentExtractor", "Analyzing natural language input...", f"Input: '{user_input}'", Colors.OKBLUE)

    if client is None:
        result = _fallback_extract_intent(user_input)
        print_agent_trace("IntentExtractor", "Extracted Information:", json.dumps(result, indent=2), Colors.OKBLUE)
        return result

    system_prompt = """
    You are an intent extraction agent for a service booking system. Extract the following from the user's request:
    - service: the type of service needed (e.g., 'ac technician', 'electrician', 'plumber')
    - location: the requested location (e.g., 'G-13', 'PECHS Block 6')
    - time: the requested time (e.g., 'kal subah', 'tonight at 8')
    Respond ONLY in valid JSON format: {"service": "...", "location": "...", "time": "...", "is_complete": true/false, "missing_info": "..."}
    If location or time or service is missing or unclear, set is_complete to false and missing_info to what is missing.
    """

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        result = json.loads(response.choices[0].message.content)
    except Exception as exc:
        print(f"{Colors.WARNING}LLM extraction failed, using fallback parser: {exc}{Colors.ENDC}")
        result = _fallback_extract_intent(user_input)

    # If LLM misses or truncates location, recover from raw user text.
    extracted_location = str(result.get("location", "")).strip()
    recovered_location = _extract_location_from_text(user_input)
    if not extracted_location and recovered_location:
        result["location"] = recovered_location
    elif extracted_location and recovered_location:
        normalized_llm_location = _normalize(extracted_location)
        normalized_recovered_location = _normalize(recovered_location)
        # Prefer richer user phrase when LLM returns a shorter subset.
        if (
            normalized_llm_location in normalized_recovered_location
            and len(normalized_recovered_location) > len(normalized_llm_location)
        ):
            result["location"] = recovered_location

    normalized = normalize_booking_datetime(user_input, result.get("time", ""), str(result.get("location", "")))

    result["booking_date"] = normalized["booking_date"]
    result["booking_time"] = normalized["booking_time_24h"]
    result["booking_time_display"] = normalized["display_time"]

    if not str(result.get("location", "")).strip():
        result["is_complete"] = False
        missing = result.get("missing_info", "")
        result["missing_info"] = (missing + ", location").strip(", ") if missing else "location"

    if not result.get("booking_time"):
        result["is_complete"] = False
        missing = result.get("missing_info", "")
        result["missing_info"] = (missing + ", time").strip(", ") if missing else "time"

    print_agent_trace("IntentExtractor", "Extracted Information:", json.dumps(result, indent=2), Colors.OKBLUE)
    return result


def discover_providers(intent: Dict) -> List[Dict]:
    service = _service_key(str(intent.get("service", "")))
    location = str(intent.get("location", "")).strip()
    radius_km = float(intent.get("radius_km", 5.0) or 5.0)

    print_agent_trace(
        "DiscoveryAgent",
        "Searching for nearby providers...",
        f"Service: '{service}' near '{location}' within {radius_km} km",
        Colors.OKCYAN,
    )

    coords = _resolve_location_coordinates(location)
    if coords:
        latitude, longitude = coords
        print_agent_trace(
            "DiscoveryAgent",
            "Location Resolved:",
            f"{location} -> ({latitude}, {longitude})",
            Colors.OKCYAN,
        )
        matched = db.get_providers_by_service_near_location(service, latitude, longitude, radius_km=radius_km)
    else:
        print_agent_trace(
            "DiscoveryAgent",
            "Location Not Resolved:",
            "Falling back to service-only search because coordinates were unavailable.",
            Colors.WARNING,
        )
        matched = db.get_providers_by_service(service)
        matched = [p for p in matched if p.get("available")]
        matched.sort(key=lambda item: -float(item.get("rating", 0)))

    print_agent_trace(
        "DiscoveryAgent",
        "Query Results:",
        f"Found {len(matched)} provider(s) matching the service and radius criteria.",
        Colors.OKCYAN,
    )
    return matched


def rank_and_select(providers: List[Dict], intent: Dict) -> Optional[Dict]:
    print_agent_trace(
        "MatchingAgent",
        "Applying ranking algorithm...",
        "Criteria: within radius first, then highest rating, then nearest distance",
        Colors.WARNING,
    )

    if not providers:
        print_agent_trace("MatchingAgent", "Decision:", "No providers found for the requested service/location.", Colors.WARNING)
        return None

    available_providers = [p for p in providers if p.get("available")]
    if not available_providers:
        print_agent_trace("MatchingAgent", "Decision:", "Found providers but none are currently available.", Colors.WARNING)
        return None

    ranked = sorted(
        available_providers,
        key=lambda item: (-float(item.get("rating", 0)), float(item.get("distance_km", 9999))),
    )
    best = ranked[0]

    distance_text = f" within {best['distance_km']} km" if best.get("distance_km") is not None else ""
    reasoning = (
        f"Selected '{best['name']}' because it is the highest rated available provider{distance_text}. "
        f"Rating: {best['rating']}."
    )
    print_agent_trace("MatchingAgent", "Best Match Found:", reasoning, Colors.WARNING)
    return best


def simulate_booking(provider: Dict, intent: Dict) -> str:
    service_type = intent.get("service", "Service")
    booked_time = intent.get("booking_time", "10:00") or "10:00"
    booked_date = intent.get("booking_date", datetime.now().strftime("%Y-%m-%d"))
    booked_time_display = intent.get("booking_time_display") or intent.get("time", "10:00 AM")

    booking = db.add_booking(
        provider_id=provider["id"],
        customer_name="User",
        booked_date=booked_date,
        booked_time=booked_time,
        service_type=service_type,
        notes=f"Requested via AI orchestrator for {intent.get('location')}",
    )

    print_agent_trace(
        "BookingAgent",
        "Initiating automated booking...",
        f"Requesting slot for {booked_time_display} with {provider['name']}",
        Colors.OKGREEN,
    )

    booking_ref = booking["booking_reference"]
    prompt = (
        f"Generate a very short, polite booking confirmation SMS message in Roman Urdu for a {service_type} "
        f"with {provider['name']} booked for {booked_time_display} on {booked_date} at {intent.get('location')}."
    )

    try:
        if client is None:
            raise RuntimeError("Groq not configured")
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        msg = response.choices[0].message.content.strip()
    except Exception:
        msg = f"Aapki booking {provider['name']} ke sath {booked_time_display} ke liye {booked_date} par confirm ho gayi hai."

    print_agent_trace(
        "BookingAgent",
        "Booking Confirmed & Notifications Sent:",
        f"Ref: {booking_ref}\n  SMS to User: {msg}",
        Colors.OKGREEN,
    )
    print(f"\n{Colors.OKBLUE}Google Maps Link: {get_google_maps_link(provider)}{Colors.ENDC}")
    return booking_ref


def schedule_followup(provider: Dict, intent: Dict, booking_ref: str) -> None:
    print_agent_trace("FollowUpAgent", "Scheduling automated lifecycle tasks...", f"Ref: {booking_ref}", Colors.HEADER)

    reminders = [
        f"Scheduled: SMS Reminder 1 hour before '{intent.get('booking_time_display', intent.get('time'))}' to User and {provider['name']}.",
        "Scheduled: Status Update Webhook -> 'Provider has arrived at location.'",
        f"Scheduled: Post-Service Feedback Request -> 'How was your experience with {provider['name']}?'",
    ]

    for reminder in reminders:
        print(f"{Colors.HEADER}  -> {reminder}{Colors.ENDC}")
        time.sleep(0.4)


def run_orchestrator() -> None:
    print(f"\n{Colors.BOLD}{Colors.OKBLUE}=================================================================={Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKGREEN} Antigravity AI Service Orchestrator (SQLite + Google Maps Ready) {Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKBLUE}=================================================================={Colors.ENDC}")
    print("Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input(f"\n{Colors.BOLD}User Request:{Colors.ENDC} ")
            if user_input.strip().lower() in ["quit", "exit"]:
                print("Goodbye!")
                break
            if not user_input.strip():
                continue

            print(f"\n{Colors.BOLD}[SYSTEM] Antigravity Orchestration Workflow Initiated...{Colors.ENDC}")

            intent = extract_intent(user_input)
            if not intent.get("is_complete", False):
                missing = intent.get("missing_info", "Please provide more details.")
                print(f"\n{Colors.FAIL}AI Chatbot: I need more information. {missing}{Colors.ENDC}\n")
                continue

            providers = discover_providers(intent)
            selected = rank_and_select(providers, intent)
            if not selected:
                print(f"\n{Colors.FAIL}AI Chatbot: Sorry, I couldn't find an available provider for your request within 5 km.{Colors.ENDC}\n")
                continue

            booking_ref = simulate_booking(selected, intent)
            schedule_followup(selected, intent, booking_ref)

            print(f"\n{Colors.BOLD}{Colors.OKGREEN}================= WORKFLOW COMPLETE ================={Colors.ENDC}")
            print("System state: Idle. Ready for next request.")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as exc:
            print(f"{Colors.FAIL}Error in orchestrator: {exc}{Colors.ENDC}")


if __name__ == "__main__":
    run_orchestrator()