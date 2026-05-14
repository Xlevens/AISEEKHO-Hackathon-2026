# AI Service Orchestrator for Informal Economy

This project implements an Agentic AI System to automate the end-to-end lifecycle of service requests in the informal economy (plumbers, electricians, tutors, etc.).

## 🚀 Features

- **Intent Understanding**: Extracts service type, location, and time from natural language input (Urdu, Roman Urdu, English).
- **Provider Discovery**: Identifies relevant local providers based on the requested service and location using a structured dataset.
- **Matching & Ranking**: Ranks available providers based on distance, rating, and availability to ensure the best recommendation.
- **Action Simulation**: Simulates real-time booking and dynamically generates natural-sounding confirmation SMS notifications.
- **Follow-Up Automation**: Automatically schedules required lifecycle notifications and webhook status updates.
- **Agentic Tracing**: Detailed, terminal-based logs that expose the reasoning and internal state of each agent during the execution workflow.

## 🧠 System Architecture & Agent Workflow

This system employs a **Multi-Agent Pipeline Architecture**:

1. **User Input** → *Natural Language Query*
2. **IntentExtractor Agent** → *Processes query via LLM into structured JSON (service, time, location).*
3. **DiscoveryAgent** → *Queries the provider database based on extracted location and service.*
4. **MatchingAgent** → *Filters unavailable providers and ranks the rest using distance and rating heuristics, logging the exact reasoning for its choice.*
5. **BookingAgent** → *Simulates DB writes for booking references and uses the LLM to generate a contextual, localized SMS confirmation.*
6. **FollowUpAgent** → *Schedules a series of lifecycle events (reminders, status updates, feedback requests).*

## 🪐 How Antigravity is Used

Google Antigravity serves as the core inspiration and framework for the orchestration:
- **Centralized Orchestration**: The system models the Antigravity pattern by passing state through distinct, specialized agents (Extractor, Discovery, Matching, Booking, FollowUp).
- **Autonomous Reasoning**: The agents make autonomous decisions (e.g., determining if a query has missing information, deciding which provider is objectively the best).
- **Action Execution**: Instead of just conversational replies, the agents act on the environment by mutating mock database state and generating structured notifications.

## 🛠 APIs & Tools Used

- **Python**: Core logic and terminal UI.
- **Groq API**: Used for fast inference.
- **LLaMA-3 (via Groq)**: Powers the **IntentExtractor Agent** (using strict JSON mode) and the **BookingAgent** (to dynamically generate confirmation messages in Roman Urdu).
- **Mock Database**: Used in place of Google Maps/Places API to simulate a robust local directory of service providers.

## ⚠️ Assumptions and Limitations

- **Mock Data**: Due to the rapid prototype nature, provider locations and profiles are mocked in an in-memory dictionary.
- **Stateless Execution**: The application doesn't currently persist the simulated bookings to a physical SQL database, though the logic is fully encapsulated to do so.
- **Simulated Delays**: Artificial delays (`time.sleep`) are added to the agent traces purely to make the workflow comprehensible during the demo video.

## 🎥 Running the Demo

Simply run the script in your terminal to see the interactive agent trace. This is perfect for the **3-5 minute demo video**.

```bash
python chat.py
```

Try typing:
*Mujhe kal raat ko 8 bje PECHS BLOCK 6, C90 par aik electrician chahye*
