from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import json
import os

# Import database and Google Maps handler
from db_models import Database
from google_maps_handler import GoogleMapsHandler
from chat import extract_intent, discover_providers, rank_and_select, simulate_booking, schedule_followup

# Initialize FastAPI app
app = FastAPI(
    title="Antigravity AI Service Orchestrator API",
    description="Backend API with SQLite Database + Google Maps Integration",
    version="2.0"
)

# Initialize Database
db = Database()

# Initialize Google Maps Handler (optional - only if API key is provided)
google_maps_api_key = os.environ.get("GOOGLE_MAPS_API_KEY")
maps_handler = GoogleMapsHandler(google_maps_api_key) if google_maps_api_key else None

# ============= Pydantic Models =============

class ServiceRequest(BaseModel):
    user_input: str

class ServiceResponse(BaseModel):
    success: bool
    message: str
    data: dict = None

class ProviderCreate(BaseModel):
    name: str
    service_type: str
    latitude: float
    longitude: float
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None
    rating: float = 4.5
    bio: Optional[str] = None
    experience_years: int = 0

class ProviderResponse(BaseModel):
    id: int
    name: str
    service_type: str
    latitude: float
    longitude: float
    available: bool
    rating: float

class BookingCreate(BaseModel):
    provider_id: int
    customer_name: str
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    booked_date: str  # Format: YYYY-MM-DD
    booked_time: str  # Format: HH:MM
    service_type: str
    duration_minutes: int = 60
    notes: Optional[str] = None
    amount: Optional[float] = None

class BookingResponse(BaseModel):
    id: int
    provider_id: int
    customer_name: str
    booked_date: str
    booked_time: str
    status: str
    booking_reference: str

# ============= Provider Endpoints =============

@app.get("/api/v2/providers", response_model=List[ProviderResponse])
async def get_all_providers():
    """Get all providers from database"""
    try:
        providers = db.get_all_providers()
        return [ProviderResponse(**p) for p in providers]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/providers/service/{service_type}", response_model=List[ProviderResponse])
async def get_providers_by_service(service_type: str):
    """Get providers by service type"""
    try:
        providers = db.get_providers_by_service(service_type)
        return [ProviderResponse(**p) for p in providers]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/providers/{provider_id}", response_model=ProviderResponse)
async def get_provider(provider_id: int):
    """Get specific provider by ID"""
    try:
        provider = db.get_provider_by_id(provider_id)
        if not provider:
            raise HTTPException(status_code=404, detail="Provider not found")
        return ProviderResponse(**provider)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/providers/{provider_id}/map-test")
async def test_provider_coordinates(provider_id: int):
    """Test stored provider latitude/longitude on Google Maps"""
    try:
        provider = db.get_provider_by_id(provider_id)
        if not provider:
            raise HTTPException(status_code=404, detail="Provider not found")

        latitude = provider["latitude"]
        longitude = provider["longitude"]

        result = {
            "success": True,
            "provider": {
                "id": provider["id"],
                "name": provider["name"],
                "service_type": provider["service_type"],
                "latitude": latitude,
                "longitude": longitude,
                "address": provider.get("address")
            },
            "google_maps_url": f"https://www.google.com/maps?q={latitude},{longitude}",
            "google_maps_search_url": f"https://www.google.com/maps/search/?api=1&query={latitude},{longitude}"
        }

        if maps_handler:
            result["static_map_url"] = maps_handler.generate_map_url([provider])

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v2/providers", response_model=dict)
async def create_provider(provider: ProviderCreate):
    """Create a new provider"""
    try:
        provider_id = db.add_provider(**provider.dict())
        return {"success": True, "provider_id": provider_id, "message": "Provider created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/providers/near/{latitude}/{longitude}")
async def get_nearby_providers(latitude: float, longitude: float, radius_km: float = 5.0):
    """Get providers near a location (within radius)"""
    try:
        providers = db.get_providers_near_location(latitude, longitude, radius_km)
        return {
            "success": True,
            "location": {"latitude": latitude, "longitude": longitude},
            "radius_km": radius_km,
            "providers": providers,
            "count": len(providers)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============= Booking Endpoints =============

@app.post("/api/v2/bookings", response_model=BookingResponse)
async def create_booking(booking: BookingCreate):
    """Create a new booking"""
    try:
        # Verify provider exists
        provider = db.get_provider_by_id(booking.provider_id)
        if not provider:
            raise HTTPException(status_code=404, detail="Provider not found")
        
        booking_data = db.add_booking(**booking.dict())
        return BookingResponse(**booking_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/bookings")
async def get_all_bookings(status: Optional[str] = None):
    """Get all bookings, optionally filtered by status"""
    try:
        bookings = db.get_all_bookings(status)
        return {"success": True, "count": len(bookings), "bookings": bookings}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/providers/{provider_id}/bookings")
async def get_provider_bookings(provider_id: int):
    """Get all bookings for a specific provider"""
    try:
        # Verify provider exists
        provider = db.get_provider_by_id(provider_id)
        if not provider:
            raise HTTPException(status_code=404, detail="Provider not found")
        
        bookings = db.get_provider_bookings(provider_id)
        return {
            "success": True,
            "provider": provider['name'],
            "count": len(bookings),
            "bookings": bookings
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/v2/bookings/{booking_id}/status")
async def update_booking_status(booking_id: int, status: str):
    """Update booking status"""
    try:
        success = db.update_booking_status(booking_id, status)
        if not success:
            raise HTTPException(status_code=404, detail="Booking not found")
        return {"success": True, "message": f"Booking status updated to {status}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============= Google Maps Endpoints =============

@app.get("/api/v2/map/static")
async def get_static_map(service_type: Optional[str] = None):
    """Get static map image with provider markers"""
    if not maps_handler:
        raise HTTPException(status_code=400, detail="Google Maps API key not configured")
    
    try:
        if service_type:
            providers = db.get_providers_by_service(service_type)
        else:
            providers = db.get_all_providers()
        
        if not providers:
            raise HTTPException(status_code=404, detail="No providers found")
        
        map_url = maps_handler.generate_map_url(providers)
        return {"success": True, "map_url": map_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/map/interactive", response_class=HTMLResponse)
async def get_interactive_map(service_type: Optional[str] = None):
    """Get interactive map HTML with provider markers"""
    if not maps_handler:
        raise HTTPException(status_code=400, detail="Google Maps API key not configured")
    
    try:
        if service_type:
            providers = db.get_providers_by_service(service_type)
        else:
            providers = db.get_all_providers()
        
        if not providers:
            return "<p>No providers found</p>"
        
        # Build provider list HTML
        provider_list = "<ul>"
        for p in providers:
            provider_list += f"<li><strong>{p['name']}</strong> - {p['service_type']} (Rating: {p['rating']}⭐)</li>"
        provider_list += "</ul>"
        
        embed_html = maps_handler.generate_embed_map_html(providers)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Provider Map</title>
            <script src="https://maps.googleapis.com/maps/api/js?key={maps_handler.api_key}"></script>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                h1 {{ color: #333; }}
                #map {{ border: 2px solid #333; border-radius: 8px; margin: 20px 0; }}
                .provider-list {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <h1>📍 Service Providers Map</h1>
            <div class="provider-list">
                <h2>Available Providers:</h2>
                {provider_list}
            </div>
            {embed_html}
        </body>
        </html>
        """
        return html_content
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v2/map/distance")
async def calculate_distance(origin_lat: float, origin_lng: float, destination_lat: float, destination_lng: float):
    """Calculate distance between two points"""
    if not maps_handler:
        raise HTTPException(status_code=400, detail="Google Maps API key not configured")
    
    try:
        result = maps_handler.get_distance_matrix(
            [(origin_lat, origin_lng)],
            [(destination_lat, destination_lng)]
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v2/map/geocode")
async def geocode_address(address: str):
    """Convert address to coordinates"""
    if not maps_handler:
        raise HTTPException(status_code=400, detail="Google Maps API key not configured")
    
    try:
        result = maps_handler.geocode_address(address)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============= AI Orchestrator Endpoints =============

@app.post("/api/v1/request", response_model=ServiceResponse)
async def handle_service_request(req: ServiceRequest):
    """Complete AI orchestration workflow"""
    try:
        # Step 1: Intent Extraction
        intent = extract_intent(req.user_input)
        if not intent.get('is_complete', False):
            return ServiceResponse(
                success=False, 
                message=intent.get('missing_info', 'More information required.')
            )

        # Step 2: Discovery
        providers = discover_providers(intent)
        
        # Step 3 & 4: Matching and Decision
        selected = rank_and_select(providers, intent)
        if not selected:
            return ServiceResponse(
                success=False, 
                message="No available providers found for your request."
            )

        # Step 5: Action Simulation (Booking)
        booking_ref = simulate_booking(selected, intent)

        # Step 6: Follow-up
        schedule_followup(selected, intent, booking_ref)

        return ServiceResponse(
            success=True,
            message="Booking successfully orchestrated.",
            data={
                "intent": intent,
                "selected_provider": {k: v for k, v in selected.items() if k in ['id', 'name', 'service_type', 'rating']},
                "booking_reference": booking_ref
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============= Health Check =============

@app.get("/api/v2/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "google_maps": "configured" if maps_handler else "not configured"
    }

@app.get("/")
async def root():
    """API documentation"""
    return {
        "title": "Antigravity AI Service Orchestrator API",
        "version": "2.0",
        "documentation": "/docs",
        "features": [
            "SQLite database for providers and bookings",
            "Google Maps API integration",
            "Provider discovery and matching",
            "Automated booking system",
            "Real-time service orchestration"
        ],
        "endpoints": {
            "providers": "/api/v2/providers",
            "bookings": "/api/v2/bookings",
            "map": "/api/v2/map/interactive",
            "orchestrator": "/api/v1/request"
        }
    }

# Run using: uvicorn api:app --reload
