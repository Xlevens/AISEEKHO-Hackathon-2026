# AI Service Orchestrator with SQLite + Google Maps

Advanced Agentic AI System for service booking in the informal economy (plumbers, electricians, tutors, etc.) with real database persistence and map-based provider discovery.

## 🚀 Key Features

### Database Management
- **SQLite Integration**: Persistent storage of providers and bookings
- **Two-Table Schema**:
  - `providers`: Complete provider information (name, service type, coordinates, rating, contact)
  - `bookings`: Booking records (date, time, status, customer info, service details)
- **Flexible Queries**: Filter by service type, proximity radius, availability

### Google Maps Integration
- **Geocoding**: Convert addresses to coordinates
- **Distance Matrix**: Calculate distances between locations
- **Static Maps**: Generate map images with provider markers
- **Interactive Maps**: Embedded Google Maps with clickable markers
- **Provider Proximity Search**: Find providers within set radius

### AI-Powered Orchestration
- **Intent Understanding**: NLP extraction of service type, location, time
- **Smart Provider Discovery**: Database-backed provider search
- **Matching & Ranking**: Intelligent provider selection based on rating, availability
- **Automated Booking**: Real-time booking with reference generation
- **Follow-Up Automation**: SMS reminders and status updates

### REST API
- **FastAPI Backend**: Modern async REST API with auto-documentation
- **Provider Endpoints**: CRUD operations for providers
- **Booking Management**: Full booking lifecycle management
- **Maps Integration**: Map generation and distance calculation
- **AI Orchestration**: Single endpoint for complete workflow

## 📊 Database Schema

### Providers Table
```sql
providers (
    id, name, service_type, latitude, longitude,
    contact_phone, contact_email, address,
    rating, total_reviews, available, bio,
    experience_years, created_at, updated_at
)
```

### Bookings Table
```sql
bookings (
    id, provider_id, customer_name, customer_phone,
    customer_email, service_type, booked_date, booked_time,
    duration_minutes, status, notes, amount,
    payment_status, booking_reference, created_at, updated_at
)
```

## 🗺️ Google Maps Setup

1. Go to https://console.cloud.google.com/
2. Enable these APIs:
   - Maps JavaScript API
   - Geocoding API
   - Distance Matrix API
   - Maps Static API
3. Create an API Key (Credentials → Create Credentials)
4. Set environment variable:
   ```bash
   # Windows (PowerShell)
   $env:GOOGLE_MAPS_API_KEY = "your_key_here"
   
   # Windows (CMD)
   set GOOGLE_MAPS_API_KEY=your_key_here
   
   # macOS/Linux
   export GOOGLE_MAPS_API_KEY="your_key_here"
   ```

## ⚙️ Installation & Setup

```bash
# Clone/download the project
cd "New folder"

# Install dependencies
pip install -r requirements.txt

# Initialize database and seed sample data
python setup.py

# Set Google Maps API key (optional but recommended)
export GOOGLE_MAPS_API_KEY="your_api_key"
```

## 🎯 Quick Start

### Option 1: Command-Line Chatbot
```bash
python chat.py
```
Example interaction:
```
User Request: I need an AC technician in G-13 today at 3pm
[AGENT: IntentExtractor] Analyzing natural language input...
[AGENT: DiscoveryAgent] Searching for nearby providers...
[AGENT: MatchingAgent] Applying ranking algorithm...
[AGENT: BookingAgent] Initiating automated booking...
```

### Option 2: REST API Server
```bash
# Start server
uvicorn api:app --reload

# Access API documentation
# Open http://localhost:8000/docs in your browser

# Health check
curl http://localhost:8000/api/v2/health

# Get all providers
curl http://localhost:8000/api/v2/providers

# Get providers by service
curl "http://localhost:8000/api/v2/providers/service/AC%20Technician"

# View interactive map
# Open http://localhost:8000/api/v2/map/interactive in browser

# Create booking
curl -X POST http://localhost:8000/api/v2/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": 1,
    "customer_name": "John Doe",
    "booked_date": "2024-05-15",
    "booked_time": "10:00",
    "service_type": "AC Repair"
  }'

# AI Orchestration
curl -X POST http://localhost:8000/api/v1/request \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "I need an electrician in PECHS Block 6 tomorrow morning"
  }'
```

## 📡 API Endpoints

### Providers
- `GET /api/v2/providers` - Get all providers
- `GET /api/v2/providers/{id}` - Get provider by ID
- `GET /api/v2/providers/service/{type}` - Get providers by service type
- `GET /api/v2/providers/near/{lat}/{lng}` - Get providers near location
- `POST /api/v2/providers` - Create new provider

### Bookings
- `GET /api/v2/bookings` - Get all bookings
- `POST /api/v2/bookings` - Create booking
- `GET /api/v2/providers/{id}/bookings` - Get provider's bookings
- `PUT /api/v2/bookings/{id}/status` - Update booking status

### Maps
- `GET /api/v2/map/static` - Get static map image
- `GET /api/v2/map/interactive` - Get interactive map (HTML)
- `POST /api/v2/map/distance` - Calculate distance
- `POST /api/v2/map/geocode` - Address to coordinates

### AI Orchestration
- `POST /api/v1/request` - Complete booking workflow

## 🏗️ Architecture

```
┌─────────────────┐
│  User Input     │
│  (Chat or API)  │
└────────┬────────┘
         │
    ┌────▼─────────┐
    │ IntentExtractor Agent (LLM)
    │ Extracts: service, location, time
    └────┬─────────┘
         │
    ┌────▼─────────┐
    │ DiscoveryAgent
    │ Queries SQLite DB
    └────┬─────────┘
         │
    ┌────▼─────────┐
    │ MatchingAgent
    │ Ranks & selects best
    └────┬─────────┘
         │
    ┌────▼─────────┐
    │ BookingAgent
    │ Creates booking record
    └────┬─────────┘
         │
    ┌────▼─────────┐
    │ FollowUpAgent
    │ Schedules notifications
    └─────────────┘

Data Layer:
┌──────────────┐     ┌──────────────┐
│ SQLite DB    │     │ Google Maps  │
└──────────────┘     └──────────────┘
```

## 🔄 Booking Lifecycle

```
pending → confirmed → in_progress → completed
     ↓
   cancelled
```

## 📚 File Structure

```
├── chat.py              # AI chatbot interface
├── api.py               # FastAPI REST backend
├── db_models.py         # SQLite database models
├── google_maps_handler.py # Maps API integration
├── setup.py             # Database initialization
├── requirements.txt     # Python dependencies
└── providers.db         # SQLite database (auto-created)
```

## 🛠️ Technologies

- **Python 3.8+**
- **FastAPI** - REST API framework
- **SQLite** - Persistent database
- **Groq API** - LLM inference
- **Google Maps API** - Geolocation services
- **Pydantic** - Data validation

## 📝 Example Data

Sample providers seeded into database:
- Ali AC Services (AC Technician) - G-13, Karachi
- Bilal Cooling Experts (AC Technician) - G-11, Karachi
- Zain Electricians (Electrician) - PECHS Block 6, Karachi
- Kamran Plumbers (Plumber) - DHA Phase 5, Karachi
- Ahmed Tutors (Tutor) - G-13, Karachi
- Sara Beauticians (Beautician) - PECHS Block 6, Karachi

## 🔐 Environment Variables

```bash
GROQ_API_KEY=your_groq_key        # For LLM inference
GOOGLE_MAPS_API_KEY=your_maps_key # For map features (optional)
```

## 📖 Documentation

Full API documentation available at: `http://localhost:8000/docs` (when running server)

## ⚠️ Notes

- Database file (`providers.db`) is created automatically
- Google Maps features are optional (graceful fallback if key not set)
- Sample data seeded on first run via `setup.py`
- All timestamps stored in UTC
- Coordinates are stored as latitude/longitude (decimal format)

## 🤝 Contributing

Feel free to extend with:
- Payment gateway integration
- SMS/Email notification system
- Provider rating/review system
- Availability calendar
- Service package management
- Real-time provider location tracking
- Customer feedback collection

## 📄 License

This project is open source.
