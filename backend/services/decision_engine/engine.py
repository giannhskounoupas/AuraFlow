"""
Decision Engine - Reinforcement Learning based traffic light control
"""
import time
from typing import Dict, Optional
from enum import Enum
from utils.logging import setup_logging
from utils.config import get_settings
from services.computer_vision.detector import VehicleDetector

logger = setup_logging()
settings = get_settings()


class Direction(Enum):
    """Traffic directions"""
    NORTH = "north"
    SOUTH = "south"
    EAST = "east"
    WEST = "west"


class LightState(Enum):
    """Traffic light states"""
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"
    FLASHING_YELLOW = "flashing_yellow"


class DecisionEngine:
    """
    Main decision engine for traffic light control
    Uses vehicle counts to decide which direction gets green light
    """
    
    def __init__(self):
        self.intersections: Dict[str, Dict] = {}
        self.vehicle_detectors: Dict[str, VehicleDetector] = {}
        logger.info("DecisionEngine initialized")
    
    def register_intersection(
        self,
        intersection_id: str,
        detector: Optional[VehicleDetector] = None
    ):
        """
        Register a new intersection
        """
        if detector is None:
            detector = VehicleDetector()
        
        self.vehicle_detectors[intersection_id] = detector
        self.intersections[intersection_id] = {
            'current_state': {},  # direction -> LightState
            'last_change': time.time(),
            'emergency_active': False,
            'vehicle_counts': {}
        }
        
        logger.info(f"Registered intersection: {intersection_id}")
    
    def get_vehicle_counts(self, intersection_id: str) -> Dict:
        """
        Get current vehicle counts for an intersection
        """
        return self.intersections.get(
            intersection_id, {}
        ).get('vehicle_counts', {})
    
    def get_current_light_states(self, intersection_id: str) -> Dict:
        """
        Get current light states for all directions
        """
        return self.intersections.get(
            intersection_id, {}
        ).get('current_state', {})
    
    def update_vehicle_counts(
        self,
        intersection_id: str,
        counts: Dict[str, Dict]
    ):
        """
        Update vehicle counts from computer vision
        Called periodically (every second or so)
        """
        if intersection_id not in self.intersections:
            self.register_intersection(intersection_id)
        
        self.intersections[intersection_id]['vehicle_counts'] = counts
    
    def make_decision(self, intersection_id: str) -> Dict[str, any]:
        """
        Make a decision about which direction should get green light
        This is a simplified greedy algorithm - in production, use RL
        
        Returns:
            Decision dict with direction, state, and duration
        """
        if intersection_id not in self.intersections:
            logger.warning(f"Intersection {intersection_id} not registered")
            return {}
        
        intersection = self.intersections[intersection_id]
        vehicle_counts = intersection['vehicle_counts']
        current_states = intersection['current_state']
        
        # If emergency is active, don't change
        if intersection['emergency_active']:
            return {}
        
        # Find direction with longest queue
        max_queue = 0
        priority_direction = None
        
        for direction, counts in vehicle_counts.items():
            queue_length = counts.get('queue_length', 0)
            if queue_length > max_queue:
                max_queue = queue_length
                priority_direction = direction
        
        # If no significant queue, maintain current state or rotate
        if max_queue < 2:
            # Minimal traffic - could implement "all-red" or short cycles
            return {}
        
        # Check if we need to change state
        # Simple logic: if current green has low queue and another has high queue, switch
        
        current_green = None
        for direction, state in current_states.items():
            if state == LightState.GREEN:
                current_green = direction
                break
        
        # If priority direction is already green, extend green time
        if priority_direction == current_green:
            return {
                'action': 'extend',
                'direction': priority_direction,
                'duration': min(max_queue * 2, settings.MAX_GREEN_TIME)
            }
        
        # Otherwise, switch to priority direction
        return {
            'action': 'switch',
            'direction': priority_direction,
            'duration': min(max_queue * 3, settings.MAX_GREEN_TIME)
        }
    
    def emergency_override(
        self,
        intersection_id: str,
        direction: str,
        duration: int
    ):
        """
        Emergency override - immediately set green for direction
        """
        if intersection_id not in self.intersections:
            return
        
        intersection = self.intersections[intersection_id]
        intersection['emergency_active'] = True
        intersection['current_state'][direction] = LightState.GREEN
        
        # Set all other directions to red
        for dir_key in intersection['current_state'].keys():
            if dir_key != direction:
                intersection['current_state'][dir_key] = LightState.RED
        
        logger.warning(
            f"Emergency override: intersection={intersection_id}, "
            f"direction={direction}, duration={duration}s"
        )
    
    def clear_emergency(self, intersection_id: str):
        """
        Clear emergency state and return to normal operation
        """
        if intersection_id in self.intersections:
            self.intersections[intersection_id]['emergency_active'] = False
            logger.info(f"Emergency cleared for intersection: {intersection_id}")

