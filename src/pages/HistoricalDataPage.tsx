import { useEffect, useState, useMemo, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { MainLayout } from '../components/layout';
import { 
  PageHeader, 
  DashboardCard 
} from '../components/layout/DashboardLayout';
import { HistoricalChart } from '../components/charts';
import { Button } from '../components/ui/Button';
import { RockfallAPI } from '../services/api';
import type { RockfallPrediction } from '../types/rockfall';

interface HistoricalPrediction {
  id?: string;
  date: string;
  prediction: RockfallPrediction;
}

export const HistoricalDataPage = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [historicalData, setHistoricalData] = useState<HistoricalPrediction[]>([]);
  const [limit, setLimit] = useState(10);
  
  // Filtering states
  const [searchTerm, setSearchTerm] = useState('');
  const [dateRange, setDateRange] = useState<{start: string, end: string}>({
    start: '', 
    end: new Date().toISOString().split('T')[0]
  });
  const [selectedSeverity, setSelectedSeverity] = useState<string>('all');
  const [selectedWarningStatus, setSelectedWarningStatus] = useState<string>('all');

  // Fetch data on component mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Get historical data
        const historyResponse = await RockfallAPI.getHistoricalData(limit, 0);
        
        if (historyResponse.success && historyResponse.data?.predictions) {
          // Sort predictions by date
          const sortedPredictions = [...historyResponse.data.predictions]
            .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
            .map(item => ({
              id: item.id, // Preserve the id for routing
              date: item.date,
              prediction: item.prediction
            }));
          
          setHistoricalData(sortedPredictions);
        } else {
          setError(historyResponse.error || 'Failed to load historical data');
        }
      } catch (err: any) {
        setError(err.message || 'An error occurred');
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, [limit]);

  // Filter data based on search term and filters
  const filteredData = useMemo(() => {
    return historicalData.filter(item => {
      // Date range filter
      const itemDate = new Date(item.date);
      const startDateFilter = dateRange.start ? new Date(dateRange.start) : null;
      const endDateFilter = dateRange.end ? new Date(dateRange.end) : null;
      
      if (startDateFilter && itemDate < startDateFilter) return false;
      if (endDateFilter && itemDate > endDateFilter) return false;
      
      // Severity level filter
      if (selectedSeverity !== 'all' && item.prediction.severityLevel !== selectedSeverity) return false;
      
      // Warning status filter
      if (selectedWarningStatus !== 'all' && item.prediction.warningStatus !== selectedWarningStatus) return false;
      
      // Search term filter (check if search term exists in any string property)
      if (searchTerm) {
        const searchLower = searchTerm.toLowerCase();
        const dateMatch = new Date(item.date).toLocaleDateString().toLowerCase().includes(searchLower);
        const severityMatch = item.prediction.severityLevel.toLowerCase().includes(searchLower);
        const warningMatch = item.prediction.warningStatus.toLowerCase().includes(searchLower);
        
        return dateMatch || severityMatch || warningMatch;
      }
      
      return true;
    });
  }, [historicalData, searchTerm, dateRange, selectedSeverity, selectedWarningStatus]);

  // Format data for chart
  const getChartData = useCallback(() => {
    return filteredData.map(item => ({
      date: item.date,
      probability: item.prediction.probabilityOfFailure,
      severityLevel: item.prediction.severityLevel
    }));
  }, [filteredData]);
  
  // Handle filter reset
  const resetFilters = () => {
    setSearchTerm('');
    setDateRange({ start: '', end: new Date().toISOString().split('T')[0] });
    setSelectedSeverity('all');
    setSelectedWarningStatus('all');
  };

  // Load more data
  const handleLoadMore = () => {
    setLimit(prevLimit => prevLimit + 10);
  };

  return (
    <MainLayout>
      <PageHeader 
        title="Historical Data" 
        subtitle="View past rockfall prediction data and analyze trends"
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

      {/* Historical data content */}
      {!loading && !error && (
        <div className="space-y-8">
          {/* Filters */}
          <DashboardCard title="Search & Filter">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* Search input */}
              <div>
                <label htmlFor="search" className="block text-sm font-medium text-gray-700 mb-1">
                  Search
                </label>
                <input
                  type="text"
                  id="search"
                  placeholder="Search predictions..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="shadow-sm focus:ring-blue-500 focus:border-blue-500 block w-full sm:text-sm border-gray-300 rounded-md"
                />
              </div>
              
              {/* Date range */}
              <div>
                <label htmlFor="date-start" className="block text-sm font-medium text-gray-700 mb-1">
                  Date Range
                </label>
                <div className="flex space-x-2">
                  <input
                    type="date"
                    id="date-start"
                    value={dateRange.start}
                    onChange={(e) => setDateRange(prev => ({ ...prev, start: e.target.value }))}
                    className="shadow-sm focus:ring-blue-500 focus:border-blue-500 block w-full sm:text-sm border-gray-300 rounded-md"
                  />
                  <span className="self-center text-gray-500">to</span>
                  <input
                    type="date"
                    id="date-end"
                    value={dateRange.end}
                    onChange={(e) => setDateRange(prev => ({ ...prev, end: e.target.value }))}
                    className="shadow-sm focus:ring-blue-500 focus:border-blue-500 block w-full sm:text-sm border-gray-300 rounded-md"
                  />
                </div>
              </div>
              
              {/* Severity filter */}
              <div>
                <label htmlFor="severity" className="block text-sm font-medium text-gray-700 mb-1">
                  Severity Level
                </label>
                <select
                  id="severity"
                  value={selectedSeverity}
                  onChange={(e) => setSelectedSeverity(e.target.value)}
                  className="shadow-sm focus:ring-blue-500 focus:border-blue-500 block w-full sm:text-sm border-gray-300 rounded-md"
                >
                  <option value="all">All Severities</option>
                  <option value="low">Low</option>
                  <option value="moderate">Moderate</option>
                  <option value="high">High</option>
                  <option value="very high">Very High</option>
                </select>
              </div>
              
              {/* Warning status filter */}
              <div>
                <label htmlFor="warning" className="block text-sm font-medium text-gray-700 mb-1">
                  Warning Status
                </label>
                <select
                  id="warning"
                  value={selectedWarningStatus}
                  onChange={(e) => setSelectedWarningStatus(e.target.value)}
                  className="shadow-sm focus:ring-blue-500 focus:border-blue-500 block w-full sm:text-sm border-gray-300 rounded-md"
                >
                  <option value="all">All Statuses</option>
                  <option value="safe">Safe</option>
                  <option value="watch">Watch</option>
                  <option value="warning">Warning</option>
                  <option value="danger">Danger</option>
                </select>
              </div>
            </div>
            
            {/* Filter actions */}
            <div className="mt-4 flex justify-end">
              <Button
                variant="outline"
                onClick={resetFilters}
                className="text-gray-600"
              >
                Reset Filters
              </Button>
            </div>
            
            {/* Filter summary */}
            <div className="mt-4 text-sm text-gray-500">
              Showing {filteredData.length} of {historicalData.length} predictions
            </div>
          </DashboardCard>
          
          {/* Historical Chart */}
          <DashboardCard title="Risk Probability Over Time">
            {filteredData.length > 0 ? (
              <HistoricalChart 
                data={getChartData()}
                title="" 
              />
            ) : (
              <div className="text-center py-8 text-gray-500">
                No matching data available
              </div>
            )}
          </DashboardCard>
          
          {/* Data Table */}
          <DashboardCard title="Historical Prediction Data">
            {filteredData.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Date
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Risk Probability
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Severity Level
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Warning Status
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Potential Volume
                      </th>
                      <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Actions
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {filteredData.map((item, index) => (
                      <tr key={index} className={index % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {new Date(item.date).toLocaleDateString()}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {(item.prediction.probabilityOfFailure * 100).toFixed(1)}%
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full
                            ${item.prediction.severityLevel === 'low' ? 'bg-green-100 text-green-800' : 
                              item.prediction.severityLevel === 'moderate' ? 'bg-yellow-100 text-yellow-800' :
                              item.prediction.severityLevel === 'high' ? 'bg-orange-100 text-orange-800' :
                              'bg-red-100 text-red-800'}`}
                          >
                            {item.prediction.severityLevel.charAt(0).toUpperCase() + item.prediction.severityLevel.slice(1)}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full
                            ${item.prediction.warningStatus === 'safe' ? 'bg-green-100 text-green-800' : 
                              item.prediction.warningStatus === 'watch' ? 'bg-blue-100 text-blue-800' :
                              item.prediction.warningStatus === 'warning' ? 'bg-yellow-100 text-yellow-800' :
                              'bg-red-100 text-red-800'}`}
                          >
                            {item.prediction.warningStatus.charAt(0).toUpperCase() + item.prediction.warningStatus.slice(1)}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {item.prediction.potentialVolume.toFixed(2)} m³
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm space-x-3">
                          <Link 
                            to={`/results/${item.id || 'latest'}`} 
                            className="text-blue-600 hover:text-blue-800"
                          >
                            Results
                          </Link>
                          {item.prediction.demAnalysis && (
                            <Link 
                              to={`/terrain/${item.id || 'latest'}`} 
                              className="text-green-600 hover:text-green-800"
                            >
                              3D Terrain
                            </Link>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="text-center py-8 text-gray-500">
                {historicalData.length === 0 ? 'No historical data available yet' : 'No data matches your search criteria'}
              </div>
            )}
            
            {filteredData.length > 0 && (
              <div className="mt-6 text-center">
                <Button
                  variant="outline"
                  onClick={handleLoadMore}
                  isLoading={loading}
                >
                  Load More
                </Button>
              </div>
            )}
          </DashboardCard>
        </div>
      )}
    </MainLayout>
  );
};

export default HistoricalDataPage;