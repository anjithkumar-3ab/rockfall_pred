import { useState } from 'react';
import LiveSensorChart from '../components/charts/LiveSensorChart';

export const LiveSensorsPage = () => {
  const [selectedSensor, setSelectedSensor] = useState<string | undefined>(undefined);
  const [selectedMetrics, setSelectedMetrics] = useState<string[]>([
    'rainfall_mm',
    'vibration_acceleration',
    'temperature_C',
    'humidity_percent',
  ]);
  
  const availableMetrics = [
    { value: 'rainfall_mm', label: 'Rainfall (mm)' },
    { value: 'vibration_acceleration', label: 'Vibration (g)' },
    { value: 'tilt_angle', label: 'Tilt (°)' },
    { value: 'displacement_mm', label: 'Displacement (mm)' },
    { value: 'temperature_C', label: 'Temperature (°C)' },
    { value: 'humidity_percent', label: 'Humidity (%)' },
    { value: 'wind_speed_kmh', label: 'Wind Speed (km/h)' },
  ];
  
  const handleMetricChange = (metric: string) => {
    setSelectedMetrics(prev => 
      prev.includes(metric) 
        ? prev.filter(m => m !== metric)
        : [...prev, metric]
    );
  };
  
  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Live Sensor Monitoring</h1>
      
      <div className="mb-8 bg-white rounded-lg shadow-md p-4">
        <h2 className="text-xl font-semibold mb-4">Sensor Settings</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-gray-700 mb-2">Sensor ID (Optional)</label>
            <input
              type="text"
              value={selectedSensor || ''}
              onChange={e => setSelectedSensor(e.target.value || undefined)}
              placeholder="Enter sensor ID or leave blank for all sensors"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="mt-1 text-sm text-gray-500">
              Leave empty to view data from all sensors
            </p>
          </div>
          
          <div>
            <label className="block text-gray-700 mb-2">Metrics to Display</label>
            <div className="grid grid-cols-2 gap-2">
              {availableMetrics.map(metric => (
                <label key={metric.value} className="flex items-center">
                  <input
                    type="checkbox"
                    checked={selectedMetrics.includes(metric.value)}
                    onChange={() => handleMetricChange(metric.value)}
                    className="mr-2 h-4 w-4 text-blue-600"
                  />
                  {metric.label}
                </label>
              ))}
            </div>
          </div>
        </div>
      </div>
      
      <div className="mb-8">
        <LiveSensorChart
          sensorId={selectedSensor}
          metrics={selectedMetrics as any[]}
          height={400}
          title="Real-time Sensor Readings"
          className="relative"
        />
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <LiveSensorChart
            sensorId={selectedSensor}
            metrics={['rainfall_mm']}
            height={250}
            title="Rainfall"
          />
        </div>
        <div>
          <LiveSensorChart
            sensorId={selectedSensor}
            metrics={['vibration_acceleration', 'tilt_angle']}
            height={250}
            title="Structural Stability"
          />
        </div>
        <div>
          <LiveSensorChart
            sensorId={selectedSensor}
            metrics={['temperature_C', 'humidity_percent']}
            height={250}
            title="Environmental Conditions"
          />
        </div>
        <div>
          <LiveSensorChart
            sensorId={selectedSensor}
            metrics={['displacement_mm', 'wind_speed_kmh']}
            height={250}
            title="External Factors"
          />
        </div>
      </div>
    </div>
  );
};

export default LiveSensorsPage;