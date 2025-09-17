import { useEffect, useState } from 'react';
import { MainLayout } from '../components/layout';
import { 
  PageHeader, 
  DashboardGrid, 
  DashboardCard 
} from '../components/layout/DashboardLayout';
import { 
  PredictionResultCard,
  VisualDetectionPanel,
  DEMVisualization,
  ModelInsights
} from '../components/ui/cards';
import { 
  ParameterComparison, 
  RecommendationList 
} from '../components/charts';
import { Button } from '../components/ui/Button';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { RockfallAPI } from '../services/api';
import type { RockfallInputParams, RockfallPrediction } from '../types/rockfall';

interface PredictionWithInput {
  id?: string;
  date: string;
  inputParams: RockfallInputParams;
  prediction: RockfallPrediction;
}

export const ResultsPage = () => {
  const { predictionId } = useParams<{ predictionId: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PredictionWithInput | null>(null);

  // Fetch data on component mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        if (predictionId === 'latest') {
          // Get historical data to find the latest prediction
          const historyResponse = await RockfallAPI.getHistoricalData(1, 0);
          
          if (historyResponse.success && historyResponse.data?.predictions && historyResponse.data.predictions.length > 0) {
            // Get the latest prediction
            const sortedPredictions = [...historyResponse.data.predictions]
              .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
            
            if (sortedPredictions.length > 0) {
              setResult(sortedPredictions[0] as PredictionWithInput);
            } else {
              setError('No prediction results available');
            }
          } else {
            setError(historyResponse.error || 'No prediction results available');
          }
        } else {
          // Get a specific prediction by ID
          const predictionResponse = await RockfallAPI.getPredictionById(predictionId || '');
          
          if (predictionResponse.success && predictionResponse.data) {
            setResult(predictionResponse.data as PredictionWithInput);
          } else {
            setError(predictionResponse.error || 'Prediction not found');
            // Navigate to 404 after a delay if the prediction wasn't found
            setTimeout(() => navigate('/404'), 3000);
          }
        }
      } catch (err: any) {
        setError(err.message || 'An error occurred');
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, [predictionId, navigate]);

  // Prepare parameter comparison data
  const getParameterComparisonData = () => {
    if (!result) return [];
    
    const params = result.inputParams;
    return [
      {
        name: 'Slope Angle',
        value: params.slopeAngle,
        maxValue: 90,
        color: 'rgba(59, 130, 246, 0.6)', // blue
      },
      {
        name: 'Rock Mass Rating',
        value: params.rockMassRating,
        maxValue: 100,
        color: 'rgba(16, 185, 129, 0.6)', // green
      },
      {
        name: 'Rainfall Intensity',
        value: params.rainfallIntensity,
        maxValue: 200,
        color: 'rgba(245, 158, 11, 0.6)', // orange
      },
      {
        name: 'Seismic Activity',
        value: params.seismicActivity * 100, // Scale up for visibility
        maxValue: 100,
        color: 'rgba(239, 68, 68, 0.6)', // red
      },
      {
        name: 'Weathering Degree',
        value: params.weatheringDegree * 20, // Scale to percentage
        maxValue: 100,
        color: 'rgba(139, 92, 246, 0.6)', // purple
      },
    ];
  };

  return (
    <MainLayout>
      <PageHeader 
        title="Prediction Results" 
        subtitle="Detailed rockfall risk assessment results"
        actions={
          <Link to="/input">
            <Button variant="primary">
              New Prediction
            </Button>
          </Link>
        }
      />

      {/* Loading state */}
      {loading && (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
        </div>
      )}

      {/* Error state */}
      {error && !loading && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6">
          <p>{error}</p>
          <div className="mt-3">
            <Link to="/input">
              <Button variant="primary">
                Create Prediction
              </Button>
            </Link>
          </div>
        </div>
      )}

      {/* Results content */}
      {!loading && !error && result && (
        <div className="space-y-8">
          {/* Main Prediction Results */}
          <PredictionResultCard prediction={result.prediction} />
          
          {/* YOLO Detection Results (if available) */}
          {result.prediction.visualDetection && (
            <VisualDetectionPanel visualDetection={result.prediction.visualDetection} />
          )}
          
          {/* DEM 3D Analysis (if available) */}
          {result.prediction.demAnalysis && (
            <div className="relative">
              <DEMVisualization demAnalysis={result.prediction.demAnalysis} />
              <div className="absolute top-8 right-8">
                <Link to={`/terrain/${predictionId}`}>
                  <Button variant="secondary" className="flex items-center space-x-1">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                    <span>View Full Terrain Analysis</span>
                  </Button>
                </Link>
              </div>
            </div>
          )}
          
          {/* Model Insights (if available) */}
          {(result.prediction.featureImportance || result.prediction.modelType) && (
            <ModelInsights prediction={result.prediction} />
          )}
          
          {/* Parameter Comparison */}
          <DashboardCard title="Key Parameter Analysis">
            <ParameterComparison 
              parameters={getParameterComparisonData()} 
              title="Parameter Values (% of Maximum)"
            />
          </DashboardCard>
          
          {/* Input Parameters Summary */}
          <DashboardGrid columns={2}>
            {/* Geological Parameters */}
            <DashboardCard title="Geological Parameters">
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-600">Slope Angle:</span>
                  <span className="font-medium">{result.inputParams.slopeAngle}°</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Slope Height:</span>
                  <span className="font-medium">{result.inputParams.slopeHeight} m</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Rock Mass Rating:</span>
                  <span className="font-medium">{result.inputParams.rockMassRating}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Discontinuity Spacing:</span>
                  <span className="font-medium">{result.inputParams.discontinuitySpacing} m</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Discontinuity Orientation:</span>
                  <span className="font-medium">{result.inputParams.discontinuityOrientation}°</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Rock Density:</span>
                  <span className="font-medium">{result.inputParams.rockDensity} kg/m³</span>
                </div>
              </div>
            </DashboardCard>
            
            {/* Environmental & Other Parameters */}
            <DashboardCard title="Environmental & Other Parameters">
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-600">Rainfall Intensity:</span>
                  <span className="font-medium">{result.inputParams.rainfallIntensity} mm/day</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Seismic Activity:</span>
                  <span className="font-medium">{result.inputParams.seismicActivity} g</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Temperature Variation:</span>
                  <span className="font-medium">{result.inputParams.temperatureVariation}°C</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Weathering Degree:</span>
                  <span className="font-medium">{result.inputParams.weatheringDegree}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Previous Rockfalls:</span>
                  <span className="font-medium">{result.inputParams.previousRockfalls}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Time Since Last Event:</span>
                  <span className="font-medium">{result.inputParams.timeSinceLastEvent} days</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Blasting Activity:</span>
                  <span className="font-medium">{result.inputParams.blastingActivity ? 'Yes' : 'No'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Excavation Nearby:</span>
                  <span className="font-medium">{result.inputParams.excavationNearby ? 'Yes' : 'No'}</span>
                </div>
              </div>
            </DashboardCard>
          </DashboardGrid>
          
          {/* Recommendations */}
          <DashboardCard title="Detailed Recommendations">
            <RecommendationList 
              recommendations={result.prediction.recommendedActions}
              className="bg-white"
            />
          </DashboardCard>
        </div>
      )}
    </MainLayout>
  );
};

export default ResultsPage;