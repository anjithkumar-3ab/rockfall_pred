import { useState } from 'react';
import type { RockfallPrediction } from '../../../types/rockfall';

interface VisualDetectionPanelProps {
  visualDetection: RockfallPrediction['visualDetection'];
  className?: string;
}

export const VisualDetectionPanel = ({ 
  visualDetection, 
  className = '' 
}: VisualDetectionPanelProps) => {
  const [isImageExpanded, setIsImageExpanded] = useState(false);

  if (!visualDetection) {
    return null;
  }

  // Map risk levels to colors
  const getRiskColor = (level: string): string => {
    switch (level) {
      case 'high': return 'bg-red-100 text-red-800 border-red-300';
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'low': return 'bg-green-100 text-green-800 border-green-300';
      default: return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  const riskColorClass = getRiskColor(visualDetection.visualRiskLevel);

  return (
    <div className={`bg-white rounded-lg shadow-md overflow-hidden ${className}`}>
      <div className="p-6">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">
          Visual Detection Analysis
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Left Column - Detection Image */}
          <div className="flex flex-col items-center justify-center">
            {visualDetection.imageUrl ? (
              <div className="relative">
                <img 
                  src={visualDetection.imageUrl} 
                  alt="Rockfall Detection" 
                  className={`rounded-lg border-2 border-gray-200 object-cover ${isImageExpanded ? 'fixed inset-0 z-50 m-auto max-w-full max-h-full p-4 bg-black bg-opacity-75' : 'w-full h-auto cursor-pointer'}`}
                  onClick={() => setIsImageExpanded(!isImageExpanded)}
                />
                {isImageExpanded && (
                  <button 
                    className="absolute top-4 right-4 bg-white rounded-full p-2 shadow-lg"
                    onClick={() => setIsImageExpanded(false)}
                  >
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                )}
              </div>
            ) : (
              <div className="flex items-center justify-center w-full h-48 bg-gray-100 rounded-lg border-2 border-gray-200">
                <p className="text-gray-500">No image available</p>
              </div>
            )}
          </div>

          {/* Right Column - Detection Stats */}
          <div className="space-y-4">
            <div className={`p-3 rounded-lg border ${riskColorClass}`}>
              <div className="flex justify-between items-center">
                <span className="font-medium">Visual Risk Level:</span>
                <span className="font-bold uppercase">{visualDetection.visualRiskLevel}</span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
                <div className="text-sm text-gray-500">Detected Rockfalls</div>
                <div className="text-lg font-semibold">{visualDetection.detectionCount}</div>
              </div>
              
              <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
                <div className="text-sm text-gray-500">Significant Detections</div>
                <div className="text-lg font-semibold">{visualDetection.significantDetections}</div>
              </div>
            </div>
            
            <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
              <div className="text-sm text-gray-500">Max Rockfall Area</div>
              <div className="text-lg font-semibold">{visualDetection.maxRockfallArea.toFixed(2)} px²</div>
            </div>
            
            <div>
              <div className="text-sm font-medium text-gray-500 mb-1">
                Detection Confidence
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full" 
                  style={{width: `${visualDetection.avgConfidence * 100}%`}}
                ></div>
              </div>
              <div className="text-right mt-1 text-sm font-medium text-gray-700">
                {(visualDetection.avgConfidence * 100).toFixed(0)}%
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default VisualDetectionPanel;