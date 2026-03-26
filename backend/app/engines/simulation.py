"""
Simulation Engine
Allows authorities to simulate disaster scenarios and see predicted outcomes
with resource allocation recommendations.
"""

import numpy as np
import uuid
from typing import List, Dict
from app.models.schemas import (
    SimulationConfig, SimulationResult, SimulationZoneResult,
    LocationData, DisasterType, ResourcePool, ResourceDemand,
    ZoneDemand, AllocationRequest,
)
from app.engines.demand_forecasting import demand_engine
from app.engines.quantum_optimization import quantum_engine


class SimulationEngine:
    """
    Runs disaster simulations with configurable parameters.
    Generates realistic zone data and runs the full pipeline.
    """

    # Zone name templates by disaster type
    ZONE_NAMES = {
        DisasterType.FLOOD: [
            "Riverbank District", "Lowland Valley", "Coastal Settlement",
            "Delta Region", "Flood Plain Area", "Wetland Zone",
            "Lake Shore Community", "Canal District", "Estuary Zone",
            "Marsh Settlement", "Riverside Town", "Basin Area",
            "Creek Valley", "Harbor District", "Lagoon Zone",
            "Swamp Edge", "Tributary Town", "Waterfront Area",
            "Pond District", "Dam Downstream"
        ],
        DisasterType.EARTHQUAKE: [
            "Downtown Core", "Industrial Zone", "Residential Heights",
            "Old Town District", "Commercial Center", "University Area",
            "Hospital District", "Transport Hub", "Suburban Ring",
            "Historic Quarter", "Market Boulevard", "Tech District",
            "Cultural Center", "Port Area", "Financial District",
            "Government Quarter", "Railway Station Area", "Shopping District",
            "Stadium Zone", "Airport Vicinity"
        ],
        DisasterType.CYCLONE: [
            "Beachfront Area", "Coastal Village", "Marina District",
            "Island Settlement", "Shore Community", "Harbor Town",
            "Fishing Village", "Resort Area", "Palm Coast",
            "Bay District", "Peninsula Zone", "Cliff Side",
            "Lighthouse Point", "Cove Settlement", "Beach Road",
            "Pier District", "Seaside Colony", "Tidal Zone",
            "Windward Coast", "Leeward Shore"
        ],
        DisasterType.WILDFIRE: [
            "Forest Edge", "Mountain Village", "Dry Canyon",
            "Brush Country", "Pine Ridge", "Oak Valley",
            "Timber Zone", "Grassland Area", "Chaparral Hills",
            "Woodland Park", "Desert Border", "Ranch District",
            "Vineyard Valley", "Hill Station", "Sage Plateau",
            "Cedar Grove", "Meadow Town", "Prairie Edge",
            "Foothill Community", "Ridge Settlement"
        ],
        DisasterType.TSUNAMI: [
            "Coastal Strip", "Beach Town", "Port City",
            "Island Village", "Shore Boulevard", "Waterfront Zone",
            "Harbor Settlement", "Bay Area", "Headland District",
            "Cove Village", "Seawall District", "Reef Town",
            "Atoll Community", "Breakwater Zone", "Inlet Settlement",
            "Sandbar District", "Cliff Coast", "Shoal Area",
            "Tide Pool Zone", "Barrier Island"
        ],
        DisasterType.LANDSLIDE: [
            "Hillside Village", "Mountain Pass", "Steep Valley",
            "Cliff Settlement", "Ridge Community", "Gorge District",
            "Slope Town", "Terrace Village", "Ravine Area",
            "Bluff Settlement", "Escarpment Zone", "Canyon Edge",
            "Highland District", "Foothill Town", "Summit Village",
            "Pass Community", "Crest Settlement", "Valley Floor",
            "Mesa District", "Plateau Edge"
        ],
    }

    def __init__(self):
        pass

    def _generate_zones(self, config: SimulationConfig) -> List[Dict]:
        """Generate realistic disaster zones around the epicenter."""
        zones = []
        n = config.num_zones
        names = self.ZONE_NAMES.get(config.disaster_type, self.ZONE_NAMES[DisasterType.FLOOD])

        for i in range(n):
            # Generate zone positions around epicenter
            angle = 2 * np.pi * i / n + np.random.uniform(-0.3, 0.3)
            distance = np.random.uniform(0.2, 1.0) * config.affected_radius_km / 111  # km to degrees approx
            
            lat = config.epicenter.latitude + distance * np.cos(angle)
            lon = config.epicenter.longitude + distance * np.sin(angle)
            
            # Severity decreases with distance from epicenter
            dist_factor = 1 - (distance * 111 / config.affected_radius_km)
            base_severity = config.magnitude * dist_factor * np.random.uniform(0.7, 1.0)
            severity = np.clip(base_severity, 1, 10)

            # Population varies
            population = int(np.random.uniform(5000, 200000))
            affected_pop = int(population * severity / 12)

            # Damage percentage
            damage = np.clip(severity / 10 * np.random.uniform(0.8, 1.2), 0, 1)

            zones.append({
                "zone_id": f"zone_{i+1:03d}",
                "zone_name": names[i % len(names)],
                "latitude": round(lat, 4),
                "longitude": round(lon, 4),
                "severity_score": round(severity, 2),
                "affected_population": affected_pop,
                "damage_percentage": round(damage * 100, 1),
                "accessibility_score": round(np.random.uniform(0.2, 0.9), 2),
            })

        return zones

    def _generate_evacuation_routes(self, zones: List[Dict], epicenter: LocationData) -> List[Dict]:
        """Generate evacuation route recommendations."""
        routes = []
        safe_points = [
            {"name": "Emergency Shelter Alpha", "lat": epicenter.latitude + 0.5, "lon": epicenter.longitude + 0.3},
            {"name": "Relief Camp Bravo", "lat": epicenter.latitude - 0.4, "lon": epicenter.longitude + 0.5},
            {"name": "Safe Zone Charlie", "lat": epicenter.latitude + 0.3, "lon": epicenter.longitude - 0.4},
        ]

        for zone in sorted(zones, key=lambda z: -z["severity_score"])[:5]:
            safe = safe_points[np.random.randint(len(safe_points))]
            distance_km = np.sqrt(
                (zone["latitude"] - safe["lat"])**2 +
                (zone["longitude"] - safe["lon"])**2
            ) * 111

            routes.append({
                "from_zone": zone["zone_name"],
                "to_safe_point": safe["name"],
                "distance_km": round(distance_km, 1),
                "estimated_time_minutes": int(distance_km * 3 + np.random.uniform(10, 30)),
                "route_status": np.random.choice(["clear", "partially_blocked", "congested"], p=[0.5, 0.3, 0.2]),
                "recommended_transport": np.random.choice(["vehicle", "helicopter", "boat", "foot"]),
                "capacity_people": int(np.random.uniform(500, 5000)),
            })

        return routes

    def _generate_timeline(self, config: SimulationConfig, zones: List[Dict]) -> List[Dict]:
        """Generate disaster event timeline."""
        timeline = [
            {
                "time_offset_hours": 0,
                "event": f"{config.disaster_type.value.upper()} detected",
                "severity": "initial",
                "description": f"Magnitude {config.magnitude} {config.disaster_type.value} detected at ({config.epicenter.latitude}, {config.epicenter.longitude})",
            },
            {
                "time_offset_hours": 0.5,
                "event": "Alert issued",
                "severity": "warning",
                "description": "Emergency alert issued to all affected zones",
            },
            {
                "time_offset_hours": 1,
                "event": "First responders deployed",
                "severity": "response",
                "description": f"Initial rescue teams deployed to {len(zones)} identified zones",
            },
            {
                "time_offset_hours": 2,
                "event": "Quantum optimization complete",
                "severity": "optimization",
                "description": "QAOA optimization computed optimal resource distribution",
            },
            {
                "time_offset_hours": 3,
                "event": "Full deployment initiated",
                "severity": "deployment",
                "description": "All allocated resources en route to assigned zones",
            },
        ]

        # Add zone-specific events
        for zone in sorted(zones, key=lambda z: -z["severity_score"])[:3]:
            timeline.append({
                "time_offset_hours": round(np.random.uniform(1, 6), 1),
                "event": f"Critical situation at {zone['zone_name']}",
                "severity": "critical",
                "description": f"Severity {zone['severity_score']}/10, {zone['affected_population']:,} affected",
            })

        timeline.sort(key=lambda t: t["time_offset_hours"])
        return timeline

    def run_simulation(self, config: SimulationConfig) -> SimulationResult:
        """Execute full disaster simulation."""
        # Generate zones
        zone_data = self._generate_zones(config)

        # Default resources if not provided
        resources = config.available_resources or ResourcePool()

        # Create zone demand objects for optimization
        zone_demands = []
        for zd in zone_data:
            demand = ResourceDemand(
                food_packets=int(zd["affected_population"] * 0.5),
                water_liters=int(zd["affected_population"] * 3),
                medical_teams=max(1, int(zd["severity_score"])),
                rescue_teams=max(1, int(zd["severity_score"] * 0.8)),
                ambulances=max(1, int(zd["severity_score"] * 0.5)),
                temporary_shelters=max(10, int(zd["affected_population"] * 0.01)),
                blankets=int(zd["affected_population"] * 0.3),
                first_aid_kits=int(zd["affected_population"] * 0.1),
            )
            zone_demands.append(ZoneDemand(
                zone_id=zd["zone_id"],
                zone_name=zd["zone_name"],
                latitude=zd["latitude"],
                longitude=zd["longitude"],
                severity_score=zd["severity_score"],
                affected_population=zd["affected_population"],
                demand=demand,
                accessibility_score=zd["accessibility_score"],
            ))

        # Run quantum optimization
        alloc_request = AllocationRequest(
            available_resources=resources,
            zones=zone_demands,
            optimization_method="hybrid",
            max_iterations=20,
            priority_weight=0.7,
        )
        alloc_response = quantum_engine.optimize(alloc_request)

        # Build simulation zone results
        sim_zones = []
        alloc_map = {a.zone_id: a for a in alloc_response.allocations}
        
        for zd in zone_data:
            alloc = alloc_map.get(zd["zone_id"])
            allocated = {}
            coverage = 50.0
            if alloc:
                allocated = {
                    "rescue_teams": alloc.rescue_teams,
                    "medical_teams": alloc.medical_teams,
                    "helicopters": alloc.helicopters,
                    "food_trucks": alloc.food_trucks,
                    "ambulances": alloc.ambulances,
                    "boats": alloc.boats,
                    "drones": alloc.drones,
                }
                coverage = alloc.coverage_score

            urgency = "critical" if zd["severity_score"] >= 7 else (
                "high" if zd["severity_score"] >= 5 else (
                    "moderate" if zd["severity_score"] >= 3 else "low"
                )
            )

            sim_zones.append(SimulationZoneResult(
                zone_id=zd["zone_id"],
                zone_name=zd["zone_name"],
                latitude=zd["latitude"],
                longitude=zd["longitude"],
                severity_score=zd["severity_score"],
                affected_population=zd["affected_population"],
                damage_percentage=zd["damage_percentage"],
                evacuation_urgency=urgency,
                allocated_resources=allocated,
                coverage_score=coverage,
            ))

        # Generate evacuation routes and timeline
        evac_routes = self._generate_evacuation_routes(zone_data, config.epicenter)
        timeline = self._generate_timeline(config, zone_data)

        total_affected = sum(z["affected_population"] for z in zone_data)
        response_efficiency = round(
            alloc_response.total_coverage * 0.6 +
            min(100, 100 - len(zone_data) * 2) * 0.4,
            2
        )

        ai_summary = (
            f"Simulation of {config.disaster_type.value} (magnitude {config.magnitude}) "
            f"near {config.epicenter.region_name}. "
            f"{config.num_zones} zones identified with {total_affected:,} total affected population. "
            f"Quantum optimization achieved {alloc_response.optimization_score:.1f}% optimization score "
            f"with {alloc_response.total_coverage:.1f}% resource coverage. "
            f"Response efficiency: {response_efficiency:.1f}%."
        )

        return SimulationResult(
            simulation_id=str(uuid.uuid4())[:8],
            disaster_type=config.disaster_type,
            epicenter=config.epicenter,
            zones=sim_zones,
            total_affected=total_affected,
            optimization_score=alloc_response.optimization_score,
            response_efficiency=response_efficiency,
            evacuation_routes=evac_routes,
            timeline=timeline,
            ai_summary=ai_summary,
        )


# Singleton
simulation_engine = SimulationEngine()
