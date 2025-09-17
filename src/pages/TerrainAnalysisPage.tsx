import { useState, useEffect } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { MainLayout } from '../components/layout';
import { PageHeader, DashboardGrid, DashboardCard } from '../components/layout/DashboardLayout';
import { DEMVisualization } from '../components/ui/cards';
import { Button } from '../components/ui/Button';
import { RockfallAPI } from '../services/api';
import { exportAsJSON, exportAsCSV } from '../utils/exportUtils';
import type { RockfallPrediction } from '../types/rockfall';

interface TerrainData {
  id?: string;
  date: string;
  demAnalysis: NonNullable<RockfallPrediction['demAnalysis']>;
  siteInfo?: {
    name: string;
    location: string;
    altitude: number;
    coordinates: [number, number]; // [latitude, longitude]
  };
}

export const TerrainAnalysisPage = () => {
  const { predictionId } = useParams<{ predictionId: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [terrainData, setTerrainData] = useState<TerrainData | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // If predictionId is 'latest', get the latest prediction from historical data
        if (predictionId === 'latest' || !predictionId) {
          const historyResponse = await RockfallAPI.getHistoricalData(1, 0);
          
          if (historyResponse.success && 
              historyResponse.data?.predictions && 
              historyResponse.data.predictions.length > 0) {
            
            const latestPrediction = historyResponse.data.predictions[0];
            
            if (latestPrediction.prediction.demAnalysis) {
              setTerrainData({
                id: latestPrediction.id,
                date: latestPrediction.date,
                demAnalysis: latestPrediction.prediction.demAnalysis,
                siteInfo: {
                  name: 'Mountain Ridge Site',
                  location: 'North Face, Sector 3',
                  altitude: 1250,
                  coordinates: [35.6895, 139.6917]
                }
              });
            } else {
              setError('Terrain analysis data not available for the latest prediction');
            }
          } else {
            setError('No prediction data available');
          }
        } else {
          // Get prediction by specific ID
          const predictionResponse = await RockfallAPI.getPredictionById(predictionId);
          
          if (predictionResponse.success) {
            // Based on the API response structure (HistoricalDataResponse),
            // we need to extract from predictionResponse.data.predictions[0]
            const predictionData = await RockfallAPI.getHistoricalData(1, 0);
            const prediction = predictionData.data?.predictions.find(p => p.id === predictionId);
            
            if (prediction && prediction.prediction.demAnalysis) {
              setTerrainData({
                id: prediction.id,
                date: prediction.date,
                demAnalysis: prediction.prediction.demAnalysis,
                siteInfo: {
                  name: 'Mountain Ridge Site',
                  location: 'North Face, Sector 3',
                  altitude: 1250,
                  coordinates: [35.6895, 139.6917]
                }
              });
            } else {
              setError('Terrain analysis data not available for this prediction');
            }
          } else {
            setError(predictionResponse.error || 'Prediction not found');
            // Navigate to 404 after a delay if the prediction wasn't found
            setTimeout(() => navigate('/404'), 3000);
          }
        }
      } catch (err: any) {
        setError(err.message || 'Failed to load terrain data');
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, [predictionId, navigate]);

  return (
    <MainLayout>
      <PageHeader 
        title="3D Terrain Analysis" 
        subtitle="Interactive 3D visualization and analysis of terrain data"
        actions={
          <div className="flex space-x-2">
            <Link to={`/results/${predictionId || 'latest'}`}>
              <Button variant="outline">
                Back to Results
              </Button>
            </Link>
            <Link to="/input">
              <Button variant="primary">
                New Analysis
              </Button>
            </Link>
          </div>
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
          <div className="mt-3 flex space-x-3">
            <Link to="/results/latest">
              <Button variant="outline">
                View Latest Results
              </Button>
            </Link>
            <Link to="/input">
              <Button variant="primary">
                Create New Analysis
              </Button>
            </Link>
          </div>
        </div>
      )}

      {/* Terrain Analysis Content */}
      {!loading && !error && terrainData && (
        <div className="space-y-6">
          {/* Main 3D Visualization (Enhanced Full-Width) */}
          {terrainData && terrainData.demAnalysis && (
            <div className="mb-6">
              <div className="bg-gray-100 rounded-lg p-4 mb-4">
                <h3 className="text-lg font-medium text-gray-900">3D Terrain Visualization</h3>
                <p className="text-sm text-gray-600 mb-2">
                  Interactive 3D visualization of terrain data. Use controls to rotate, zoom and change view modes.
                </p>
              </div>
              <DEMVisualization 
                demAnalysis={terrainData.demAnalysis}
                className="mb-6"
                siteInfo={{
                  name: terrainData.siteInfo?.name || 'Terrain Analysis',
                  date: terrainData.date
                }}
                allowFullScreen={true}
              />
            </div>
          )}

          {/* Additional Info Cards */}
          <DashboardGrid columns={2}>
            {/* Site Information */}
            <DashboardCard title="Site Information">
              <div className="space-y-3">
                {terrainData.siteInfo && (
                  <>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Site Name:</span>
                      <span className="font-medium">{terrainData.siteInfo.name}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Location:</span>
                      <span className="font-medium">{terrainData.siteInfo.location}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Altitude:</span>
                      <span className="font-medium">{terrainData.siteInfo.altitude} m</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Coordinates:</span>
                      <span className="font-medium">
                        {terrainData.siteInfo.coordinates[0].toFixed(4)}, {terrainData.siteInfo.coordinates[1].toFixed(4)}
                      </span>
                    </div>
                  </>
                )}
                <div className="flex justify-between">
                  <span className="text-gray-600">Analysis Date:</span>
                  <span className="font-medium">
                    {new Date(terrainData.date).toLocaleDateString()}
                  </span>
                </div>
              </div>
            </DashboardCard>

            {/* Terrain Risk Assessment */}
            <DashboardCard title="Terrain Risk Assessment">
              <div className="space-y-4">
                <div>
                  <h4 className="text-sm font-medium text-gray-500">Stability Score</h4>
                  <div className="mt-2">
                    <div className="w-full bg-gray-200 rounded-full h-2.5">
                      <div 
                        className={`h-2.5 rounded-full ${
                          terrainData.demAnalysis.stabilityScore > 0.66 
                            ? 'bg-green-500' 
                            : terrainData.demAnalysis.stabilityScore > 0.33 
                            ? 'bg-yellow-500' 
                            : 'bg-red-500'
                        }`}
                        style={{width: `${terrainData.demAnalysis.stabilityScore * 100}%`}}
                      ></div>
                    </div>
                    <div className="flex justify-between mt-1 text-xs text-gray-500">
                      <span>High Risk</span>
                      <span>Moderate</span>
                      <span>Low Risk</span>
                    </div>
                  </div>
                </div>
                
                <div>
                  <h4 className="text-sm font-medium text-gray-500 mb-2">Risk Factors</h4>
                  <ul className="space-y-2">
                    <li className="flex items-start">
                      <svg className="w-4 h-4 text-gray-500 mt-0.5 mr-2" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-1.731-1A3 3 0 0113 8a3.001 3.001 0 01-2 2.83V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clipRule="evenodd" />
                      </svg>
                      <span className="text-sm">
                        <span className="font-medium">Surface Roughness:</span> {terrainData.demAnalysis.roughnessIndex > 0.7 ? 'High' : 'Moderate'} 
                        ({terrainData.demAnalysis.roughnessIndex.toFixed(2)})
                      </span>
                    </li>
                    <li className="flex items-start">
                      <svg className="w-4 h-4 text-gray-500 mt-0.5 mr-2" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-1.731-1A3 3 0 0113 8a3.001 3.001 0 01-2 2.83V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clipRule="evenodd" />
                      </svg>
                      <span className="text-sm">
                        <span className="font-medium">Elevation Change:</span> {terrainData.demAnalysis.elevationChange.toFixed(2)} m
                      </span>
                    </li>
                    <li className="flex items-start">
                      <svg className="w-4 h-4 text-gray-500 mt-0.5 mr-2" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-1.731-1A3 3 0 0113 8a3.001 3.001 0 01-2 2.83V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clipRule="evenodd" />
                      </svg>
                      <span className="text-sm">
                        <span className="font-medium">Volume Estimate:</span> {terrainData.demAnalysis.volumeEstimate.toFixed(1)} m³
                      </span>
                    </li>
                  </ul>
                </div>
                
                {terrainData.demAnalysis.stabilityScore < 0.5 && (
                  <div className="p-3 bg-red-50 border border-red-200 rounded-md">
                    <div className="flex items-center">
                      <svg className="w-5 h-5 text-red-600 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                      </svg>
                      <span className="font-medium text-red-800">Warning: Unstable Terrain</span>
                    </div>
                    <p className="text-sm text-red-700 mt-1">
                      This terrain has characteristics associated with instability. Further assessment and monitoring recommended.
                    </p>
                  </div>
                )}
              </div>
            </DashboardCard>
          </DashboardGrid>
          
          {/* Map Placeholder (in a real application, this would be an interactive map) */}
          <DashboardCard title="Terrain Location Map">
            <div className="aspect-video bg-gray-100 rounded-md flex items-center justify-center">
              <div className="text-center">
                <svg className="w-12 h-12 text-gray-400 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7" />
                </svg>
                <p className="text-gray-500 mt-2">Interactive terrain map would be displayed here</p>
                <p className="text-sm text-gray-400">
                  Coordinates: {terrainData.siteInfo?.coordinates[0].toFixed(4)}, {terrainData.siteInfo?.coordinates[1].toFixed(4)}
                </p>
              </div>
            </div>
          </DashboardCard>
          
          {/* Action Buttons */}
          <div className="flex justify-between">
            <Link to={`/results/${predictionId || 'latest'}`}>
              <Button variant="outline">
                Back to Full Results
              </Button>
            </Link>
            
            <div className="flex space-x-3">
              <Button 
                variant="outline"
                onClick={() => {
                  if (terrainData) {
                    exportAsJSON(terrainData, `terrain-analysis-${terrainData.id || 'data'}`);
                  }
                }}
              >
                <svg className="w-4 h-4 mr-2" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
                Download as JSON
              </Button>
              <Button 
                variant="outline"
                onClick={() => {
                  if (terrainData) {
                    exportAsCSV(terrainData, `terrain-analysis-${terrainData.id || 'data'}`);
                  }
                }}
              >
                <svg className="w-4 h-4 mr-2" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
                Download as CSV
              </Button>
              <Button 
                variant="primary" 
                onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
              >
                <svg className="w-4 h-4 mr-2" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M4 5a2 2 0 00-2 2v8a2 2 0 002 2h12a2 2 0 002-2V7a2 2 0 00-2-2h-1.586a1 1 0 01-.707-.293l-1.121-1.121A2 2 0 0011.172 3H8.828a2 2 0 00-1.414.586L6.293 4.707A1 1 0 015.586 5H4zm6 9a3 3 0 100-6 3 3 0 000 6z" clipRule="evenodd" />
                </svg>
                View 3D Visualization
              </Button>
            </div>
          </div>
        </div>
      )}
    </MainLayout>
  );
};

export default TerrainAnalysisPage;