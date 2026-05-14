#!/usr/bin/env python3
"""
Setup script for Antigravity AI Service Orchestrator
Initializes database, seeds sample data, and guides through Google Maps setup
"""

import os
import sys
from db_models import Database

def print_banner():
    """Print welcome banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════════╗
    ║  Antigravity AI Service Orchestrator - Setup & Initialization   ║
    ║  SQLite Database + Google Maps Integration                      ║
    ╚══════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def setup_database():
    """Initialize and seed database"""
    print("\n📊 Setting up SQLite Database...")
    
    try:
        db = Database()
        print("✓ Database initialized successfully")
        
        print("\n🌱 Seeding sample provider data...")
        db.seed_sample_data()
        
        print("\n📋 Providers in database:")
        providers = db.get_all_providers()
        for p in providers:
            print(f"   • {p['name']} ({p['service_type']}) - {p['rating']}⭐ @ ({p['latitude']}, {p['longitude']})")
        
        return True
    except Exception as e:
        print(f"✗ Error setting up database: {e}")
        return False

def setup_google_maps():
    """Guide user through Google Maps API setup"""
    print("\n" + "="*70)
    print("🗺️  Google Maps API Setup")
    print("="*70)
    
    setup_guide = """
    To use Google Maps features, follow these steps:
    
    1. Go to: https://console.cloud.google.com/
    
    2. Create a new project:
       - Click "Select a Project" → "New Project"
       - Name it "Antigravity Service Booking"
       - Click "Create"
    
    3. Enable required APIs:
       a) Search for "Maps JavaScript API" → Click → Enable
       b) Search for "Geocoding API" → Click → Enable
       c) Search for "Distance Matrix API" → Click → Enable
       d) Search for "Maps Static API" → Click → Enable
    
    4. Create API Key:
       - Go to Credentials (left sidebar)
       - Click "Create Credentials" → "API Key"
       - Copy the API key
    
    5. Set environment variable:
       
       On Windows (PowerShell):
       $env:GOOGLE_MAPS_API_KEY = "your_api_key_here"
       
       On Windows (Command Prompt):
       set GOOGLE_MAPS_API_KEY=your_api_key_here
       
       On macOS/Linux:
       export GOOGLE_MAPS_API_KEY="your_api_key_here"
    
    6. Verify installation:
       python -c "import os; print('API Key set!' if os.getenv('GOOGLE_MAPS_API_KEY') else 'API Key NOT set')"
    """
    
    print(setup_guide)
    
    api_key = os.getenv('GOOGLE_MAPS_API_KEY')
    if api_key:
        print(f"✓ Google Maps API Key is configured!")
    else:
        print("⚠ Google Maps API Key not configured (optional)")

def show_usage():
    """Show usage instructions"""
    print("\n" + "="*70)
    print("🚀 Quick Start")
    print("="*70)
    
    usage = """
    1. Run the AI Chatbot (Command Line):
       python chat.py
    
    2. Start the FastAPI Server:
       pip install -r requirements.txt
       uvicorn api:app --reload
    
    3. Interactive API Documentation:
       Open http://localhost:8000/docs
    
    4. Health Check:
       curl http://localhost:8000/api/v2/health
    
    5. Example API Calls:
    
       Get all providers:
       curl http://localhost:8000/api/v2/providers
    
       Get providers by service:
       curl http://localhost:8000/api/v2/providers/service/AC%20Technician
    
       View interactive map:
       Open http://localhost:8000/api/v2/map/interactive in browser
    
       Create a booking:
       curl -X POST http://localhost:8000/api/v2/bookings \\
         -H "Content-Type: application/json" \\
         -d '{{
           "provider_id": 1,
           "customer_name": "John Doe",
           "customer_phone": "03001234567",
           "booked_date": "2024-05-15",
           "booked_time": "10:00",
           "service_type": "AC Repair"
         }}'
    
    6. AI Orchestration:
       curl -X POST http://localhost:8000/api/v1/request \\
         -H "Content-Type: application/json" \\
         -d '{{
           "user_input": "I need an AC technician in G-13 today at 3pm"
         }}'
    """
    
    print(usage)

def show_database_schema():
    """Show database schema information"""
    print("\n" + "="*70)
    print("📋 Database Schema")
    print("="*70)
    
    schema = """
    TABLE: providers
    ├── id (INTEGER, PRIMARY KEY)
    ├── name (TEXT, NOT NULL)
    ├── service_type (TEXT, NOT NULL)
    ├── contact_phone (TEXT)
    ├── contact_email (TEXT)
    ├── latitude (REAL, NOT NULL)
    ├── longitude (REAL, NOT NULL)
    ├── address (TEXT)
    ├── rating (REAL, DEFAULT 4.5)
    ├── total_reviews (INTEGER, DEFAULT 0)
    ├── available (BOOLEAN, DEFAULT 1)
    ├── bio (TEXT)
    ├── experience_years (INTEGER)
    └── created_at, updated_at (TIMESTAMP)
    
    TABLE: bookings
    ├── id (INTEGER, PRIMARY KEY)
    ├── provider_id (INTEGER, FOREIGN KEY → providers.id)
    ├── customer_name (TEXT, NOT NULL)
    ├── customer_phone (TEXT)
    ├── customer_email (TEXT)
    ├── service_type (TEXT, NOT NULL)
    ├── booked_date (DATE, NOT NULL)
    ├── booked_time (TIME, NOT NULL)
    ├── duration_minutes (INTEGER, DEFAULT 60)
    ├── status (TEXT, DEFAULT 'pending')
    ├── notes (TEXT)
    ├── amount (REAL)
    ├── payment_status (TEXT, DEFAULT 'unpaid')
    ├── booking_reference (TEXT, UNIQUE)
    └── created_at, updated_at (TIMESTAMP)
    
    Supported Status Values:
    - pending: Booking awaiting confirmation
    - confirmed: Service confirmed by provider
    - in_progress: Service is ongoing
    - completed: Service finished
    - cancelled: Booking cancelled
    """
    
    print(schema)

def main():
    """Main setup flow"""
    print_banner()
    
    # Setup database
    if not setup_database():
        print("\n✗ Setup failed. Please check your installation.")
        sys.exit(1)
    
    # Show schema
    show_database_schema()
    
    # Google Maps setup
    setup_google_maps()
    
    # Show usage
    show_usage()
    
    print("\n" + "="*70)
    print("✅ Setup Complete!")
    print("="*70)
    print("\nNext Steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Set Google Maps API key (optional)")
    print("3. Run the chatbot: python chat.py")
    print("   OR")
    print("4. Start API server: uvicorn api:app --reload")
    print("\nNeed help? Check the README.md file!")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
