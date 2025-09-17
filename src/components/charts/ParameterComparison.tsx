import { useRef, useEffect } from 'react';
import { Chart } from 'chart.js/auto';
import type { ChartData, ChartOptions } from 'chart.js';

interface ParameterComparisonProps {
  parameters: Array<{
    name: string;
    value: number;
    maxValue: number;
    color?: string;
  }>;
  title?: string;
  className?: string;
}

export const ParameterComparison = ({
  parameters,
  title = 'Parameter Comparison',
  className = '',
}: ParameterComparisonProps) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const chartRef = useRef<Chart | null>(null);

  useEffect(() => {
    if (!canvasRef.current || !parameters || parameters.length === 0) return;

    // Destroy previous chart if it exists
    if (chartRef.current) {
      chartRef.current.destroy();
    }

    // Default colors if not provided
    const defaultColors = [
      'rgba(59, 130, 246, 0.6)', // blue
      'rgba(16, 185, 129, 0.6)', // green
      'rgba(245, 158, 11, 0.6)', // orange
      'rgba(239, 68, 68, 0.6)',  // red
      'rgba(139, 92, 246, 0.6)', // purple
      'rgba(14, 165, 233, 0.6)', // sky
      'rgba(236, 72, 153, 0.6)', // pink
    ];

    // Prepare chart data
    const labels = parameters.map(param => param.name);
    const values = parameters.map(param => (param.value / param.maxValue) * 100); // Normalize to percentage
    const colors = parameters.map((param, index) => param.color || defaultColors[index % defaultColors.length]);

    // Chart data
    const chartData: ChartData = {
      labels: labels,
      datasets: [
        {
          label: 'Value (%)',
          data: values,
          backgroundColor: colors,
          borderColor: colors.map(color => color.replace('0.6', '1')),
          borderWidth: 1,
        },
      ],
    };

    // Chart options
    const chartOptions: ChartOptions = {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: 'y', // Horizontal bar chart
      plugins: {
        legend: {
          display: false,
        },
        title: {
          display: !!title,
          text: title,
          font: {
            size: 16,
            weight: 'bold',
          },
          padding: {
            bottom: 10,
          },
        },
        tooltip: {
          callbacks: {
            label: (context) => {
              const index = context.dataIndex;
              const param = parameters[index];
              return [
                `Value: ${param.value} / ${param.maxValue}`,
                `Percentage: ${values[index].toFixed(1)}%`,
              ];
            },
          },
        },
      },
      scales: {
        x: {
          beginAtZero: true,
          max: 100,
          title: {
            display: true,
            text: 'Percentage (%)',
          },
        },
        y: {
          title: {
            display: false,
          },
        },
      },
    };

    // Create chart
    const ctx = canvasRef.current.getContext('2d');
    if (!ctx) return;

    chartRef.current = new Chart(ctx, {
      type: 'bar',
      data: chartData,
      options: chartOptions,
    });

    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
      }
    };
  }, [parameters, title]);

  return (
    <div className={`relative ${className}`}>
      <div className="w-full h-80">
        <canvas ref={canvasRef} />
      </div>
      {(!parameters || parameters.length === 0) && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-50 bg-opacity-50 text-gray-500">
          No parameters to compare
        </div>
      )}
    </div>
  );
};

export default ParameterComparison;