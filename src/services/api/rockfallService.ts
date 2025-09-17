import type { 
  RockfallInputParams, 
  RockfallPrediction 
} from '../../types/rockfall';
import type { 
  ApiResponse, 
  PredictionResponse,
  HistoricalDataResponse
} from '../../types/api';
import apiClient from './client';

// API endpoints
const ENDPOINTS = {
  PREDICT: '/predict',
  HISTORICAL_DATA: '/historical',
  MONITORING_DATA: '/monitoring',
  PREDICTION_BY_ID: '/predictions',
};

/**
 * Service for handling rockfall prediction API requests
 */
export const rockfallService = {
  /**
   * Submit input parameters and get rockfall prediction
   * @param params The rockfall input parameters
   * @returns Prediction response with probability, severity, etc.
   */
  getPrediction: async (params: RockfallInputParams): Promise<PredictionResponse> => {
    const response = await apiClient.post<PredictionResponse>(
      ENDPOINTS.PREDICT, 
      params
    );
    return response.data;
  },

  /**
   * Get prediction by ID
   * @param id The prediction ID to retrieve
   * @returns Prediction response with input parameters and prediction results
   */
  getPredictionById: async (id: string): Promise<PredictionResponse> => {
    const response = await apiClient.get<PredictionResponse>(
      `${ENDPOINTS.PREDICTION_BY_ID}/${id}`
    );
    return response.data;
  },

  /**
   * Get historical prediction data
   * @param limit Number of historical records to retrieve
   * @param offset Starting index for pagination
   * @returns Historical prediction data
   */
  getHistoricalData: async (limit = 10, offset = 0): Promise<HistoricalDataResponse> => {
    const response = await apiClient.get<HistoricalDataResponse>(
      ENDPOINTS.HISTORICAL_DATA,
      {
        params: { limit, offset },
      }
    );
    return response.data;
  },

  /**
   * Get monitoring data for a specific time period
   * @param startDate Start date for monitoring data
   * @param endDate End date for monitoring data
   * @param parameters Optional specific parameters to retrieve
   * @returns Monitoring data
   */
  getMonitoringData: async (
    startDate: string, 
    endDate: string, 
    parameters?: Array<keyof RockfallInputParams>
  ): Promise<ApiResponse<any>> => {
    const response = await apiClient.get(
      ENDPOINTS.MONITORING_DATA,
      {
        params: {
          startDate,
          endDate,
          parameters: parameters?.join(','),
        },
      }
    );
    return response.data;
  },
};

export default rockfallService;