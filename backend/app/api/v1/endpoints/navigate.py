"""Navigation endpoints - campus pathfinding."""

from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Dict, Optional
from pydantic import BaseModel
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class Location(BaseModel):
    """Location schema."""
    id: str
    name: str
    building: str
    floor: Optional[str] = None
    coordinates: Optional[Dict[str, float]] = None  # {"x": 0, "y": 0}


class RouteStep(BaseModel):
    """Route step schema."""
    instruction: str
    from_location: str
    to_location: str
    distance: Optional[float] = None  # in meters
    estimated_time: Optional[int] = None  # in seconds


class NavigationResponse(BaseModel):
    """Navigation response schema."""
    from_location: Location
    to_location: Location
    total_distance: float
    estimated_time: int
    steps: List[RouteStep]


# Temporary graph data structure (replace with database in Phase 2)
CAMPUS_GRAPH = {
    "main_entrance": {
        "name": "Main Entrance",
        "building": "Main Gate",
        "neighbors": {
            "admin_block": 50,
            "library": 100,
        }
    },
    "admin_block": {
        "name": "Administration Block",
        "building": "Admin Building",
        "neighbors": {
            "main_entrance": 50,
            "cs_dept": 75,
            "library": 60,
        }
    },
    "cs_dept": {
        "name": "Computer Science Department",
        "building": "Engineering Block A",
        "floor": "2nd Floor",
        "neighbors": {
            "admin_block": 75,
            "library": 40,
            "lab_1": 20,
        }
    },
    "library": {
        "name": "Central Library",
        "building": "Library Building",
        "neighbors": {
            "main_entrance": 100,
            "admin_block": 60,
            "cs_dept": 40,
            "cafeteria": 80,
        }
    },
    "lab_1": {
        "name": "Computer Lab 1",
        "building": "Engineering Block A",
        "floor": "2nd Floor",
        "neighbors": {
            "cs_dept": 20,
        }
    },
    "cafeteria": {
        "name": "Student Cafeteria",
        "building": "Cafeteria Building",
        "neighbors": {
            "library": 80,
        }
    },
}


def dijkstra_shortest_path(graph: dict, start: str, end: str) -> tuple:
    """
    Find shortest path using Dijkstra's algorithm.
    Returns (total_distance, path).
    """
    if start not in graph or end not in graph:
        return None, None
    
    # Initialize distances
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    previous = {node: None for node in graph}
    unvisited = set(graph.keys())
    
    while unvisited:
        # Find node with minimum distance
        current = min(unvisited, key=lambda node: distances[node])
        
        if distances[current] == float('inf'):
            break
        
        if current == end:
            break
        
        unvisited.remove(current)
        
        # Update distances to neighbors
        for neighbor, distance in graph[current].get('neighbors', {}).items():
            new_distance = distances[current] + distance
            
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current
    
    # Reconstruct path
    if distances[end] == float('inf'):
        return None, None
    
    path = []
    current = end
    while current is not None:
        path.insert(0, current)
        current = previous[current]
    
    return distances[end], path


def generate_route_steps(path: List[str], graph: dict) -> List[RouteStep]:
    """Generate step-by-step navigation instructions."""
    steps = []
    
    for i in range(len(path) - 1):
        from_loc = path[i]
        to_loc = path[i + 1]
        
        distance = graph[from_loc]['neighbors'][to_loc]
        
        # Estimate walking time (assume 1.4 m/s walking speed)
        time_seconds = int(distance / 1.4)
        
        # Generate instruction
        instruction = f"Walk from {graph[from_loc]['name']} to {graph[to_loc]['name']}"
        
        if 'floor' in graph[to_loc] and 'floor' in graph[from_loc]:
            if graph[to_loc]['floor'] != graph[from_loc]['floor']:
                instruction += f" (Go to {graph[to_loc]['floor']})"
        
        steps.append(RouteStep(
            instruction=instruction,
            from_location=graph[from_loc]['name'],
            to_location=graph[to_loc]['name'],
            distance=distance,
            estimated_time=time_seconds,
        ))
    
    return steps


@router.get("/locations", response_model=List[Location])
async def get_all_locations():
    """Get list of all navigable locations on campus."""
    locations = []
    
    for loc_id, data in CAMPUS_GRAPH.items():
        locations.append(Location(
            id=loc_id,
            name=data['name'],
            building=data['building'],
            floor=data.get('floor'),
        ))
    
    return locations


@router.post("/route", response_model=NavigationResponse)
async def get_navigation_route(
    from_location: str = Query(..., description="Starting location ID"),
    to_location: str = Query(..., description="Destination location ID"),
):
    """
    Get navigation route between two locations.
    
    Returns step-by-step directions with distance and time estimates.
    """
    # Validate locations
    if from_location not in CAMPUS_GRAPH:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Starting location '{from_location}' not found",
        )
    
    if to_location not in CAMPUS_GRAPH:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Destination '{to_location}' not found",
        )
    
    # Find shortest path
    total_distance, path = dijkstra_shortest_path(CAMPUS_GRAPH, from_location, to_location)
    
    if path is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No route found from '{from_location}' to '{to_location}'",
        )
    
    # Generate route steps
    steps = generate_route_steps(path, CAMPUS_GRAPH)
    
    # Calculate total time
    total_time = sum(step.estimated_time for step in steps)
    
    # Build response
    from_data = CAMPUS_GRAPH[from_location]
    to_data = CAMPUS_GRAPH[to_location]
    
    response = NavigationResponse(
        from_location=Location(
            id=from_location,
            name=from_data['name'],
            building=from_data['building'],
            floor=from_data.get('floor'),
        ),
        to_location=Location(
            id=to_location,
            name=to_data['name'],
            building=to_data['building'],
            floor=to_data.get('floor'),
        ),
        total_distance=total_distance,
        estimated_time=total_time,
        steps=steps,
    )
    
    logger.info(f"Route calculated: {from_location} -> {to_location} ({total_distance}m)")
    
    return response


@router.get("/search")
async def search_locations(
    query: str = Query(..., min_length=2),
):
    """
    Search for locations by name or building.
    """
    query_lower = query.lower()
    results = []
    
    for loc_id, data in CAMPUS_GRAPH.items():
        if (query_lower in data['name'].lower() or 
            query_lower in data['building'].lower()):
            results.append(Location(
                id=loc_id,
                name=data['name'],
                building=data['building'],
                floor=data.get('floor'),
            ))
    
    return {"results": results, "count": len(results)}
