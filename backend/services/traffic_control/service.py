"""
gRPC Service Implementation for Traffic Control
"""
from typing import Iterator
import time
from proto import traffic_control_pb2_grpc as pb2_grpc
from proto import traffic_control_pb2 as pb2
from utils.logging import setup_logging
from services.decision_engine.engine import DecisionEngine

logger = setup_logging()


class TrafficControlService(pb2_grpc.TrafficControlServiceServicer):
    """
    Implementation of Traffic Control gRPC service
    Handles real-time traffic light control commands
    """
    
    def __init__(self):
        self.decision_engine = DecisionEngine()
        self.active_emergencies = {}  # intersection_id -> emergency_info
        logger.info("TrafficControlService initialized")
    
    def UpdateTrafficLight(
        self,
        request: pb2.TrafficLightRequest,
        context
    ) -> pb2.TrafficLightResponse:
        """
        Update traffic light state for a specific direction
        Called by the decision engine or manual override
        """
        try:
            intersection_id = request.intersection_id
            direction = request.direction
            state = request.state
            duration = request.duration_seconds
            
            logger.info(
                f"Updating traffic light: intersection={intersection_id}, "
                f"direction={direction}, state={state}, duration={duration}s"
            )
            
            # TODO: Send command to actual PLC/Traffic Controller
            # This is where we'd interface with the physical hardware
            
            # For now, we'll simulate the update
            success = True  # In production, check if PLC acknowledged
            
            return pb2.TrafficLightResponse(
                success=success,
                message="Traffic light updated successfully",
                current_state=state,
                updated_at=int(time.time() * 1000)
            )
            
        except Exception as e:
            logger.error(f"Error updating traffic light: {e}", exc_info=True)
            return pb2.TrafficLightResponse(
                success=False,
                message=f"Error: {str(e)}",
                current_state=pb2.LightState.RED,
                updated_at=int(time.time() * 1000)
            )
    
    def GetIntersectionState(
        self,
        request: pb2.IntersectionStateRequest,
        context
    ) -> pb2.IntersectionStateResponse:
        """
        Get current state of an intersection
        Returns vehicle counts and current light states
        """
        try:
            intersection_id = request.intersection_id
            
            # Get vehicle counts from decision engine
            vehicle_counts = self.decision_engine.get_vehicle_counts(intersection_id)
            
            # Get current light states (from cache/state management)
            current_lights = self.decision_engine.get_current_light_states(intersection_id)
            
            # Convert to protobuf format
            pb_vehicle_counts = []
            for direction, count_data in vehicle_counts.items():
                pb_vehicle_counts.append(pb2.VehicleCount(
                    direction=direction,
                    queue_length=count_data.get('queue_length', 0),
                    moving_count=count_data.get('moving_count', 0),
                    average_speed=count_data.get('average_speed', 0.0)
                ))
            
            # Convert light states to map
            lights_map = {
                str(k): v for k, v in current_lights.items()
            }
            
            return pb2.IntersectionStateResponse(
                intersection_id=intersection_id,
                vehicle_counts=pb_vehicle_counts,
                current_lights=lights_map,
                timestamp=int(time.time() * 1000),
                is_emergency_active=intersection_id in self.active_emergencies
            )
            
        except Exception as e:
            logger.error(f"Error getting intersection state: {e}", exc_info=True)
            return pb2.IntersectionStateResponse(
                intersection_id=request.intersection_id,
                vehicle_counts=[],
                current_lights={},
                timestamp=int(time.time() * 1000),
                is_emergency_active=False
            )
    
    def StreamTrafficUpdates(
        self,
        request: pb2.TrafficUpdateRequest,
        context
    ) -> Iterator[pb2.TrafficUpdateResponse]:
        """
        Stream real-time traffic updates for an intersection
        Useful for monitoring dashboards
        """
        intersection_id = request.intersection_id
        logger.info(f"Starting traffic update stream for intersection: {intersection_id}")
        
        try:
            while context.is_active():
                # Get current vehicle counts
                vehicle_counts = self.decision_engine.get_vehicle_counts(intersection_id)
                
                # Convert to protobuf
                pb_vehicle_counts = []
                for direction, count_data in vehicle_counts.items():
                    pb_vehicle_counts.append(pb2.VehicleCount(
                        direction=direction,
                        queue_length=count_data.get('queue_length', 0),
                        moving_count=count_data.get('moving_count', 0),
                        average_speed=count_data.get('average_speed', 0.0)
                    ))
                
                yield pb2.TrafficUpdateResponse(
                    intersection_id=intersection_id,
                    vehicle_counts=pb_vehicle_counts,
                    timestamp=int(time.time() * 1000)
                )
                
                # Wait before next update
                time.sleep(1)  # Update every second
                
        except Exception as e:
            logger.error(f"Error in traffic update stream: {e}", exc_info=True)
    
    def EmergencyOverride(
        self,
        request: pb2.EmergencyRequest,
        context
    ) -> pb2.EmergencyResponse:
        """
        Emergency override for ambulances, fire trucks, etc.
        Immediately gives green light to the approaching direction
        """
        try:
            intersection_id = request.intersection_id
            approach_direction = request.approach_direction
            emergency_type = request.emergency_type
            priority = request.priority
            
            logger.warning(
                f"Emergency override activated: intersection={intersection_id}, "
                f"direction={approach_direction}, type={emergency_type}, priority={priority}"
            )
            
            # Store active emergency
            self.active_emergencies[intersection_id] = {
                'direction': approach_direction,
                'type': emergency_type,
                'priority': priority,
                'timestamp': time.time()
            }
            
            # Immediately set green for approaching direction
            # Duration based on priority (higher priority = longer green)
            duration = 10 + (priority * 2)  # 12-30 seconds
            
            # Update traffic light via decision engine
            self.decision_engine.emergency_override(
                intersection_id=intersection_id,
                direction=approach_direction,
                duration=duration
            )
            
            return pb2.EmergencyResponse(
                success=True,
                message=f"Emergency green light activated for {emergency_type}",
                green_direction=approach_direction,
                duration_seconds=duration
            )
            
        except Exception as e:
            logger.error(f"Error in emergency override: {e}", exc_info=True)
            return pb2.EmergencyResponse(
                success=False,
                message=f"Error: {str(e)}",
                green_direction=pb2.Direction.NORTH,
                duration_seconds=0
            )
    
    def HealthCheck(
        self,
        request: pb2.HealthCheckRequest,
        context
    ) -> pb2.HealthCheckResponse:
        """
        Health check endpoint
        """
        return pb2.HealthCheckResponse(
            healthy=True,
            status="operational",
            timestamp=int(time.time() * 1000)
        )

