import { useRef, useEffect } from 'react';
import { Chart } from 'chart.js/auto';
import type { ChartType, ChartData, ChartOptions } from 'chart.js';
import { format, parseISO } from 'date-fns';

interface HistoricalChartProps {
  data: Array<{
    date: string;
    probability: number;
    severityLevel: 'low' | 'moderate' | 'high' | 'very high';
  }>;
  chartType?: ChartType;
  title?: string;
  className?: string;
}

export const HistoricalChart = ({
  data,
  chartType = 'line',
  title = 'Historical Risk Probability',
  className = '',
}: HistoricalChartProps) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const chartRef = useRef<Chart | null>(null);

  useEffect(() => {
    if (!canvasRef.current || !data || data.length === 0) return;

    // Destroy previous chart if it exists
    if (chartRef.current) {
      chartRef.current.destroy();
    }

    // Sort data by date
    const sortedData = [...data].sort((a, b) => 
      new Date(a.date).getTime() - new Date(b.date).getTime()
    );

    // Format dates for display
    const labels = sortedData.map(item => 
      format(parseISO(item.date), 'MMM d, yyyy')
    );
    const values = sortedData.map(item => item.probability * 100); // Convert to percentage
    
    // Generate background colors based on severity levels
    const backgroundColors = sortedData.map(item => {
      switch(item.severityLevel) {
        case 'low': return 'rgba(16, 185, 129, 0.2)'; // green
        case 'moderate': return 'rgba(251, 191, 36, 0.2)'; // yellow
        case 'high': return 'rgba(245, 158, 11, 0.2)'; // orange
        case 'very high': return 'rgba(239, 68, 68, 0.2)'; // red
        default: return 'rgba(107, 114, 128, 0.2)'; // gray
      }
    });
    
    // Generate border colors based on severity levels
    const borderColors = sortedData.map(item => {
      switch(item.severityLevel) {
        case 'low': return 'rgba(16, 185, 129, 1)'; // green
        case 'moderate': return 'rgba(251, 191, 36, 1)'; // yellow
        case 'high': return 'rgba(245, 158, 11, 1)'; // orange
        case 'very high': return 'rgba(239, 68, 68, 1)'; // red
        default: return 'rgba(107, 114, 128, 1)'; // gray
      }
    });

    // Chart data
    const chartData: ChartData = {
      labels: labels,
      datasets: [
        {
          label: 'Probability (%)',
          data: values,
          backgroundColor: chartType === 'line' ? 'rgba(59, 130, 246, 0.2)' : backgroundColors,
          borderColor: chartType === 'line' ? 'rgba(59, 130, 246, 1)' : borderColors,
          borderWidth: 2,
          pointBackgroundColor: borderColors,
          pointBorderColor: '#fff',
          pointRadius: 4,
          pointHoverRadius: 6,
          fill: chartType === 'line',
          tension: 0.3,
        },
      ],
    };

    // Chart options
    const chartOptions: ChartOptions = {
      responsive: true,
      maintainAspectRatio: false,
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
              const item = sortedData[index];
              return [
                `Probability: ${item.probability * 100}%`,
                `Severity: ${item.severityLevel}`,
              ];
            },
          },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 100,
          title: {
            display: true,
            text: 'Probability (%)',
          },
        },
        x: {
          title: {
            display: true,
            text: 'Date',
          },
          ticks: {
            maxRotation: 45,
            minRotation: 45,
          },
        },
      },
    };

    // Create chart
    const ctx = canvasRef.current.getContext('2d');
    if (!ctx) return;

    chartRef.current = new Chart(ctx, {
      type: chartType,
      data: chartData,
      options: chartOptions,
    });

    return () => {
      if (chartRef.current) {
        chartRef.current.destroy();
      }
    };
  }, [data, chartType, title]);

  return (
    <div className={`relative ${className}`}>
      <div className="w-full h-80">
        <canvas ref={canvasRef} />
      </div>
      {(!data || data.length === 0) && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-50 bg-opacity-50 text-gray-500">
          No historical data available
        </div>
      )}
    </div>
  );
};

export default HistoricalChart;