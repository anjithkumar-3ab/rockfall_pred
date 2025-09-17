"""
InfluxDB service for storing and retrieving time-series sensor data
"""

from datetime import datetime
import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class InfluxDBService:
    """Service for interacting with InfluxDB"""
    
    def __init__(self):
        """Initialize the InfluxDB client"""
        try:
            self.client = influxdb_client.InfluxDBClient(
                url=settings.INFLUXDB_URL,
                token=settings.INFLUXDB_TOKEN,
                org=settings.INFLUXDB_ORG
            )
            self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
            self.query_api = self.client.query_api()
            self.bucket = settings.INFLUXDB_BUCKET
            logger.info(f"InfluxDB client initialized: {settings.INFLUXDB_URL}")
        except Exception as e:
            logger.error(f"Failed to initialize InfluxDB client: {str(e)}")
            # Still create the client to avoid NoneType errors, but operations will fail
            self.client = None
            self.write_api = None
            self.query_api = None
            
    def write_sensor_data(self, sensor_data):
        """
        Write sensor data to InfluxDB
        
        Args:
            sensor_data (dict): Dictionary with sensor data
        """
        try:
            if not self.write_api:
                logger.error("InfluxDB client not initialized")
                return False
                
            # Create data point
            point = influxdb_client.Point("sensor_measurement") \
                .tag("sensor_id", sensor_data.sensor_id) \
                .field("rainfall_mm", float(sensor_data.rainfall_mm)) \
                .field("vibration_acceleration", float(sensor_data.vibration_acceleration)) \
                .field("tilt_angle", float(sensor_data.tilt_angle)) \
                .field("displacement_mm", float(sensor_data.displacement_mm)) \
                .field("temperature_C", float(sensor_data.temperature_C)) \
                .field("humidity_percent", float(sensor_data.humidity_percent)) \
                .field("wind_speed_kmh", float(sensor_data.wind_speed_kmh)) \
                .time(datetime.fromisoformat(sensor_data.timestamp))
                
            # Write data
            self.write_api.write(bucket=self.bucket, org=settings.INFLUXDB_ORG, record=point)
            return True
        except Exception as e:
            logger.error(f"Error writing sensor data to InfluxDB: {str(e)}")
            return False
            
    def get_latest_sensor_data(self, sensor_id=None, limit=1):
        """
        Get the latest sensor data from InfluxDB
        
        Args:
            sensor_id (str, optional): Filter by sensor ID. If None, get data from all sensors.
            limit (int, optional): Number of data points to return per sensor.
        
        Returns:
            list: List of sensor data points
        """
        try:
            if not self.query_api:
                logger.error("InfluxDB client not initialized")
                return []
                
            # Build the query
            query = f'''
                from(bucket: "{self.bucket}")
                |> range(start: -24h)
                |> filter(fn: (r) => r._measurement == "sensor_measurement")
            '''
            
            if sensor_id:
                query += f'|> filter(fn: (r) => r.sensor_id == "{sensor_id}")\n'
                
            query += '''
                |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
                |> sort(columns: ["_time"], desc: true)
                |> limit(n: {limit})
            '''.format(limit=limit)
            
            # Execute the query
            tables = self.query_api.query(query, org=settings.INFLUXDB_ORG)
            
            # Process the results
            results = []
            for table in tables:
                for record in table.records:
                    # Extract sensor data from the record
                    data = {
                        "sensor_id": record.values.get("sensor_id"),
                        "timestamp": record.values.get("_time").isoformat(),
                        "rainfall_mm": record.values.get("rainfall_mm", 0),
                        "vibration_acceleration": record.values.get("vibration_acceleration", 0),
                        "tilt_angle": record.values.get("tilt_angle", 0),
                        "displacement_mm": record.values.get("displacement_mm", 0),
                        "temperature_C": record.values.get("temperature_C", 0),
                        "humidity_percent": record.values.get("humidity_percent", 0),
                        "wind_speed_kmh": record.values.get("wind_speed_kmh", 0)
                    }
                    results.append(data)
                    
            return results
        except Exception as e:
            logger.error(f"Error getting latest sensor data from InfluxDB: {str(e)}")
            return []

# Initialize the InfluxDB service
influxdb_service = InfluxDBService()