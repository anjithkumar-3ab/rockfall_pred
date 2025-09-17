// Define types for rockfall prediction data

// Input parameters for rockfall risk prediction
export interface RockfallInputParams {
  // Geological parameters
  slopeAngle: number; // in degrees
  slopeHeight: number; // in meters
  rockMassRating: number; // RMR value (0-100)
  discontinuitySpacing: number; // in meters
  discontinuityOrientation: number; // in degrees relative to slope face
  rockDensity: number; // in kg/m3
  
  // Environmental parameters
  rainfallIntensity: number; // in mm/day
  seismicActivity: number; // PGA (Peak Ground Acceleration) in g
  temperatureVariation: number; // in degrees Celsius
  weatheringDegree: number; // scale from 0-5 (fresh to completely weathered)
  
  // Historical data
  previousRockfalls: number; // number of previous events
  timeSinceLastEvent: number; // in days
  
  // Human factors
  blastingActivity: boolean; // true if blasting is conducted nearby
  excavationNearby: boolean; // true if excavation is conducted nearby
  
  // Visual analysis
  imageBase64?: string; // Base64-encoded image for YOLO detection
}

// Output prediction results
export interface RockfallPrediction {
  probabilityOfFailure: number; // 0-1 (or 0-100%)
  severityLevel: 'low' | 'moderate' | 'high' | 'very high'; // categorical severity
  potentialVolume: number; // in cubic meters
  runoutDistance: number; // in meters
  recommendedActions: string[]; // safety recommendations
  confidenceLevel: number; // 0-1 (prediction confidence)
  warningStatus: 'safe' | 'watch' | 'warning' | 'danger'; // overall status
  modelType?: 'xgboost' | 'random_forest' | 'svm' | 'ensemble'; // model used for prediction
  
  // YOLOv8 detection results (if available)
  visualDetection?: {
    detectionCount: number; // number of rockfalls detected
    significantDetections: number; // number of significant rockfalls
    maxRockfallArea: number; // area of largest rockfall
    avgConfidence: number; // average detection confidence
    visualRiskLevel: 'low' | 'medium' | 'high'; // risk level from visual analysis
    imageUrl?: string; // URL to the annotated image (if available)
  };
  
  // 3D DEM-derived features (if available)
  demAnalysis?: {
    slopeProfile: number[]; // array of slope values along profile
    roughnessIndex: number; // surface roughness index
    volumeEstimate: number; // estimated volume from 3D analysis
    elevationChange: number; // change in elevation over time
    stabilityScore: number; // calculated stability score
  };
  
  // Feature importance for explainability
  featureImportance?: Record<string, number>; // mapping feature names to importance values
}

// Monitoring data point
export interface MonitoringDataPoint {
  timestamp: string; // ISO datetime
  parameter: keyof RockfallInputParams;
  value: number | boolean;
  locationId: string;
}