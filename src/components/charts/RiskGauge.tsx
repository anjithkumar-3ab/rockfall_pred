import { useRef, useEffect } from 'react';
import { Chart } from 'chart.js/auto';

interface RiskGaugeProps {
  probability: number; // 0-1
  size?: number;
  thickness?: number;
  className?: string;
}

export const RiskGauge = ({
  probability,
  size = 200,
  thickness = 20,
  className = '',
}: RiskGaugeProps) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const chartRef = useRef<Chart | null>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    // Destroy previous chart if it exists
    if (chartRef.current) {
      chartRef.current.destroy();
    }

    // Calculate colors for different risk levels
    const getRiskColor = (value: number): string => {
      if (value < 0.25) return '#10B981'; // green
      if (value < 0.5) return '#FBBF24'; // yellow
      if (value < 0.75) return '#F59E0B'; // orange
      return '#EF4444'; // red
    };

    // Create new chart
    const ctx = canvasRef.current.getContext('2d');
    if (!ctx) return;

    chartRef.current = new Chart(ctx, {
      type: 'doughnut',
      data: {
        datasets: [
          {
            data: [probability, 1 - probability],
            backgroundColor: [
              getRiskColor(probability),
              '#E5E7EB', // gray background
            ],
            borderWidth: 0,
            circumference: 180,
            rotation: 270,
          },
        ],
      },
      options: {
        cutout: `${100 - (thickness / size) * 100}%`,
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            enabled: false,
          },
          legend: {
            display: false,
          },
        },
      },
    });

    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
      }
    };
  }, [probability, size, thickness]);

  // Calculate label color based on risk level
  const getLabelColor = (value: number): string => {
    if (value < 0.25) return 'text-green-600';
    if (value < 0.5) return 'text-yellow-600';
    if (value < 0.75) return 'text-orange-600';
    return 'text-red-600';
  };

  return (
    <div 
      className={`relative ${className}`}
      style={{ width: size, height: size / 2 }}
    >
      <canvas ref={canvasRef} width={size} height={size / 2} />
      <div 
        className="absolute top-0 left-0 flex flex-col items-center justify-center w-full h-full"
        style={{ marginTop: thickness / 2 }}
      >
        <div className={`text-3xl font-bold ${getLabelColor(probability)}`}>
          {(probability * 100).toFixed(0)}%
        </div>
        <div className="text-gray-500 text-sm">Probability</div>
      </div>
    </div>
  );
};

export default RiskGauge;