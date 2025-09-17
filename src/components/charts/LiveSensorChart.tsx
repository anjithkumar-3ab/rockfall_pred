import { useEffect, useRef, useState } from 'react';
import { Chart, registerables } from 'chart.js';
import 'chart.js/auto';

// Register all Chart.js components
Chart.register(...registerables);

interface SensorData {
  sensor_id: string;
  timestamp: string;
  rainfall_mm: number;
  vibration_acceleration: number;
  tilt_angle: number;
  displacement_mm: number;
  temperature_C: number;
  humidity_percent: number;
  wind_speed_kmh: number;
}

interface LiveSensorChartProps {
  sensorId?: string;
  height?: number;
  metrics?: Array<keyof SensorData>;
  title?: string;
  className?: string;
}

const DEFAULT_METRICS: Array<keyof SensorData> = [
  'rainfall_mm',
  'vibration_acceleration',
  'temperature_C',
  'humidity_percent',
];

const METRIC_LABELS: Record<keyof SensorData, string> = {
  sensor_id: 'Sensor ID',
  timestamp: 'Timestamp',
  rainfall_mm: 'Rainfall (mm)',
  vibration_acceleration: 'Vibration (g)',
  tilt_angle: 'Tilt (°)',
  displacement_mm: 'Displacement (mm)',
  temperature_C: 'Temperature (°C)',
  humidity_percent: 'Humidity (%)',
  wind_speed_kmh: 'Wind Speed (km/h)',
};

const METRIC_COLORS: Record<keyof SensorData, string> = {
  rainfall_mm: 'rgba(54, 162, 235, 1)', // Blue
  vibration_acceleration: 'rgba(255, 99, 132, 1)', // Red
  tilt_angle: 'rgba(255, 206, 86, 1)', // Yellow
  displacement_mm: 'rgba(75, 192, 192, 1)', // Green
  temperature_C: 'rgba(255, 159, 64, 1)', // Orange
  humidity_percent: 'rgba(153, 102, 255, 1)', // Purple
  wind_speed_kmh: 'rgba(201, 203, 207, 1)', // Grey
  sensor_id: 'rgba(0, 0, 0, 1)', // Black
  timestamp: 'rgba(0, 0, 0, 1)', // Black
};

export const LiveSensorChart = ({
  sensorId,
  height = 300,
  metrics = DEFAULT_METRICS,
  title = 'Live Sensor Data',
  className = '',
}: LiveSensorChartProps) => {
  const chartRef = useRef<HTMLCanvasElement | null>(null);
  const chartInstance = useRef<Chart | null>(null);
  const [sensorData, setSensorData] = useState<SensorData[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const maxDataPoints = 20; // Maximum number of data points to display

  useEffect(() => {
    // Initialize WebSocket connection
    const wsUrl = import.meta.env.VITE_WS_URL || 
                 'ws://localhost:8000/ws/sensor-data';
    
    wsRef.current = new WebSocket(wsUrl);
    
    wsRef.current.onopen = () => {
      console.log('WebSocket connection established');
    };
    
    wsRef.current.onmessage = (event) => {
      try {
        const newData = JSON.parse(event.data);
        
        // Filter by sensor ID if specified
        const filteredData = sensorId 
          ? newData.filter((d: SensorData) => d.sensor_id === sensorId)
          : newData;
        
        setSensorData(prevData => {
          // Combine previous and new data, keeping only the last maxDataPoints
          const combinedData = [...prevData, ...filteredData].slice(-maxDataPoints);
          return combinedData;
        });
      } catch (err) {
        console.error('Error parsing sensor data:', err);
      }
    };
    
    wsRef.current.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
    
    wsRef.current.onclose = () => {
      console.log('WebSocket connection closed');
    };
    
    // Clean up WebSocket connection on unmount
    return () => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.close();
      }
    };
  }, [sensorId]);
  
  useEffect(() => {
    // Initialize and update chart when sensorData changes
    if (!chartRef.current) return;
    
    const ctx = chartRef.current.getContext('2d');
    if (!ctx) return;
    
    // Destroy existing chart if it exists
    if (chartInstance.current) {
      chartInstance.current.destroy();
    }
    
    // Format timestamps for display
    const formatTime = (timestamp: string) => {
      const date = new Date(timestamp);
      return date.toLocaleTimeString();
    };
    
    // Extract labels for chart (formatted timestamps)
    const labels = sensorData.map(d => formatTime(d.timestamp));
    
    // Create datasets for each metric (data must be numbers)
    const datasets = metrics.map(metric => ({
      label: METRIC_LABELS[metric],
      data: sensorData.map(d => {
        const value = d[metric];
        return typeof value === 'number' ? value : null;
      }),
      borderColor: METRIC_COLORS[metric],
      backgroundColor: METRIC_COLORS[metric].replace('1)', '0.2)'),
      tension: 0.4,
      pointRadius: 3,
    }));
    
    // Create new chart
    chartInstance.current = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets,
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: {
            title: {
              display: true,
              text: 'Time',
            },
          },
          y: {
            beginAtZero: true,
          },
        },
        plugins: {
          legend: {
            position: 'top',
          },
          title: {
            display: !!title,
            text: title,
            font: {
              size: 16,
            },
          },
          tooltip: {
            mode: 'index',
            intersect: false,
          },
        },
        interaction: {
          mode: 'nearest',
          axis: 'x',
          intersect: false,
        },
      },
    });
    
    return () => {
      if (chartInstance.current) {
        chartInstance.current.destroy();
      }
    };
  }, [sensorData, metrics, title]);
  
  // Mock data for development
  useEffect(() => {
    if (import.meta.env.DEV && sensorData.length === 0) {
      // Generate mock data for development/preview
      const mockData: SensorData[] = [];
      const now = new Date();
      
      for (let i = 0; i < 10; i++) {
        const time = new Date(now.getTime() - (9 - i) * 1000);
        mockData.push({
          sensor_id: 'DEMO_SENSOR',
          timestamp: time.toISOString(),
          rainfall_mm: Math.random() * 10,
          vibration_acceleration: Math.random() * 0.5,
          tilt_angle: Math.random() * 2,
          displacement_mm: Math.random() * 5,
          temperature_C: 20 + Math.random() * 5,
          humidity_percent: 40 + Math.random() * 30,
          wind_speed_kmh: Math.random() * 20,
        });
      }
      
      setSensorData(mockData);
    }
  }, [sensorData.length]);
  
  return (
    <div className={`bg-white rounded-lg shadow-md p-4 ${className}`}>
      <div style={{ height: `${height}px` }}>
        <canvas ref={chartRef} />
      </div>
      {sensorData.length === 0 && (
        <div className="absolute inset-0 flex items-center justify-center">
          <p className="text-gray-500">Waiting for sensor data...</p>
        </div>
      )}
    </div>
  );
};

export default LiveSensorChart;