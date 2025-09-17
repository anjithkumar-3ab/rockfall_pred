import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MainLayout } from '../components/layout';
import { 
  PageHeader, 
  DashboardGrid, 
  DashboardCard 
} from '../components/layout/DashboardLayout';
import { 
  RiskGauge, 
  WarningStatusBadge, 
  HistoricalChart 
} from '../components/charts';
import { Button } from '../components/ui/Button';
import { RockfallAPI } from '../services/api';
import type { RockfallPrediction } from '../types/rockfall';
import type { HistoricalDataResponse } from '../types/api';

export const HomePage = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [latestPrediction, setLatestPrediction] = useState<RockfallPrediction | null>(null);
  const [historicalData, setHistoricalData] = useState<Array<{
    date: string;
    probability: number;
    severityLevel: RockfallPrediction['severityLevel'];
  }>>([]);

  // Fetch data on component mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Get historical data which includes the latest prediction
        const historyResponse = await RockfallAPI.getHistoricalData(5, 0);
        
        if (historyResponse.success && historyResponse.data?.predictions) {
          // Get the latest prediction
          const sortedPredictions = [...historyResponse.data.predictions]
            .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
          
          if (sortedPredictions.length > 0) {
            setLatestPrediction(sortedPredictions[0].prediction);
          }
          
          // Format historical data for the chart
          const formattedData = historyResponse.data.predictions.map(item => ({
            date: item.date,
            probability: item.prediction.probabilityOfFailure,
            severityLevel: item.prediction.severityLevel
          }));
          
          setHistoricalData(formattedData);
        } else {
          setError(historyResponse.error || 'Failed to load data');
        }
      } catch (err: any) {
        setError(err.message || 'An error occurred');
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  return (
    <MainLayout>
      <PageHeader 
        title="Rockfall Prediction Dashboard" 
        subtitle="Overview of the latest prediction and historical data"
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
          <button 
            className="mt-2 text-sm text-red-600 underline"
            onClick={() => window.location.reload()}
          >
            Try again
          </button>
        </div>
      )}

      {/* Dashboard content */}
      {!loading && !error && (
        <>
          {/* Latest Prediction Section */}
          {latestPrediction ? (
            <DashboardGrid columns={2}>
              <DashboardCard title="Latest Risk Assessment">
                <div className="flex flex-col items-center">
                  <RiskGauge 
                    probability={latestPrediction.probabilityOfFailure} 
                    size={180}
                  />
                  <div className="mt-4">
                    <WarningStatusBadge 
                      status={latestPrediction.warningStatus} 
                      size="lg" 
                    />
                  </div>
                  <div className="mt-6 w-full">
                    <Link to="/results/latest">
                      <Button variant="outline" fullWidth>
                        View Full Details
                      </Button>
                    </Link>
                  </div>
                </div>
              </DashboardCard>
              
              <DashboardCard title="Key Information">
                <div className="space-y-4">
                  <div>
                    <h4 className="text-sm font-medium text-gray-500">Severity Level</h4>
                    <p className="mt-1 text-lg font-medium text-gray-800">
                      {latestPrediction.severityLevel.charAt(0).toUpperCase() + latestPrediction.severityLevel.slice(1)}
                    </p>
                  </div>
                  
                  <div>
                    <h4 className="text-sm font-medium text-gray-500">Potential Volume</h4>
                    <p className="mt-1 text-lg font-medium text-gray-800">
                      {latestPrediction.potentialVolume.toFixed(2)} m³
                    </p>
                  </div>
                  
                  <div>
                    <h4 className="text-sm font-medium text-gray-500">Runout Distance</h4>
                    <p className="mt-1 text-lg font-medium text-gray-800">
                      {latestPrediction.runoutDistance.toFixed(2)} m
                    </p>
                  </div>
                  
                  <div>
                    <h4 className="text-sm font-medium text-gray-500">Top Recommendation</h4>
                    <p className="mt-1 text-gray-700">
                      {latestPrediction.recommendedActions[0] || 'No recommendations available'}
                    </p>
                  </div>
                </div>
              </DashboardCard>
            </DashboardGrid>
          ) : (
            <div className="bg-yellow-50 border border-yellow-200 text-yellow-700 px-4 py-3 rounded-md mb-6">
              <p>No predictions have been made yet. Create your first prediction to get started.</p>
              <div className="mt-3">
                <Link to="/input">
                  <Button variant="primary">
                    Create Prediction
                  </Button>
                </Link>
              </div>
            </div>
          )}

          {/* Historical Data Section */}
          <div className="mt-8">
            <DashboardCard title="Historical Risk Assessment">
              {historicalData.length > 0 ? (
                <HistoricalChart 
                  data={historicalData}
                  title="Risk Probability Over Time" 
                />
              ) : (
                <div className="text-center py-8 text-gray-500">
                  No historical data available yet
                </div>
              )}
            </DashboardCard>
          </div>

          {/* Quick Links Section */}
          <div className="mt-8">
            <h2 className="text-xl font-bold text-gray-800 mb-4">
              Quick Actions
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Link 
                to="/input" 
                className="bg-white border border-gray-200 rounded-lg p-4 flex flex-col items-center text-center hover:bg-blue-50 hover:border-blue-200 transition-colors duration-200"
              >
                <svg className="w-8 h-8 text-blue-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                <h3 className="font-medium text-gray-800">New Prediction</h3>
                <p className="mt-1 text-sm text-gray-600">
                  Submit parameters for a new rockfall risk prediction
                </p>
              </Link>
              
              <Link 
                to="/results/latest" 
                className="bg-white border border-gray-200 rounded-lg p-4 flex flex-col items-center text-center hover:bg-blue-50 hover:border-blue-200 transition-colors duration-200"
              >
                <svg className="w-8 h-8 text-blue-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
                <h3 className="font-medium text-gray-800">View Results</h3>
                <p className="mt-1 text-sm text-gray-600">
                  View detailed results from recent predictions
                </p>
              </Link>
              
              <Link 
                to="/historical" 
                className="bg-white border border-gray-200 rounded-lg p-4 flex flex-col items-center text-center hover:bg-blue-50 hover:border-blue-200 transition-colors duration-200"
              >
                <svg className="w-8 h-8 text-blue-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <h3 className="font-medium text-gray-800">Historical Data</h3>
                <p className="mt-1 text-sm text-gray-600">
                  View historical rockfall prediction data and trends
                </p>
              </Link>
              
              <Link 
                to="/live-sensors" 
                className="bg-white border border-gray-200 rounded-lg p-4 flex flex-col items-center text-center hover:bg-blue-50 hover:border-blue-200 transition-colors duration-200"
              >
                <svg className="w-8 h-8 text-blue-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                <h3 className="font-medium text-gray-800">Live Sensors</h3>
                <p className="mt-1 text-sm text-gray-600">
                  Monitor real-time sensor data and alerts
                </p>
              </Link>
              
              <Link 
                to="/terrain/latest" 
                className="bg-white border border-gray-200 rounded-lg p-4 flex flex-col items-center text-center hover:bg-blue-50 hover:border-blue-200 transition-colors duration-200"
              >
                <svg className="w-8 h-8 text-blue-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5.121 17.804A13.937 13.937 0 0112 16c2.5 0 4.847.655 6.879 1.804M15 10a3 3 0 11-6 0 3 3 0 016 0zm6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <h3 className="font-medium text-gray-800">Terrain Analysis</h3>
                <p className="mt-1 text-sm text-gray-600">
                  2D visualization of terrain analysis results
                </p>
              </Link>
              
              <Link 
                to="/terrain-3d" 
                className="bg-white border border-gray-200 rounded-lg p-4 flex flex-col items-center text-center hover:bg-blue-50 hover:border-blue-200 transition-colors duration-200"
              >
                <svg className="w-8 h-8 text-blue-600 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9" />
                </svg>
                <h3 className="font-medium text-gray-800">3D Terrain View</h3>
                <p className="mt-1 text-sm text-gray-600">
                  Interactive 3D visualization of terrain and risk areas
                </p>
              </Link>
            </div>
          </div>
        </>
      )}
    </MainLayout>
  );
};

export default HomePage;