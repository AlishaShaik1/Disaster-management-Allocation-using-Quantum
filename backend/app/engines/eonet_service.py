import httpx
import logging
from typing import Dict, List, Any
import random
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class EONETService:
    """Service to fetch live disaster data from NASA EONET."""

    def __init__(self):
        self.base_url = "https://eonet.gsfc.nasa.gov/api/v3"
        self.category_mapping = {
            "Wildfires": "wildfire",
            "Severe Storms": "cyclone",
            "Floods": "flood",
            "Earthquakes": "earthquake",
            "Volcanoes": "volcano",
            "Landslides": "landslide",
            "Sea and Lake Ice": "tsunami", # Just mapped for UI safety
            "Snow": "cyclone"
        }

    async def get_active_events(self) -> List[Dict[str, Any]]:
        """Fetch active events and format them for the dashboard."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/events?status=open&limit=20")
                response.raise_for_status()
                data = response.json()
        except Exception as e:
            logger.error(f"Failed to fetch EONET data: {e}")
            return [] # fallback to empty list instead of crashing

        events = []
        for event in data.get("events", []):
            try:
                # EONET categorizes events
                categories = event.get("categories", [])
                if not categories:
                    continue
                
                cat_title = categories[0].get("title", "")
                disaster_type = self.category_mapping.get(cat_title, "flood") # fallback to flood
                
                # Get latest geometry (coordinates)
                geometries = event.get("geometry", [])
                if not geometries:
                    continue
                
                latest_geo = geometries[-1]
                coords = latest_geo.get("coordinates", [0, 0])
                
                # Some events are polygons. We just take the first point if so.
                if isinstance(coords[0], list):
                     coords = coords[0]
                     if isinstance(coords[0], list):
                         coords = coords[0]

                lon, lat = coords[0], coords[1]
                
                # Generate realistic sounding metrics for the demo
                severity_score = round(random.uniform(5.0, 9.5), 1)
                severity_level = "critical" if severity_score > 8 else "high" if severity_score > 6 else "moderate"
                affected_population = random.randint(10000, 500000)
                resources = random.randint(10, 100)

                events.append({
                    "zone_id": event.get("id"),
                    "zone_name": event.get("title")[:30] + ("..." if len(event.get("title")) > 30 else ""),
                    "latitude": lat,
                    "longitude": lon,
                    "disaster_type": disaster_type,
                    "severity_score": severity_score,
                    "severity_level": severity_level,
                    "affected_population": affected_population,
                    "status": "active",
                    "resources_deployed": resources,
                })
            except Exception as e:
                logger.warning(f"Error parsing EONET event {event.get('id')}: {e}")
                continue
                
        return events

# Singleton
eonet_service = EONETService()
