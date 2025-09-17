import { useEffect, useState } from 'react';
import { DEMVisualization } from './DEMVisualization';
import type { RockfallPrediction } from '../../../types/rockfall';
import type { PredictionResponse } from '../../../types/api';
import { RockfallAPI } from '../../../services/api';

interface TerrainAnalysisCardProps {
  predictionId?: string;
  prediction?: RockfallPrediction;
  className?: string;
  siteName?: string;
}

export const TerrainAnalysisCard = ({
  predictionId,
  prediction,
  className = '',
  siteName = 'Rockfall Site',
}: TerrainAnalysisCardProps) => {
  const [predictionData, setPredictionData] = useState<RockfallPrediction | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // If prediction is directly provided, use it
    if (prediction) {
      setPredictionData(prediction);
      return;
    }

    // If predictionId is provided, fetch the prediction
    if (predictionId) {
      setLoading(true);
      setError(null);

      RockfallAPI.getPredictionById(predictionId)
        .then((response) => {
          if (response.success && response.data) {
            // Check if the data has the expected structure
            const predictionData = response.data as any;
            
            // API might return the prediction in different formats:
            // 1. Directly as a RockfallPrediction object
            // 2. As an object containing 'prediction' field
            // 3. As a historical entry with 'id', 'date', 'inputParams' and 'prediction'
            
            if (predictionData.probabilityOfFailure !== undefined) {
              // Case 1: Direct RockfallPrediction object
              setPredictionData(predictionData);
            } else if (predictionData.prediction && typeof predictionData.prediction === 'object') {
              // Case 3: Historical entry or structured response
              setPredictionData(predictionData.prediction);
            } else {
              setError('Unexpected prediction data format');
            }
          } else {
            setError('Failed to load prediction data');
          }
        })
        .catch((err) => {
          setError(`Error loading terrain data: ${err.message}`);
        })
        .finally(() => {
          setLoading(false);
        });
    }
  }, [prediction, predictionId]);

  // If we have a prediction but no demAnalysis, show a message
  if (predictionData && !predictionData.demAnalysis) {
    return (
      <div className={`bg-white rounded-lg shadow-md p-6 ${className}`}>
        <h3 className="text-xl font-semibold text-gray-800 mb-4">3D Terrain Analysis</h3>
        <div className="p-8 text-center">
          <svg
            className="w-12 h-12 text-gray-400 mx-auto"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"
            />
          </svg>
          <h4 className="mt-3 text-lg font-medium text-gray-900">No Terrain Data Available</h4>
          <p className="mt-2 text-sm text-gray-500">
            3D terrain analysis is not available for this prediction.
          </p>
        </div>
      </div>
    );
  }

  // Show loading state
  if (loading) {
    return (
      <div className={`bg-white rounded-lg shadow-md p-6 ${className}`}>
        <h3 className="text-xl font-semibold text-gray-800 mb-4">3D Terrain Analysis</h3>
        <div className="p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-sm text-gray-500">Loading terrain data...</p>
        </div>
      </div>
    );
  }

  // Show error state
  if (error) {
    return (
      <div className={`bg-white rounded-lg shadow-md p-6 ${className}`}>
        <h3 className="text-xl font-semibold text-gray-800 mb-4">3D Terrain Analysis</h3>
        <div className="p-8 text-center">
          <svg
            className="w-12 h-12 text-red-400 mx-auto"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <h4 className="mt-3 text-lg font-medium text-gray-900">Error Loading Terrain Data</h4>
          <p className="mt-2 text-sm text-gray-500">{error}</p>
        </div>
      </div>
    );
  }

  // Render the visualization if we have data
  if (predictionData?.demAnalysis) {
    return (
      <DEMVisualization
        demAnalysis={predictionData.demAnalysis}
        className={className}
        siteInfo={{
          name: siteName,
          date: new Date().toLocaleDateString(),
        }}
        allowFullScreen={true}
      />
    );
  }

  // Default empty state
  return (
    <div className={`bg-white rounded-lg shadow-md p-6 ${className}`}>
      <h3 className="text-xl font-semibold text-gray-800 mb-4">3D Terrain Analysis</h3>
      <div className="p-8 text-center">
        <p className="text-sm text-gray-500">No prediction data available.</p>
      </div>
    </div>
  );
};

export default TerrainAnalysisCard;