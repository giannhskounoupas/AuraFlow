"""
InfluxDB Client for time-series traffic data
"""
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from utils.logging import setup_logging
from utils.config import get_settings

logger = setup_logging()
settings = get_settings()


class TrafficDataClient:
    """
    Client for writing and reading traffic data to/from InfluxDB
    """
    
    def __init__(self):
        """Initialize InfluxDB client"""
        self.client = InfluxDBClient(
            url=settings.INFLUXDB_URL,
            token=settings.INFLUXDB_TOKEN,
            org=settings.INFLUXDB_ORG
        )
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
        self.query_api = self.client.query_api()
        self.bucket = settings.INFLUXDB_BUCKET
        logger.info(f"InfluxDB client initialized for bucket: {self.bucket}")
    
    def write_vehicle_counts(
        self,
        intersection_id: str,
        direction: str,
        queue_length: int,
        moving_count: int,
        timestamp: Optional[datetime] = None
    ):
        """
        Write vehicle count data to InfluxDB
        
        Args:
            intersection_id: ID of the intersection
            direction: Direction (north, south, east, west)
            queue_length: Number of queued vehicles
            moving_count: Number of moving vehicles
            timestamp: Optional timestamp (defaults to now)
        """
        try:
            if timestamp is None:
                timestamp = datetime.utcnow()
            
            point = Point("vehicle_counts") \
                .tag("intersection_id", intersection_id) \
                .tag("direction", direction) \
                .field("queue_length", queue_length) \
                .field("moving_count", moving_count) \
                .time(timestamp)
            
            self.write_api.write(bucket=self.bucket, record=point)
            
        except Exception as e:
            logger.error(f"Error writing to InfluxDB: {e}", exc_info=True)
    
    def write_light_state_change(
        self,
        intersection_id: str,
        direction: str,
        state: str,
        duration: float,
        timestamp: Optional[datetime] = None
    ):
        """
        Write traffic light state change to InfluxDB
        """
        try:
            if timestamp is None:
                timestamp = datetime.utcnow()
            
            point = Point("light_state_changes") \
                .tag("intersection_id", intersection_id) \
                .tag("direction", direction) \
                .tag("state", state) \
                .field("duration", duration) \
                .time(timestamp)
            
            self.write_api.write(bucket=self.bucket, record=point)
            
        except Exception as e:
            logger.error(f"Error writing light state change to InfluxDB: {e}", exc_info=True)
    
    def query_traffic_stats(
        self,
        intersection_id: str,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        direction: Optional[str] = None
    ) -> List[Dict]:
        """
        Query traffic statistics from InfluxDB
        
        Returns list of data points
        """
        try:
            if end_time is None:
                end_time = datetime.utcnow()
            
            # Build Flux query
            query = f'''
            from(bucket: "{self.bucket}")
              |> range(start: {start_time.isoformat()}, stop: {end_time.isoformat()})
              |> filter(fn: (r) => r["_measurement"] == "vehicle_counts")
              |> filter(fn: (r) => r["intersection_id"] == "{intersection_id}")
            '''
            
            if direction:
                query += f'|> filter(fn: (r) => r["direction"] == "{direction}")'
            
            query += '|> aggregateWindow(every: 1m, fn: mean, createEmpty: false)'
            
            result = self.query_api.query(query=query, org=settings.INFLUXDB_ORG)
            
            # Convert to list of dicts
            data_points = []
            for table in result:
                for record in table.records:
                    data_points.append({
                        'time': record.get_time(),
                        'field': record.get_field(),
                        'value': record.get_value(),
                        'direction': record.values.get('direction'),
                    })
            
            return data_points
            
        except Exception as e:
            logger.error(f"Error querying InfluxDB: {e}", exc_info=True)
            return []
    
    def close(self):
        """Close InfluxDB client connections"""
        self.client.close()
        logger.info("InfluxDB client closed")

