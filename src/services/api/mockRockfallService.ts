import type { 
  RockfallInputParams, 
  RockfallPrediction,
  MonitoringDataPoint
} from '../../types/rockfall';
import type { 
  ApiResponse, 
  PredictionResponse,
  HistoricalDataResponse 
} from '../../types/api';

// Mock data for testing without backend
const mockPrediction = (params: RockfallInputParams): RockfallPrediction => {
  // This is a simplified mock algorithm - not based on real calculations
  const slopeRiskFactor = params.slopeAngle / 90 * params.slopeHeight / 100;
  const weatherRiskFactor = params.rainfallIntensity / 100 + params.weatheringDegree / 5;
  const historyRiskFactor = Math.min(params.previousRockfalls / 10, 1) * 
    (1 - Math.min(params.timeSinceLastEvent / 365, 1));
  const humanRiskFactor = (params.blastingActivity ? 0.2 : 0) + 
    (params.excavationNearby ? 0.1 : 0);
  
  // Combined probability calculation
  let probability = (
    slopeRiskFactor * 0.4 + 
    weatherRiskFactor * 0.3 + 
    historyRiskFactor * 0.2 + 
    humanRiskFactor * 0.1
  );
  probability = Math.min(Math.max(probability, 0), 1);
  
  // Determine severity based on probability
  let severity: RockfallPrediction['severityLevel'] = 'low';
  if (probability > 0.75) severity = 'very high';
  else if (probability > 0.5) severity = 'high';
  else if (probability > 0.25) severity = 'moderate';
  
  // Warning status determination
  let warningStatus: RockfallPrediction['warningStatus'] = 'safe';
  if (probability > 0.7) warningStatus = 'danger';
  else if (probability > 0.4) warningStatus = 'warning';
  else if (probability > 0.2) warningStatus = 'watch';
  
  // Generate mock DEM analysis data
  const generateSlopeProfile = () => {
    const points = 50;
    const profile: number[] = [];
    
    // Base terrain height
    const baseHeight = 100;
    
    // Generate a realistic terrain profile with variable roughness
    for (let i = 0; i < points; i++) {
      // Combine sine waves of different frequencies for natural-looking terrain
      const slowWave = Math.sin(i / 10) * 20;
      const mediumWave = Math.sin(i / 4) * 10;
      const fastWave = Math.sin(i / 2) * 5;
      
      // Add some randomness based on slope parameters
      const randomness = (params.rockMassRating / 100) * Math.random() * 15;
      
      // Combine waves with some randomness
      const height = baseHeight + slowWave + mediumWave + fastWave + randomness;
      
      profile.push(height);
    }
    
    return profile;
  };
  
  // Generate recommendations based on risk factors
  const recommendations: string[] = [];
  if (params.rainfallIntensity > 50) {
    recommendations.push('Monitor drainage systems during heavy rainfall');
  }
  if (params.slopeAngle > 60) {
    recommendations.push('Consider slope reinforcement measures');
  }
  if (params.previousRockfalls > 3) {
    recommendations.push('Increase monitoring frequency in historically active areas');
  }
  if (params.blastingActivity) {
    recommendations.push('Suspend blasting activities during periods of heavy rainfall');
  }
  
  // Add a general recommendation based on severity
  if (severity === 'very high' || severity === 'high') {
    recommendations.push('Implement evacuation procedures for high-risk areas');
  }
  
  // Use our slope profile generator
  const slopeProfile = generateSlopeProfile();
  const roughnessIndex = 0.3 + (params.weatheringDegree / 5 * 0.7); // Scale 0.3-1.0
  const volumeEstimate = params.slopeHeight * params.rockDensity * Math.random() * 0.01;
  const elevationChange = (Math.random() * 4) - 2; // -2 to +2 meters
  const stabilityScore = 1 - probability; // Inverse of probability of failure
  
  return {
    probabilityOfFailure: probability,
    severityLevel: severity,
    potentialVolume: params.slopeHeight * params.rockDensity * Math.random() * 10,
    runoutDistance: params.slopeHeight * 1.5 * (1 + probability),
    recommendedActions: recommendations,
    confidenceLevel: 0.7, // Fixed mock confidence
    warningStatus: warningStatus,
    
    // Add DEM analysis data
    demAnalysis: {
      slopeProfile,
      roughnessIndex,
      volumeEstimate,
      elevationChange,
      stabilityScore
    }
  };
};

// Generate mock historical data based on a single set of input params
const generateMockHistoricalData = (
  baseParams: Partial<RockfallInputParams>, 
  count: number
) => {
  const result = [];
  const now = new Date();
  
  for (let i = 0; i < count; i++) {
    // Create a date in the past
    const date = new Date(now);
    date.setDate(date.getDate() - (count - i) * 7); // One week apart
    
    // Slightly vary the params for each historical record
    const params: RockfallInputParams = {
      slopeAngle: 65 + Math.random() * 10,
      slopeHeight: 120 + Math.random() * 30,
      rockMassRating: 55 + Math.random() * 20,
      discontinuitySpacing: 0.5 + Math.random() * 1,
      discontinuityOrientation: 45 + Math.random() * 30,
      rockDensity: 2500 + Math.random() * 500,
      rainfallIntensity: 30 + Math.random() * 50,
      seismicActivity: 0.1 + Math.random() * 0.3,
      temperatureVariation: 10 + Math.random() * 15,
      weatheringDegree: 2 + Math.random() * 2,
      previousRockfalls: 2 + Math.floor(Math.random() * 5),
      timeSinceLastEvent: 30 + Math.random() * 100,
      blastingActivity: Math.random() > 0.7,
      excavationNearby: Math.random() > 0.6,
      ...baseParams
    };
    
    // Generate a prediction for these params
    const prediction = mockPrediction(params);
    
    result.push({
      id: `pred-${Date.now().toString(36)}-${Math.random().toString(36).substring(2, 5)}`,
      date: date.toISOString(),
      inputParams: params,
      prediction: prediction
    });
  }
  
  return result;
};

// Generate mock monitoring data
const generateMockMonitoringData = (
  startDate: string,
  endDate: string,
  parameters: Array<keyof RockfallInputParams> = []
): MonitoringDataPoint[] => {
  const result: MonitoringDataPoint[] = [];
  const start = new Date(startDate);
  const end = new Date(endDate);
  const dayDiff = Math.ceil((end.getTime() - start.getTime()) / (1000 * 3600 * 24));
  
  // If no specific parameters are requested, use these defaults
  const paramsToMonitor = parameters.length > 0 
    ? parameters 
    : ['rainfallIntensity', 'seismicActivity', 'temperatureVariation'];
    
  // Generate data points for each day and parameter
  for (let day = 0; day <= dayDiff; day++) {
    const current = new Date(start);
    current.setDate(start.getDate() + day);
    
    paramsToMonitor.forEach(param => {
      // Skip boolean parameters in the mock data for simplicity
      if (typeof param === 'string' && 
          param !== 'blastingActivity' && 
          param !== 'excavationNearby') {
        
        result.push({
          timestamp: current.toISOString(),
          parameter: param as keyof RockfallInputParams,
          value: generateMockParameterValue(param as string),
          locationId: 'MAIN-01' // Mock location ID
        });
      }
    });
  }
  
  return result;
};

// Helper to generate realistic values for different parameters
const generateMockParameterValue = (parameter: string): number => {
  switch(parameter) {
    case 'rainfallIntensity':
      return Math.random() * 100; // 0-100 mm/day
    case 'seismicActivity':
      return Math.random() * 0.5; // 0-0.5 g
    case 'temperatureVariation':
      return Math.random() * 20; // 0-20 degrees C
    case 'slopeAngle':
      return 60 + Math.random() * 15; // 60-75 degrees
    case 'rockMassRating':
      return 40 + Math.random() * 40; // 40-80 RMR
    case 'weatheringDegree':
      return Math.random() * 5; // 0-5 scale
    default:
      return Math.random() * 100; // Default range for unknown parameters
  }
};

/**
 * Mock service for rockfall prediction API
 * For development and testing without backend
 */
export const mockRockfallService = {
  /**
   * Get a mock prediction based on input parameters
   */
  getPrediction: async (params: RockfallInputParams): Promise<PredictionResponse> => {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 800));
    
    const prediction = mockPrediction(params);
    
    return {
      success: true,
      data: prediction,
      timestamp: new Date().toISOString()
    };
  },

  /**
   * Get prediction by ID
   * @param id The prediction ID to retrieve
   */
  getPredictionById: async (id: string): Promise<PredictionResponse> => {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 600));
    
    // Generate a consistent prediction based on the ID
    // If it's a valid ID format, return a prediction, otherwise return not found
    if (id && id.startsWith('pred-')) {
      const mockBaseParams: Partial<RockfallInputParams> = {
        rockMassRating: 60,
        rockDensity: 2700,
      };
      
      // Generate a single mock prediction
      const predictions = generateMockHistoricalData(mockBaseParams, 1);
      
      // Add the requested ID
      const prediction = {
        ...predictions[0],
        id
      };
      
      return {
        success: true,
        data: prediction as any,  // Type assertion to match PredictionResponse
        timestamp: new Date().toISOString()
      };
    } else {
      return {
        success: false,
        error: 'Prediction not found',
        timestamp: new Date().toISOString()
      };
    }
  },
  
  /**
   * Get mock historical prediction data
   */
  getHistoricalData: async (limit = 10, offset = 0): Promise<HistoricalDataResponse> => {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    const mockBaseParams: Partial<RockfallInputParams> = {
      rockMassRating: 60,
      rockDensity: 2700,
    };
    
    const predictions = generateMockHistoricalData(mockBaseParams, limit);
    
    return {
      success: true,
      data: { predictions },
      timestamp: new Date().toISOString()
    };
  },
  
  /**
   * Get mock monitoring data for a specific time period
   */
  getMonitoringData: async (
    startDate: string, 
    endDate: string, 
    parameters?: Array<keyof RockfallInputParams>
  ): Promise<ApiResponse<{ monitoringData: MonitoringDataPoint[] }>> => {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1200));
    
    const monitoringData = generateMockMonitoringData(
      startDate, 
      endDate, 
      parameters
    );
    
    return {
      success: true,
      data: { monitoringData },
      timestamp: new Date().toISOString()
    };
  }
};

export default mockRockfallService;