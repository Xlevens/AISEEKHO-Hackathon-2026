"""
Database Models and Schema for Provider Management System
"""
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import os
import math

DATABASE_PATH = "providers.db"


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance between two coordinates in kilometers."""
    r = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c

class Database:
    """SQLite Database Handler for Providers and Bookings"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """Initialize database with tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Providers Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS providers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                service_type TEXT NOT NULL,
                contact_phone TEXT,
                contact_email TEXT,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                address TEXT,
                rating REAL DEFAULT 4.5,
                total_reviews INTEGER DEFAULT 0,
                available BOOLEAN DEFAULT 1,
                bio TEXT,
                experience_years INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Bookings Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                provider_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                customer_email TEXT,
                service_type TEXT NOT NULL,
                booked_date DATE NOT NULL,
                booked_time TIME NOT NULL,
                duration_minutes INTEGER DEFAULT 60,
                status TEXT DEFAULT 'pending',
                notes TEXT,
                amount REAL,
                payment_status TEXT DEFAULT 'unpaid',
                booking_reference TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (provider_id) REFERENCES providers(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_provider(self, name: str, service_type: str, latitude: float, longitude: float,
                     contact_phone: str = None, contact_email: str = None, address: str = None,
                     rating: float = 4.5, bio: str = None, experience_years: int = 0) -> int:
        """Add a new provider to the database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO providers 
            (name, service_type, latitude, longitude, contact_phone, contact_email, address, rating, bio, experience_years)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, service_type, latitude, longitude, contact_phone, contact_email, address, rating, bio, experience_years))
        
        conn.commit()
        provider_id = cursor.lastrowid
        conn.close()
        
        return provider_id
    
    def get_all_providers(self) -> List[Dict]:
        """Get all providers"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM providers ORDER BY rating DESC')
        providers = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return providers
    
    def get_providers_by_service(self, service_type: str) -> List[Dict]:
        """Get providers by service type"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM providers 
            WHERE service_type LIKE ? AND available = 1
            ORDER BY rating DESC
        ''', (f'%{service_type}%',))
        
        providers = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return providers
    
    def get_provider_by_id(self, provider_id: int) -> Optional[Dict]:
        """Get a specific provider by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM providers WHERE id = ?', (provider_id,))
        provider = cursor.fetchone()
        
        conn.close()
        return dict(provider) if provider else None
    
    def get_providers_near_location(self, latitude: float, longitude: float, radius_km: float = 5.0) -> List[Dict]:
        """Get providers within a radius using accurate latitude/longitude distance calculation"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM providers WHERE available = 1')
        rows = cursor.fetchall()

        providers = []
        for row in rows:
            provider = dict(row)
            distance_km = _haversine_km(latitude, longitude, provider['latitude'], provider['longitude'])
            if distance_km <= radius_km:
                provider['distance_km'] = round(distance_km, 3)
                providers.append(provider)

        providers.sort(key=lambda item: item['distance_km'])
        
        conn.close()
        return providers

    def get_providers_by_service_near_location(self, service_type: str, latitude: float, longitude: float,
                                               radius_km: float = 5.0) -> List[Dict]:
        """Get providers for a specific service within a radius, sorted by rating then distance."""
        providers = self.get_providers_near_location(latitude, longitude, radius_km)

        requested = service_type.strip().lower()
        filtered = []
        for provider in providers:
            provider_service = str(provider.get('service_type', '')).lower()
            if requested in provider_service or provider_service in requested:
                filtered.append(provider)

        filtered.sort(key=lambda item: (-float(item.get('rating', 0)), item.get('distance_km', float('inf'))))
        return filtered
    
    def add_booking(self, provider_id: int, customer_name: str, booked_date: str, booked_time: str,
                    service_type: str, customer_phone: str = None, customer_email: str = None,
                    duration_minutes: int = 60, notes: str = None, amount: float = None) -> Dict:
        """Add a new booking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Generate booking reference
        booking_ref = f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}{provider_id}"
        
        cursor.execute('''
            INSERT INTO bookings
            (provider_id, customer_name, customer_phone, customer_email, service_type, 
             booked_date, booked_time, duration_minutes, notes, amount, booking_reference, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (provider_id, customer_name, customer_phone, customer_email, service_type,
              booked_date, booked_time, duration_minutes, notes, amount, booking_ref, 'pending'))
        
        conn.commit()
        
        cursor.execute('SELECT * FROM bookings WHERE id = ?', (cursor.lastrowid,))
        booking = dict(cursor.fetchone())
        
        conn.close()
        return booking
    
    def get_provider_bookings(self, provider_id: int) -> List[Dict]:
        """Get all bookings for a provider"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM bookings 
            WHERE provider_id = ?
            ORDER BY booked_date DESC, booked_time DESC
        ''', (provider_id,))
        
        bookings = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return bookings
    
    def get_bookings_by_date(self, provider_id: int, booked_date: str) -> List[Dict]:
        """Get bookings for a provider on a specific date"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM bookings 
            WHERE provider_id = ? AND booked_date = ?
            ORDER BY booked_time ASC
        ''', (provider_id, booked_date))
        
        bookings = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return bookings
    
    def update_booking_status(self, booking_id: int, status: str) -> bool:
        """Update booking status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE bookings 
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (status, booking_id))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    def get_all_bookings(self, status: str = None) -> List[Dict]:
        """Get all bookings, optionally filtered by status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if status:
            cursor.execute('SELECT * FROM bookings WHERE status = ? ORDER BY booked_date DESC', (status,))
        else:
            cursor.execute('SELECT * FROM bookings ORDER BY booked_date DESC')
        
        bookings = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return bookings
    
    def seed_sample_data(self):
        """Seed database with sample provider data (Karachi locations)"""
        sample_providers = [
            {
                'name': 'Ali AC Services',
                'service_type': 'AC Technician',
                'latitude': 24.8215,
                'longitude': 67.0099,
                'contact_phone': '0300-1234567',
                'contact_email': 'ali@acservices.pk',
                'address': 'G-13, Karachi',
                'rating': 4.8,
                'bio': 'Expert AC repair and maintenance',
                'experience_years': 5
            },
            {
                'name': 'Bilal Cooling Experts',
                'service_type': 'AC Technician',
                'latitude': 24.7789,
                'longitude': 67.0561,
                'contact_phone': '0321-9876543',
                'contact_email': 'bilal@cooling.pk',
                'address': 'G-11, Karachi',
                'rating': 4.5,
                'bio': 'Professional cooling solutions',
                'experience_years': 3
            },
            {
                'name': 'Zain Electricians',
                'service_type': 'Electrician',
                'latitude': 24.8411,
                'longitude': 67.0746,
                'contact_phone': '0333-5555555',
                'contact_email': 'zain@electric.pk',
                'address': 'PECHS Block 6, Karachi',
                'rating': 4.9,
                'bio': 'Licensed electrical services',
                'experience_years': 8
            },
            {
                'name': 'Kamran Plumbers',
                'service_type': 'Plumber',
                'latitude': 24.7971,
                'longitude': 67.0695,
                'contact_phone': '0345-7777777',
                'contact_email': 'kamran@plumbing.pk',
                'address': 'DHA Phase 5, Karachi',
                'rating': 4.6,
                'bio': 'Expert plumbing and drainage',
                'experience_years': 6
            },
            {
                'name': 'Ahmed Tutors',
                'service_type': 'Tutor',
                'latitude': 24.8215,
                'longitude': 67.0099,
                'contact_phone': '0300-2222222',
                'contact_email': 'ahmed@tutors.pk',
                'address': 'G-13, Karachi',
                'rating': 4.7,
                'bio': 'Math and English tuition',
                'experience_years': 4
            },
            {
                'name': 'Sara Beauticians',
                'service_type': 'Beautician',
                'latitude': 24.8411,
                'longitude': 67.0746,
                'contact_phone': '0311-3333333',
                'contact_email': 'sara@beauty.pk',
                'address': 'PECHS Block 6, Karachi',
                'rating': 4.9,
                'bio': 'Professional beauty services',
                'experience_years': 7
            }
        ]
        
        for provider in sample_providers:
            self.add_provider(**provider)
        
        print(f"✓ Seeded {len(sample_providers)} sample providers")


if __name__ == '__main__':
    db = Database()
    db.seed_sample_data()
    
    print("\n📍 All Providers:")
    for provider in db.get_all_providers():
        print(f"  - {provider['name']} ({provider['service_type']}) - Rating: {provider['rating']}")
