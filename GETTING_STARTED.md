# 🚀 Getting Started - Step by Step

## ✅ What You Now Have

Your AI Service Orchestrator has been completely upgraded with:
- ✅ **SQLite Database** for persistent storage
- ✅ **Two Tables**: Providers + Bookings
- ✅ **Google Maps Integration** ready to use
- ✅ **REST API** with 25+ endpoints
- ✅ **Auto-Documentation** at `/docs`

## 📋 Installation Steps

### Step 1: Install Dependencies
```bash
cd "New folder"
pip install -r requirements.txt
```

This installs:
- `fastapi` - Web framework
- `uvicorn` - API server
- `groq` - LLM API
- `requests` - HTTP library
- `pydantic` - Data validation

### Step 2: Initialize Database
```bash
python setup.py
```

This will:
- Create `providers.db` SQLite file
- Create two tables (providers + bookings)
- Seed 6 sample providers from Karachi
- Show setup instructions
- Display database schema

### Step 3 (Optional): Configure Google Maps
Google Maps features are optional but recommended.

1. Go to https://console.cloud.google.com/
2. Create new project
3. Enable these APIs:
   - Maps JavaScript API
   - Geocoding API
   - Distance Matrix API
   - Maps Static API
4. Create API Key
5. Set environment variable:
   ```bash
   # Windows PowerShell
   $env:GOOGLE_MAPS_API_KEY = "your_key_here"
   
   # Windows CMD
   set GOOGLE_MAPS_API_KEY=your_key_here
   
   # macOS/Linux
   export GOOGLE_MAPS_API_KEY="your_key_here"
   ```

---

## 🎮 How to Use

### Option 1️⃣: Command-Line Chatbot

```bash
python chat.py
```

You'll see:
```
==================================================================
 Antigravity AI Service Orchestrator (SQLite + Google Maps Ready)
==================================================================
Type 'quit' to exit.

User Request: I need an electrician in PECHS Block 6 tomorrow morning

[AGENT: IntentExtractor] Analyzing natural language input...
[AGENT: DiscoveryAgent] Searching for nearby providers...
[AGENT: MatchingAgent] Applying ranking algorithm...
[AGENT: BookingAgent] Initiating automated booking...
[AGENT: FollowUpAgent] Scheduling automated lifecycle tasks...

================= WORKFLOW COMPLETE =================
```

**Example requests:**
- "I need an AC technician in G-13 today at 3pm"
- "Mujhe electrician chahye PECHS Block 6 mein"
- "I need a plumber in DHA Phase 5"

### Option 2️⃣: REST API Server

```bash
uvicorn api:app --reload
```

You'll see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000/
INFO:     Application startup complete
```

**Open your browser to:**
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/api/v2/health

---

## 📡 API Usage Examples

### 1. Get All Providers
```bash
curl http://localhost:8000/api/v2/providers
```

Response:
```json
[
  {
    "id": 1,
    "name": "Ali AC Services",
    "service_type": "AC Technician",
    "latitude": 24.8215,
    "longitude": 67.0099,
    "available": true,
    "rating": 4.8
  },
  ...
]
```

### 2. Get Providers by Service Type
```bash
curl "http://localhost:8000/api/v2/providers/service/Electrician"
```

### 3. Find Providers Near Location
```bash
curl "http://localhost:8000/api/v2/providers/near/24.8215/67.0099?radius_km=5"
```

### 4. Create a Booking
```bash
curl -X POST http://localhost:8000/api/v2/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": 1,
    "customer_name": "Ahmed Khan",
    "customer_phone": "03001234567",
    "booked_date": "2024-05-20",
    "booked_time": "14:00",
    "service_type": "AC Repair"
  }'
```

### 5. View Interactive Map
```
Open in browser: http://localhost:8000/api/v2/map/interactive
```

### 6. Get Provider's Bookings
```bash
curl http://localhost:8000/api/v2/providers/1/bookings
```

### 7. Update Booking Status
```bash
curl -X PUT "http://localhost:8000/api/v2/bookings/1/status?status=confirmed"
```

### 8. AI Orchestration (Complete Workflow)
```bash
curl -X POST http://localhost:8000/api/v1/request \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "I need an electrician in PECHS Block 6 tomorrow at 10am"
  }'
```

---

## 📚 API Documentation

When API server is running, navigate to:

- **Interactive Docs**: http://localhost:8000/docs
  - Try all endpoints in browser
  - See request/response schemas
  - Execute API calls directly

- **ReDoc**: http://localhost:8000/redoc
  - Alternative documentation format

---

## 🗄️ Database Queries

You can also query the database directly:

```python
from db_models import Database

db = Database()

# Get all providers
providers = db.get_all_providers()

# Get providers by service
electricians = db.get_providers_by_service("Electrician")

# Find nearby providers
nearby = db.get_providers_near_location(
    latitude=24.8215,
    longitude=67.0099,
    radius_km=5
)

# Create booking
booking = db.add_booking(
    provider_id=1,
    customer_name="Ahmed",
    booked_date="2024-05-20",
    booked_time="14:00",
    service_type="AC Repair"
)

# Get provider bookings
bookings = db.get_provider_bookings(provider_id=1)

# Update booking status
db.update_booking_status(booking_id=1, status="confirmed")
```

---

## 🗺️ Google Maps Features

### Static Map
```bash
curl "http://localhost:8000/api/v2/map/static?service_type=Electrician"
```
Returns URL to static map image with provider markers

### Interactive Map
```
Open http://localhost:8000/api/v2/map/interactive in browser
```
Shows embedded Google Maps with clickable provider info windows

### Geocoding (Address → Coordinates)
```bash
curl -X POST http://localhost:8000/api/v2/map/geocode \
  -H "Content-Type: application/json" \
  -d '{"address": "G-13, Karachi, Pakistan"}'
```

### Distance Matrix
```bash
curl -X POST http://localhost:8000/api/v2/map/distance \
  -d "origin_lat=24.8215&origin_lng=67.0099" \
  -d "destination_lat=24.8411&destination_lng=67.0746"
```

---

## 📊 Sample Data

6 providers are auto-seeded:

| Name | Service | Location | Rating | Coordinates |
|------|---------|----------|--------|-------------|
| Ali AC Services | AC Technician | G-13 | 4.8⭐ | 24.8215, 67.0099 |
| Bilal Cooling | AC Technician | G-11 | 4.5⭐ | 24.7789, 67.0561 |
| Zain Electricians | Electrician | PECHS 6 | 4.9⭐ | 24.8411, 67.0746 |
| Kamran Plumbers | Plumber | DHA 5 | 4.6⭐ | 24.7971, 67.0695 |
| Ahmed Tutors | Tutor | G-13 | 4.7⭐ | 24.8215, 67.0099 |
| Sara Beauticians | Beautician | PECHS 6 | 4.9⭐ | 24.8411, 67.0746 |

---

## ✅ Verification

After setup, verify everything works:

```bash
# Check database
python -c "from db_models import Database; db = Database(); print(len(db.get_all_providers()), 'providers found')"

# Check API server starts
# (Don't close, just check no errors):
uvicorn api:app --reload
# Press Ctrl+C after verification

# Check Google Maps (if key configured)
curl http://localhost:8000/api/v2/health
```

Expected output for health check:
```json
{
  "status": "healthy",
  "database": "connected",
  "google_maps": "configured"  // or "not configured"
}
```

---

## 🎯 Common Tasks

### Task 1: Add a New Provider
```bash
curl -X POST http://localhost:8000/api/v2/providers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Hassan Plumber",
    "service_type": "Plumber",
    "latitude": 24.82,
    "longitude": 67.01,
    "contact_phone": "03001234567",
    "contact_email": "hassan@email.com",
    "rating": 4.7,
    "bio": "Expert plumbing"
  }'
```

### Task 2: Get Today's Bookings for Provider 1
```bash
curl http://localhost:8000/api/v2/providers/1/bookings
```
Then filter by status "pending" or "confirmed"

### Task 3: Complete a Booking
```bash
# Mark as confirmed
curl -X PUT "http://localhost:8000/api/v2/bookings/1/status?status=confirmed"

# Later, mark as in_progress
curl -X PUT "http://localhost:8000/api/v2/bookings/1/status?status=in_progress"

# Finally, mark as completed
curl -X PUT "http://localhost:8000/api/v2/bookings/1/status?status=completed"
```

### Task 4: Find Best Provider for Customer
```bash
# Step 1: Get nearby providers
curl "http://localhost:8000/api/v2/providers/near/24.8215/67.0099?radius_km=5"

# Step 2: Filter by service type and sort by rating (in browser/app)
# The API returns them pre-sorted by distance

# Step 3: Create booking with top provider
curl -X POST http://localhost:8000/api/v2/bookings \
  -H "Content-Type: application/json" \
  -d '{"provider_id": 3, "customer_name": "User", ...}'
```

---

## 📁 File Reference

| File | Purpose |
|------|---------|
| `db_models.py` | Database models & operations |
| `google_maps_handler.py` | Maps API integration |
| `api.py` | REST API endpoints |
| `chat.py` | AI chatbot interface |
| `setup.py` | Database initialization |
| `requirements.txt` | Python dependencies |
| `providers.db` | SQLite database (auto-created) |

---

## 🆘 Troubleshooting

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
pip install -r requirements.txt
```

### "providers.db not found"
```bash
python setup.py
```

### Google Maps features not working
- Set API key: `export GOOGLE_MAPS_API_KEY="your_key"`
- Or proceed without Maps (optional feature)

### Port 8000 already in use
```bash
uvicorn api:app --reload --port 8001
```

### Database is locked
- Close other instances of the app
- Delete `providers.db` and run `python setup.py` again

---

## 📞 Support

All code is fully documented. Check:
- **README_NEW.md** - Full documentation
- **QUICK_REFERENCE.py** - Code examples
- **CHANGES_SUMMARY.md** - What changed
- **API Docs** - http://localhost:8000/docs (when running)

---

## 🎉 You're All Set!

**Start here:**
```bash
python setup.py           # Initialize
python chat.py            # Try chatbot
# OR
uvicorn api:app --reload  # Try API
```

Happy booking! 🚀
