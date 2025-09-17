import type { RockfallInputParams } from './rockfall';
import type { RockfallPrediction } from './rockfall';

// API response structure
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: string;
}

// Prediction request response
export interface PredictionResponse extends ApiResponse<RockfallPrediction> {}

// Historical data response
export interface HistoricalDataResponse extends ApiResponse<{
  predictions: Array<{
    id?: string;
    date: string;
    inputParams: Partial<RockfallInputParams>;
    prediction: RockfallPrediction;
  }>;
}> {}