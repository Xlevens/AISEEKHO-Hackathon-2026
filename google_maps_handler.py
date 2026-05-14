"""
Google Maps Integration for Provider Mapping
"""
from typing import List, Dict, Tuple
import requests

class GoogleMapsHandler:
    """Handle Google Maps API integration for provider mapping"""
    
    def __init__(self, api_key: str):
        """
        Initialize Google Maps handler
        
        Args:
            api_key: Google Maps API key
                    Get it from: https://console.cloud.google.com/apis/credentials
                    Enable Maps JavaScript API, Geocoding API, and Places API
        """
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api"
    
    def geocode_address(self, address: str) -> Dict:
        """
        Convert address to coordinates using Geocoding API
        
        Args:
            address: Physical address string
            
        Returns:
            Dict with latitude, longitude, formatted_address
        """
        try:
            url = f"{self.base_url}/geocode/json"
            params = {
                'address': address,
                'key': self.api_key
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if data.get('results'):
                location = data['results'][0]['geometry']['location']
                return {
                    'latitude': location['lat'],
                    'longitude': location['lng'],
                    'formatted_address': data['results'][0]['formatted_address'],
                    'success': True
                }
            else:
                error_msg = data.get('error_message', data.get('status', 'Address not found'))
                return {'success': False, 'error': error_msg}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_distance_matrix(self, origins: List[Tuple[float, float]], 
                           destinations: List[Tuple[float, float]]) -> Dict:
        """
        Get distances between multiple points
        
        Args:
            origins: List of (latitude, longitude) tuples
            destinations: List of (latitude, longitude) tuples
            
        Returns:
            Distance matrix data
        """
        try:
            url = f"{self.base_url}/distancematrix/json"
            
            origins_str = '|'.join([f"{lat},{lng}" for lat, lng in origins])
            destinations_str = '|'.join([f"{lat},{lng}" for lat, lng in destinations])
            
            params = {
                'origins': origins_str,
                'destinations': destinations_str,
                'key': self.api_key
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            return {
                'success': True,
                'data': data
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def generate_map_url(self, providers: List[Dict], zoom: int = 12) -> str:
        """
        Generate Google Maps URL with provider markers
        
        Args:
            providers: List of provider dictionaries with latitude/longitude
            zoom: Map zoom level
            
        Returns:
            Google Maps Static Map URL
        """
        if not providers:
            return None
        
        # Start with first provider center
        center_lat = providers[0]['latitude']
        center_lng = providers[0]['longitude']
        
        url = f"{self.base_url}/staticmap?center={center_lat},{center_lng}&zoom={zoom}&size=800x600"
        
        # Add markers for each provider
        for i, provider in enumerate(providers):
            label = chr(65 + i)  # A, B, C, etc.
            url += f"&markers=label:{label}|{provider['latitude']},{provider['longitude']}"
        
        url += f"&key={self.api_key}"
        
        return url
    
    def generate_embed_map_html(self, providers: List[Dict], width: str = "100%", height: str = "600px") -> str:
        """
        Generate HTML for embedded interactive map
        
        Args:
            providers: List of provider dictionaries
            width: Map width (CSS value)
            height: Map height (CSS value)
            
        Returns:
            HTML code for embedded map
        """
        if not providers:
            return "<p>No providers to display</p>"
        
        # Create markers JSON
        markers = [
            {
                'lat': p['latitude'],
                'lng': p['longitude'],
                'title': p['name'],
                'info': f"{p['name']}<br>{p['service_type']}<br>Rating: {p['rating']} ⭐"
            }
            for p in providers
        ]
        
        markers_json = str(markers).replace("'", '"')
        
        html = f"""
        <div id="map" style="width: {width}; height: {height}; border-radius: 8px;"></div>
        
        <script>
            var map;
            var markers = {markers_json};
            
            function initMap() {{
                var center = {{lat: {providers[0]['latitude']}, lng: {providers[0]['longitude']}}};
                map = new google.maps.Map(document.getElementById('map'), {{
                    zoom: 13,
                    center: center
                }});
                
                markers.forEach((markerData, index) => {{
                    var marker = new google.maps.Marker({{
                        position: {{lat: markerData.lat, lng: markerData.lng}},
                        map: map,
                        title: markerData.title,
                        label: String.fromCharCode(65 + index)
                    }});
                    
                    var infoWindow = new google.maps.InfoWindow({{
                        content: markerData.info
                    }});
                    
                    marker.addListener('click', () => {{
                        infoWindow.open(map, marker);
                    }});
                }});
            }}
            
            window.addEventListener('load', initMap);
        </script>
        """
        
        return html
    
    def get_place_details(self, place_id: str) -> Dict:
        """
        Get details about a place from Google Places API
        
        Args:
            place_id: Google Places ID
            
        Returns:
            Place details dictionary
        """
        try:
            url = f"{self.base_url}/place/details/json"
            params = {
                'place_id': place_id,
                'key': self.api_key,
                'fields': 'name,formatted_address,geometry,rating,reviews'
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            return {
                'success': True,
                'data': data.get('result')
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}


# Setup Instructions
GOOGLE_MAPS_SETUP = """
📍 Google Maps API Setup Instructions:

1. Go to: https://console.cloud.google.com/
2. Create a new project or select existing one
3. Enable these APIs:
   - Maps JavaScript API
   - Geocoding API
   - Distance Matrix API
   - Maps Static API
4. Create an API key (Credentials → Create Credentials → API Key)
5. Set environment variable:
   export GOOGLE_MAPS_API_KEY="your_api_key_here"
   
6. Or use in code:
   maps_handler = GoogleMapsHandler("your_api_key_here")
"""
