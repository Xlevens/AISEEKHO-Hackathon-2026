"""
DATABASE SCHEMA VISUALIZATION
"""

PROVIDERS TABLE
===============

Field              | Type        | Notes
------------------|-------------|------------------------------------------
id                | INTEGER PK  | Auto-increment provider ID
name              | TEXT        | Provider name (e.g., "Ali AC Services")
service_type      | TEXT        | Service category (e.g., "AC Technician")
latitude          | REAL        | GPS latitude for mapping
longitude         | REAL        | GPS longitude for mapping
contact_phone     | TEXT        | Phone number
contact_email     | TEXT        | Email address
address           | TEXT        | Full address
rating            | REAL        | Provider rating (0.0-5.0), default 4.5
total_reviews     | INTEGER     | Number of reviews, default 0
available         | BOOLEAN     | Is provider currently available?
bio               | TEXT        | Provider bio/description
experience_years  | INTEGER     | Years of experience
created_at        | TIMESTAMP   | Record creation time
updated_at        | TIMESTAMP   | Record update time

INDEXES:
- service_type (for filtering)
- latitude, longitude (for location queries)
- available (for availability filtering)
- rating (for sorting)


BOOKINGS TABLE
==============

Field              | Type        | Notes
------------------|-------------|------------------------------------------
id                | INTEGER PK  | Auto-increment booking ID
provider_id       | INTEGER FK  | Foreign key to providers.id
customer_name     | TEXT        | Customer name
customer_phone    | TEXT        | Customer contact number
customer_email    | TEXT        | Customer email
service_type      | TEXT        | Service requested
booked_date       | DATE        | Service date (YYYY-MM-DD)
booked_time       | TIME        | Service time (HH:MM)
duration_minutes  | INTEGER     | Expected duration, default 60
status            | TEXT        | Booking status (see below)
notes             | TEXT        | Special notes/instructions
amount            | REAL        | Service cost
payment_status    | TEXT        | Payment status (paid/unpaid/pending)
booking_reference | TEXT UNIQUE | Unique reference for tracking
created_at        | TIMESTAMP   | Booking creation time
updated_at        | TIMESTAMP   | Booking update time

FOREIGN KEY:
- provider_id → providers.id

STATUS VALUES:
- pending       : Initial state, awaiting confirmation
- confirmed     : Provider confirmed the booking
- in_progress   : Service is currently ongoing
- completed     : Service finished successfully
- cancelled     : Booking was cancelled

INDEXES:
- provider_id (for provider lookups)
- booked_date, booked_time (for scheduling)
- status (for filtering by state)
- booking_reference (for tracking)


SAMPLE DATA
===========

Providers (6 seeded):
┌─────┬──────────────────┬─────────────────┬──────────┬──────────────┐
│ ID  │ Name             │ Service Type    │ Rating   │ Coordinates  │
├─────┼──────────────────┼─────────────────┼──────────┼──────────────┤
│  1  │ Ali AC Services  │ AC Technician   │ 4.8 ⭐   │ 24.82, 67.01 │
│  2  │ Bilal Cooling    │ AC Technician   │ 4.5 ⭐   │ 24.78, 67.06 │
│  3  │ Zain Electrician │ Electrician     │ 4.9 ⭐   │ 24.84, 67.07 │
│  4  │ Kamran Plumber   │ Plumber         │ 4.6 ⭐   │ 24.80, 67.07 │
│  5  │ Ahmed Tutors     │ Tutor           │ 4.7 ⭐   │ 24.82, 67.01 │
│  6  │ Sara Beautician  │ Beautician      │ 4.9 ⭐   │ 24.84, 67.07 │
└─────┴──────────────────┴─────────────────┴──────────┴──────────────┘

All seed data includes:
- Real Karachi GPS coordinates
- Contact phone and email
- Detailed bio
- Years of experience
- Current availability status


SQL QUERIES
===========

-- Get all available electricians
SELECT * FROM providers 
WHERE service_type LIKE '%Electrician%' 
AND available = 1 
ORDER BY rating DESC;

-- Get providers near location (within 5km)
SELECT name, service_type, rating,
  SQRT(POW(latitude - ?, 2) + POW(longitude - ?, 2)) * 111 as distance_km
FROM providers 
WHERE available = 1
ORDER BY distance_km ASC
LIMIT 10;

-- Get all pending bookings for a provider
SELECT * FROM bookings
WHERE provider_id = ? AND status = 'pending'
ORDER BY booked_date ASC, booked_time ASC;

-- Get provider's daily schedule
SELECT booked_time, customer_name, service_type, status
FROM bookings
WHERE provider_id = ? AND booked_date = ?
ORDER BY booked_time ASC;

-- Get booking status counts
SELECT status, COUNT(*) as count
FROM bookings
GROUP BY status;

-- Find providers with most bookings
SELECT p.name, COUNT(b.id) as total_bookings
FROM providers p
LEFT JOIN bookings b ON p.id = b.provider_id
GROUP BY p.id
ORDER BY total_bookings DESC;

-- Get completed bookings for today
SELECT p.name, b.customer_name, b.booked_time
FROM bookings b
JOIN providers p ON b.provider_id = p.id
WHERE b.status = 'completed' AND b.booked_date = CURRENT_DATE;


RELATIONSHIPS
=============

One Provider → Many Bookings
┌──────────────┐             ┌────────────────┐
│  providers   │ 1────────M  │   bookings     │
│              │             │                │
│ id (PK)      │─────────┐   │ id (PK)        │
│ name         │         └───│ provider_id(FK)│
│ service_type │             │ booked_date    │
│ ...          │             │ customer_name  │
└──────────────┘             │ status         │
                             │ ...            │
                             └────────────────┘


API TO DATABASE MAPPING
=======================

API Endpoint                    → Database Operation
────────────────────────────────────────────────────
POST /api/v2/providers          → INSERT into providers
GET /api/v2/providers           → SELECT * FROM providers (all)
GET /api/v2/providers/1         → SELECT * FROM providers WHERE id=1
GET /api/v2/providers/service/* → SELECT * FROM providers WHERE service_type LIKE
GET /api/v2/providers/near/*/*  → SELECT * FROM providers (with distance calc)

POST /api/v2/bookings           → INSERT into bookings
GET /api/v2/bookings            → SELECT * FROM bookings (all)
GET /api/v2/providers/1/bookings → SELECT * FROM bookings WHERE provider_id=1
PUT /api/v2/bookings/1/status   → UPDATE bookings SET status=? WHERE id=1


BOOKING LIFECYCLE DIAGRAM
=========================

                    ┌──────────┐
                    │ pending  │ (Initial state: created by customer)
                    └────┬─────┘
                         │
                  ┌──────▼──────┐
                  │ confirmed   │ (Provider agrees to service)
                  └──────┬──────┘
                         │
                 ┌────────▼────────┐
                 │ in_progress     │ (Service underway)
                 └────────┬────────┘
                          │
                 ┌────────▼────────┐
                 │ completed       │ (Service finished ✓)
                 └─────────────────┘

Alternative:
Any state → cancelled (if cancelled before completion)


COORDINATE SYSTEM
=================

All locations use decimal latitude/longitude:
- Latitude:  North-South (-180 to +180)  
- Longitude: East-West (-90 to +90)

Examples:
- G-13, Karachi:      24.8215°N, 67.0099°E
- PECHS Block 6:      24.8411°N, 67.0746°E
- DHA Phase 5:        24.7971°N, 67.0695°E

Distance calculation:
distance (km) = SQRT(POW(lat1-lat2, 2) + POW(lng1-lng2, 2)) * 111


TIMESTAMPS
==========

All created_at and updated_at fields use:
- Format: YYYY-MM-DD HH:MM:SS (UTC)
- Auto-populated on insert/update
- Example: 2024-05-20 14:30:45


CAPACITY & PERFORMANCE
======================

Current schema can handle:
- 1,000+ providers
- 10,000+ bookings
- Sub-50ms queries with proper indexing
- Easy scaling to larger datasets

Indexes (for performance):
- providers: service_type, latitude, longitude, available
- bookings: provider_id, booked_date, status, booking_reference


MAINTENANCE
===========

Backup:
- Copy providers.db file

Export data:
sqlite3 providers.db ".mode csv" ".output data.csv" "SELECT * FROM providers;"

Clean up:
DELETE FROM bookings WHERE status = 'cancelled' AND updated_at < DATE('now', '-90 days');

Integrity check:
PRAGMA integrity_check;
"""