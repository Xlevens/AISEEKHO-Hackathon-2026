"""
Quick Reference Guide: API & Database Usage
"""

# ============= DATABASE OPERATIONS =============

from db_models import Database

db = Database()

# Initialize database (creates tables if not exists)
db.init_db()

# Seed sample data
db.seed_sample_data()

# --- PROVIDER OPERATIONS ---

# Get all providers
all_providers = db.get_all_providers()

# Get providers by service type
ac_technicians = db.get_providers_by_service("AC Technician")
electricians = db.get_providers_by_service("Electrician")

# Get specific provider
provider = db.get_provider_by_id(1)
print(provider['name'], provider['rating'])

# Get providers near location (within radius)
nearby = db.get_providers_near_location(
    latitude=24.8215,
    longitude=67.0099,
    radius_km=5.0
)

# Add new provider
new_provider_id = db.add_provider(
    name="Hassan Plumber",
    service_type="Plumber",
    latitude=24.8200,
    longitude=67.0150,
    contact_phone="03001234567",
    contact_email="hassan@plumbing.pk",
    address="F-10, Karachi",
    rating=4.7,
    bio="Expert plumbing services",
    experience_years=5
)

# --- BOOKING OPERATIONS ---

# Create a booking
booking = db.add_booking(
    provider_id=1,
    customer_name="Ahmed Khan",
    booked_date="2024-05-15",
    booked_time="14:30",
    service_type="AC Repair",
    customer_phone="03009876543",
    customer_email="ahmed@email.com",
    duration_minutes=60,
    notes="AC not cooling properly",
    amount=2500.0
)
print(f"Booking Reference: {booking['booking_reference']}")

# Get bookings for a provider
provider_bookings = db.get_provider_bookings(provider_id=1)

# Get bookings for specific date
bookings_today = db.get_bookings_by_date(
    provider_id=1,
    booked_date="2024-05-15"
)

# Get all bookings (optional filter by status)
pending_bookings = db.get_all_bookings(status="pending")
all_bookings = db.get_all_bookings()

# Update booking status
db.update_booking_status(booking_id=1, status="confirmed")
db.update_booking_status(booking_id=1, status="in_progress")
db.update_booking_status(booking_id=1, status="completed")

# ============= API ENDPOINTS =============

# All examples use curl or Python requests

# --- HEALTH CHECK ---
# GET http://localhost:8000/api/v2/health

import requests

response = requests.get("http://localhost:8000/api/v2/health")
print(response.json())

# --- PROVIDER ENDPOINTS ---

# Get all providers
response = requests.get("http://localhost:8000/api/v2/providers")
providers = response.json()

# Get by service type
response = requests.get("http://localhost:8000/api/v2/providers/service/Electrician")
electricians = response.json()

# Get specific provider
response = requests.get("http://localhost:8000/api/v2/providers/1")
provider = response.json()

# Get providers near location
response = requests.get(
    "http://localhost:8000/api/v2/providers/near/24.8215/67.0099",
    params={"radius_km": 5}
)
nearby = response.json()

# Create new provider
new_provider = {
    "name": "Hassan Plumber",
    "service_type": "Plumber",
    "latitude": 24.8200,
    "longitude": 67.0150,
    "contact_phone": "03001234567",
    "contact_email": "hassan@plumbing.pk",
    "address": "F-10, Karachi",
    "rating": 4.7,
    "bio": "Expert plumbing services",
    "experience_years": 5
}
response = requests.post(
    "http://localhost:8000/api/v2/providers",
    json=new_provider
)
result = response.json()
print(f"New Provider ID: {result['provider_id']}")

# --- BOOKING ENDPOINTS ---

# Create booking
booking_data = {
    "provider_id": 1,
    "customer_name": "Ahmed Khan",
    "customer_phone": "03009876543",
    "customer_email": "ahmed@email.com",
    "booked_date": "2024-05-15",
    "booked_time": "14:30",
    "service_type": "AC Repair",
    "duration_minutes": 60,
    "notes": "AC not cooling properly",
    "amount": 2500.0
}
response = requests.post(
    "http://localhost:8000/api/v2/bookings",
    json=booking_data
)
booking = response.json()
print(f"Booking Reference: {booking['booking_reference']}")

# Get all bookings
response = requests.get("http://localhost:8000/api/v2/bookings")
bookings = response.json()

# Get bookings with status filter
response = requests.get(
    "http://localhost:8000/api/v2/bookings",
    params={"status": "pending"}
)
pending = response.json()

# Get provider's bookings
response = requests.get("http://localhost:8000/api/v2/providers/1/bookings")
provider_bookings = response.json()

# Update booking status
response = requests.put(
    "http://localhost:8000/api/v2/bookings/1/status",
    params={"status": "confirmed"}
)

# --- GOOGLE MAPS ENDPOINTS ---

# Get static map image
response = requests.get(
    "http://localhost:8000/api/v2/map/static",
    params={"service_type": "Electrician"}
)
map_data = response.json()
print(f"Map URL: {map_data['map_url']}")

# Get interactive map (returns HTML)
response = requests.get("http://localhost:8000/api/v2/map/interactive")
html = response.text
# Save to file or display in browser

# Calculate distance between two points
distance_data = {
    "origin_lat": 24.8215,
    "origin_lng": 67.0099,
    "destination_lat": 24.8411,
    "destination_lng": 67.0746
}
response = requests.post(
    "http://localhost:8000/api/v2/map/distance",
    params=distance_data
)
distance = response.json()

# Geocode address to coordinates
geocode_data = {
    "address": "G-13, Karachi, Pakistan"
}
response = requests.post(
    "http://localhost:8000/api/v2/map/geocode",
    params=geocode_data
)
coords = response.json()
print(f"Latitude: {coords['latitude']}, Longitude: {coords['longitude']}")

# --- AI ORCHESTRATION ENDPOINT ---

# Complete booking workflow with AI
request_data = {
    "user_input": "I need an electrician in PECHS Block 6 tomorrow morning at 10 AM"
}
response = requests.post(
    "http://localhost:8000/api/v1/request",
    json=request_data
)
result = response.json()
print(f"Success: {result['success']}")
print(f"Provider: {result['data']['selected_provider']['name']}")
print(f"Booking Ref: {result['data']['booking_reference']}")

# ============= SQL QUERIES (Direct Database Access) =============

import sqlite3

conn = sqlite3.connect('providers.db')
cursor = conn.cursor()

# Get all providers with their average rating
cursor.execute('''
    SELECT name, service_type, rating, available
    FROM providers
    ORDER BY rating DESC
''')
results = cursor.fetchall()

# Get provider's bookings count
cursor.execute('''
    SELECT p.name, COUNT(b.id) as total_bookings
    FROM providers p
    LEFT JOIN bookings b ON p.id = b.provider_id
    GROUP BY p.id
    ORDER BY total_bookings DESC
''')

# Get bookings for a specific date
cursor.execute('''
    SELECT 
        b.booking_reference,
        p.name as provider_name,
        b.customer_name,
        b.booked_time,
        b.status
    FROM bookings b
    JOIN providers p ON b.provider_id = p.id
    WHERE b.booked_date = ?
    ORDER BY b.booked_time
''', ('2024-05-15',))

# Get nearby providers using distance calculation
cursor.execute('''
    SELECT 
        name,
        SQRT(POW(latitude - ?, 2) + POW(longitude - ?, 2)) * 111 as distance_km
    FROM providers
    WHERE available = 1
    ORDER BY distance_km ASC
    LIMIT 5
''', (24.8215, 67.0099))

conn.close()

# ============= COMMON USE CASES =============

# 1. Find best electrician near user location
from db_models import Database
db = Database()

user_lat, user_lng = 24.8215, 67.0099
electricians = db.get_providers_near_location(user_lat, user_lng, radius_km=5)
electricians_filtered = [p for p in electricians if 'Electrician' in p['service_type']]
best = sorted(electricians_filtered, key=lambda x: -x['rating'])[0]
print(f"Best electrician: {best['name']} ({best['rating']}⭐)")

# 2. Book a service
booking = db.add_booking(
    provider_id=best['id'],
    customer_name="User",
    booked_date="2024-05-20",
    booked_time="15:00",
    service_type="Electrical Repair"
)
print(f"Booking created: {booking['booking_reference']}")

# 3. Get all pending bookings for a provider
pending = [b for b in db.get_provider_bookings(best['id']) if b['status'] == 'pending']

# 4. Update booking to confirmed and generate map of provider location
db.update_booking_status(booking['id'], 'confirmed')
print("Booking confirmed!")

print("=" * 60)
print("For more details, check the API documentation at:")
print("http://localhost:8000/docs")
print("=" * 60)
