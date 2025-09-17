import { useRef, useEffect } from 'react';
import type { RockfallPrediction } from '../../../types/rockfall';

interface ModelInsightsProps {
  prediction: RockfallPrediction;
  className?: string;
}

export const ModelInsights = ({ 
  prediction, 
  className = '' 
}: ModelInsightsProps) => {
  const featureChartRef = useRef<HTMLCanvasElement>(null);

  // Get model type display name
  const getModelDisplayName = (modelType?: string): string => {
    switch (modelType) {
      case 'xgboost': return 'XGBoost';
      case 'random_forest': return 'Random Forest';
      case 'svm': return 'Support Vector Machine';
      case 'ensemble': return 'Ensemble (Multiple Models)';
      default: return 'Machine Learning Model';
    }
  };

  useEffect(() => {
    if (!prediction.featureImportance || !featureChartRef.current) return;
    
    const ctx = featureChartRef.current.getContext('2d');
    if (!ctx) return;
    
    // Clear canvas
    ctx.clearRect(0, 0, featureChartRef.current.width, featureChartRef.current.height);
    
    // Draw feature importance chart
    const width = featureChartRef.current.width;
    const height = featureChartRef.current.height;
    const padding = { top: 20, right: 20, bottom: 60, left: 140 };
    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;
    
    // Get sorted feature importance
    const features = Object.entries(prediction.featureImportance)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10); // Show top 10 features
    
    const maxImportance = Math.max(...features.map(f => f[1]));
    const barHeight = chartHeight / features.length;
    
    // Draw bars
    features.forEach((feature, index) => {
      const [name, importance] = feature;
      const displayName = name.replace(/([A-Z])/g, ' $1')
        .replace(/^./, str => str.toUpperCase())
        .trim();
      
      const barWidth = (importance / maxImportance) * chartWidth;
      const y = padding.top + index * barHeight;
      
      // Draw bar
      ctx.fillStyle = `hsl(210, 100%, ${50 - index * 2}%)`;
      ctx.fillRect(padding.left, y, barWidth, barHeight * 0.7);
      
      // Draw feature name
      ctx.fillStyle = '#1f2937';
      ctx.font = '10px sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(
        displayName.length > 18 ? displayName.substring(0, 18) + '...' : displayName, 
        padding.left - 5, 
        y + barHeight * 0.35 + 5
      );
      
      // Draw importance value
      ctx.fillStyle = '#4b5563';
      ctx.textAlign = 'left';
      ctx.fillText(
        importance.toFixed(3), 
        padding.left + barWidth + 5, 
        y + barHeight * 0.35 + 5
      );
    });
    
    // Draw title
    ctx.fillStyle = '#1f2937';
    ctx.font = '12px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Feature Importance', width / 2, height - 10);
    
  }, [prediction.featureImportance]);

  return (
    <div className={`bg-white rounded-lg shadow-md overflow-hidden ${className}`}>
      <div className="p-6">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">
          Model Insights
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Left Column - Model Information */}
          <div className="space-y-4">
            <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
              <div className="text-sm text-blue-700 font-medium">Model Used</div>
              <div className="text-lg font-bold text-blue-900">
                {getModelDisplayName(prediction.modelType)}
              </div>
            </div>
            
            <div className="bg-gray-50 p-4 rounded-lg border border-gray-200">
              <div className="text-sm text-gray-500">Confidence Level</div>
              <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full" 
                  style={{width: `${prediction.confidenceLevel * 100}%`}}
                ></div>
              </div>
              <div className="text-right mt-1 text-sm font-medium text-gray-700">
                {(prediction.confidenceLevel * 100).toFixed(0)}%
              </div>
            </div>
            
            <div className="bg-gray-50 p-4 rounded-lg border border-gray-200">
              <div className="text-sm text-gray-500 mb-2">Key Risk Factors</div>
              <ul className="list-disc pl-5 text-sm text-gray-700 space-y-1">
                {prediction.featureImportance && 
                  Object.entries(prediction.featureImportance)
                    .sort((a, b) => b[1] - a[1])
                    .slice(0, 5)
                    .map(([name, _]) => (
                      <li key={name}>
                        {name.replace(/([A-Z])/g, ' $1')
                          .replace(/^./, str => str.toUpperCase())
                          .trim()}
                      </li>
                    ))
                }
                {(!prediction.featureImportance || Object.keys(prediction.featureImportance).length === 0) && (
                  <li>Feature importance data not available</li>
                )}
              </ul>
            </div>
          </div>

          {/* Right Column - Feature Importance Visualization */}
          <div>
            {prediction.featureImportance && Object.keys(prediction.featureImportance).length > 0 ? (
              <div className="flex flex-col items-center">
                <canvas 
                  ref={featureChartRef} 
                  width="400" 
                  height="300"
                  className="w-full h-auto"
                ></canvas>
              </div>
            ) : (
              <div className="flex items-center justify-center h-full bg-gray-50 rounded-lg border border-gray-200 p-6">
                <p className="text-gray-500">Feature importance data not available</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelInsights;