"""
Computer Vision Module - Vehicle Detection using YOLO
"""
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
from ultralytics import YOLO
from utils.logging import setup_logging
from utils.config import get_settings

logger = setup_logging()
settings = get_settings()


class VehicleDetector:
    """
    Vehicle detection using YOLO model
    Handles object detection, tracking, and counting
    """
    
    # Vehicle classes in COCO dataset
    VEHICLE_CLASSES = {
        2: 'car',
        3: 'motorcycle',
        5: 'bus',
        7: 'truck'
    }
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize YOLO model
        """
        self.model_path = model_path or settings.YOLO_MODEL_PATH
        try:
            self.model = YOLO(self.model_path)
            logger.info(f"Loaded YOLO model from {self.model_path}")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
        
        self.confidence_threshold = settings.CONFIDENCE_THRESHOLD
        self.frame_skip = settings.DETECTION_FPS  # Process every Nth frame
        self.frame_count = 0
        
        # For tracking vehicles across frames
        self.tracked_vehicles: Dict[int, Dict] = {}
        self.next_track_id = 0
        
        # Region of Interest (ROI) definitions
        # These define zones on the video for counting queued vs moving vehicles
        self.rois: Dict[str, np.ndarray] = {}  # direction -> polygon points
    
    def set_roi(self, direction: str, points: List[Tuple[int, int]]):
        """
        Set Region of Interest for a specific direction
        Used to define waiting zones (where stopped vehicles are counted)
        """
        self.rois[direction] = np.array(points, dtype=np.int32)
        logger.info(f"Set ROI for direction {direction}: {len(points)} points")
    
    def detect_vehicles(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect vehicles in a frame using YOLO
        
        Args:
            frame: Input image frame (BGR format)
            
        Returns:
            List of detected vehicles with bounding boxes and classes
        """
        self.frame_count += 1
        
        # Skip frames for performance (process every Nth frame)
        if self.frame_count % self.frame_skip != 0:
            return []
        
        try:
            # Run YOLO inference
            results = self.model(frame, conf=self.confidence_threshold, verbose=False)
            
            detections = []
            
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    # Get class ID
                    cls_id = int(box.cls[0])
                    
                    # Only process vehicle classes
                    if cls_id not in self.VEHICLE_CLASSES:
                        continue
                    
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0])
                    
                    # Calculate center point
                    center_x = int((x1 + x2) / 2)
                    center_y = int((y1 + y2) / 2)
                    
                    # Get vehicle class name
                    vehicle_type = self.VEHICLE_CLASSES[cls_id]
                    
                    detections.append({
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'center': (center_x, center_y),
                        'class': vehicle_type,
                        'confidence': confidence,
                        'class_id': cls_id
                    })
            
            return detections
            
        except Exception as e:
            logger.error(f"Error in vehicle detection: {e}", exc_info=True)
            return []
    
    def track_vehicles(
        self,
        detections: List[Dict],
        direction: str
    ) -> Tuple[int, int]:
        """
        Track vehicles and classify as queued or moving
        Uses simple centroid tracking
        
        Args:
            detections: List of detected vehicles
            direction: Direction being analyzed
            
        Returns:
            Tuple of (queued_count, moving_count)
        """
        if direction not in self.rois:
            # If no ROI defined, count all as moving
            return 0, len(detections)
        
        roi_polygon = self.rois[direction]
        queued_count = 0
        moving_count = 0
        
        for detection in detections:
            center = detection['center']
            
            # Check if vehicle center is inside ROI (waiting zone)
            is_in_roi = cv2.pointPolygonTest(
                roi_polygon,
                center,
                False
            ) >= 0
            
            if is_in_roi:
                queued_count += 1
            else:
                moving_count += 1
        
        return queued_count, moving_count
    
    def blur_sensitive_data(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Blur faces and license plates for GDPR compliance
        This is a simplified version - in production, you'd use specialized models
        
        Args:
            frame: Input frame
            detections: Vehicle detections
            
        Returns:
            Frame with blurred sensitive areas
        """
        if not settings.BLUR_FACES and not settings.BLUR_LICENSE_PLATES:
            return frame
        
        blurred_frame = frame.copy()
        
        for detection in detections:
            bbox = detection['bbox']
            x1, y1, x2, y2 = bbox
            
            # Blur license plate area (bottom part of vehicle)
            if settings.BLUR_LICENSE_PLATES:
                # Approximate license plate location (bottom 20% of bbox)
                plate_height = int((y2 - y1) * 0.2)
                plate_y1 = y2 - plate_height
                
                roi = blurred_frame[plate_y1:y2, x1:x2]
                blurred_roi = cv2.GaussianBlur(roi, (21, 21), 0)
                blurred_frame[plate_y1:y2, x1:x2] = blurred_roi
            
            # Blur faces (top part of vehicle for driver visibility)
            # This is a simplified approach - in production use face detection
            if settings.BLUR_FACES:
                face_height = int((y2 - y1) * 0.3)
                face_y2 = y1 + face_height
                
                roi = blurred_frame[y1:face_y2, x1:x2]
                blurred_roi = cv2.GaussianBlur(roi, (21, 21), 0)
                blurred_frame[y1:face_y2, x1:x2] = blurred_roi
        
        return blurred_frame
    
    def count_vehicles_by_direction(
        self,
        frame: np.ndarray
    ) -> Dict[str, Dict[str, int]]:
        """
        Count vehicles by direction
        This is the main method called by the decision engine
        
        Args:
            frame: Input frame
            
        Returns:
            Dictionary with direction -> {queue_length, moving_count, average_speed}
        """
        # Detect vehicles
        detections = self.detect_vehicles(frame)
        
        # Count by direction
        direction_counts = {}
        
        for direction in self.rois.keys():
            queued, moving = self.track_vehicles(detections, direction)
            
            direction_counts[direction] = {
                'queue_length': queued,
                'moving_count': moving,
                'average_speed': 0.0  # TODO: Calculate from tracking
            }
        
        return direction_counts

