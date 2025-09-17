import { useState } from 'react';
import { useRockfallForm } from './RockfallFormContext';
import { Button } from '../../ui/Button';
import { RockfallAPI } from '../../../services/api';
import type { RockfallPrediction } from '../../../types/rockfall';
import { ImageUploader } from './components/ImageUploader';

export const ReviewForm = () => {
  const { state, prevStep, setField } = useRockfallForm();
  const { formData, isSubmitting } = state;
  const [prediction, setPrediction] = useState<RockfallPrediction | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  // Handle image upload
  const handleImageCapture = (base64Image: string) => {
    setField('imageBase64', base64Image);
  };

  // Group parameters by category for better presentation
  const geologicalParams = {
    'Slope Angle': `${formData.slopeAngle}°`,
    'Slope Height': `${formData.slopeHeight} m`,
    'Rock Mass Rating': formData.rockMassRating,
    'Discontinuity Spacing': `${formData.discontinuitySpacing} m`,
    'Discontinuity Orientation': `${formData.discontinuityOrientation}°`,
    'Rock Density': `${formData.rockDensity} kg/m³`,
  };

  const environmentalParams = {
    'Rainfall Intensity': `${formData.rainfallIntensity} mm/day`,
    'Seismic Activity': `${formData.seismicActivity} g`,
    'Temperature Variation': `${formData.temperatureVariation}°C`,
    'Weathering Degree': formData.weatheringDegree,
  };

  const historicalParams = {
    'Previous Rockfalls': formData.previousRockfalls,
    'Time Since Last Event': `${formData.timeSinceLastEvent} days`,
  };

  const humanFactors = {
    'Blasting Activity': formData.blastingActivity ? 'Yes' : 'No',
    'Excavation Nearby': formData.excavationNearby ? 'Yes' : 'No',
  };

  const handleSubmit = async () => {
    try {
      setError(null);
      
      // Call the API service to get prediction
      const response = await RockfallAPI.getPrediction(formData as any);
      
      if (response.success && response.data) {
        setPrediction(response.data);
      } else {
        setError(response.error || 'Failed to get prediction');
      }
    } catch (err: any) {
      setError(err.message || 'An error occurred while submitting the form');
    }
  };

  // Format severity level for display
  const formatSeverity = (severity: string) => {
    const colors: Record<string, string> = {
      'low': 'bg-green-100 text-green-800',
      'moderate': 'bg-yellow-100 text-yellow-800',
      'high': 'bg-orange-100 text-orange-800',
      'very high': 'bg-red-100 text-red-800',
    };
    
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[severity] || ''}`}>
        {severity.charAt(0).toUpperCase() + severity.slice(1)}
      </span>
    );
  };

  // Format warning status for display
  const formatWarningStatus = (status: string) => {
    const colors: Record<string, string> = {
      'safe': 'bg-green-100 text-green-800',
      'watch': 'bg-blue-100 text-blue-800',
      'warning': 'bg-yellow-100 text-yellow-800',
      'danger': 'bg-red-100 text-red-800',
    };
    
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors[status] || ''}`}>
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </span>
    );
  };

  return (
    <div className="space-y-6 py-4">
      <h2 className="text-xl font-semibold text-gray-800">Review Input Parameters</h2>
      <p className="text-gray-600">
        Please review all input parameters before submitting for prediction.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* Geological Parameters */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-800 mb-3">Geological Parameters</h3>
          <div className="space-y-2">
            {Object.entries(geologicalParams).map(([key, value]) => (
              <div key={key} className="flex justify-between">
                <span className="text-gray-600">{key}:</span>
                <span className="font-medium">{value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Environmental Parameters */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-800 mb-3">Environmental Parameters</h3>
          <div className="space-y-2">
            {Object.entries(environmentalParams).map(([key, value]) => (
              <div key={key} className="flex justify-between">
                <span className="text-gray-600">{key}:</span>
                <span className="font-medium">{value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Historical Data */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-800 mb-3">Historical Data</h3>
          <div className="space-y-2">
            {Object.entries(historicalParams).map(([key, value]) => (
              <div key={key} className="flex justify-between">
                <span className="text-gray-600">{key}:</span>
                <span className="font-medium">{value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Human Factors */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium text-gray-800 mb-3">Human Factors</h3>
          <div className="space-y-2">
            {Object.entries(humanFactors).map(([key, value]) => (
              <div key={key} className="flex justify-between">
                <span className="text-gray-600">{key}:</span>
                <span className="font-medium">{value}</span>
              </div>
            ))}
          </div>
        </div>
        
        {/* Image Upload (Optional) */}
        <div className="bg-gray-50 p-4 rounded-lg md:col-span-2">
          <h3 className="font-medium text-gray-800 mb-3">Visual Analysis (Optional)</h3>
          <p className="text-gray-600 mb-4">
            Upload an image of the slope or area to enhance prediction accuracy with visual detection.
          </p>
          <ImageUploader 
            onImageCapture={handleImageCapture}
            className="mt-2" 
          />
        </div>
      </div>

      {/* Prediction Results */}
      {prediction && (
        <div className="mt-6 bg-white border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Prediction Results</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-3">
              <div>
                <span className="text-gray-600">Probability of Failure:</span>
                <div className="mt-1">
                  <div className="w-full bg-gray-200 rounded-full h-2.5">
                    <div 
                      className="bg-blue-600 h-2.5 rounded-full" 
                      style={{width: `${prediction.probabilityOfFailure * 100}%`}}
                    ></div>
                  </div>
                  <div className="text-right mt-1 text-sm font-medium">
                    {(prediction.probabilityOfFailure * 100).toFixed(1)}%
                  </div>
                </div>
              </div>
              
              <div>
                <span className="text-gray-600">Severity Level:</span>
                <div className="mt-1">
                  {formatSeverity(prediction.severityLevel)}
                </div>
              </div>
              
              <div>
                <span className="text-gray-600">Warning Status:</span>
                <div className="mt-1">
                  {formatWarningStatus(prediction.warningStatus)}
                </div>
              </div>
              
              {prediction.modelType && (
                <div>
                  <span className="text-gray-600">Model Type:</span>
                  <div className="mt-1 font-medium">
                    {prediction.modelType.charAt(0).toUpperCase() + prediction.modelType.slice(1)}
                  </div>
                </div>
              )}
            </div>
            
            <div className="space-y-3">
              <div>
                <span className="text-gray-600">Potential Volume:</span>
                <div className="mt-1 font-medium">
                  {prediction.potentialVolume.toFixed(2)} m³
                </div>
              </div>
              
              <div>
                <span className="text-gray-600">Runout Distance:</span>
                <div className="mt-1 font-medium">
                  {prediction.runoutDistance.toFixed(2)} m
                </div>
              </div>
              
              <div>
                <span className="text-gray-600">Confidence Level:</span>
                <div className="mt-1 font-medium">
                  {(prediction.confidenceLevel * 100).toFixed(1)}%
                </div>
              </div>
            </div>
          </div>
          
          {/* Visual Detection Results */}
          {prediction.visualDetection && (
            <div className="mt-6 border-t border-gray-200 pt-4">
              <h4 className="font-medium text-gray-700 mb-2">Visual Detection Results:</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Detections:</span>
                    <span className="font-medium">{prediction.visualDetection.detectionCount}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Significant Detections:</span>
                    <span className="font-medium">{prediction.visualDetection.significantDetections}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Average Confidence:</span>
                    <span className="font-medium">{(prediction.visualDetection.avgConfidence * 100).toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Visual Risk Level:</span>
                    <span className="font-medium">
                      {formatSeverity(prediction.visualDetection.visualRiskLevel)}
                    </span>
                  </div>
                </div>
                {prediction.visualDetection.imageUrl && (
                  <div>
                    <img 
                      src={prediction.visualDetection.imageUrl} 
                      alt="Annotated Detection" 
                      className="rounded-md border border-gray-300 w-full h-auto"
                    />
                  </div>
                )}
              </div>
            </div>
          )}
          
          {/* DEM Analysis Results */}
          {prediction.demAnalysis && (
            <div className="mt-6 border-t border-gray-200 pt-4">
              <h4 className="font-medium text-gray-700 mb-2">DEM Analysis:</h4>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Roughness Index:</span>
                    <span className="font-medium">{prediction.demAnalysis.roughnessIndex.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Volume Estimate:</span>
                    <span className="font-medium">{prediction.demAnalysis.volumeEstimate.toFixed(2)} m³</span>
                  </div>
                </div>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Elevation Change:</span>
                    <span className="font-medium">{prediction.demAnalysis.elevationChange.toFixed(2)} m</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Stability Score:</span>
                    <span className="font-medium">{(prediction.demAnalysis.stabilityScore * 100).toFixed(1)}%</span>
                  </div>
                </div>
                <div>
                  <a 
                    href="#terrain-visualization" 
                    className="text-blue-500 hover:text-blue-700 flex items-center"
                  >
                    <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path>
                    </svg>
                    View 3D Terrain Analysis
                  </a>
                </div>
              </div>
            </div>
          )}
          
          {/* Recommendations */}
          <div className="mt-6 border-t border-gray-200 pt-4">
            <h4 className="font-medium text-gray-700 mb-2">Recommended Actions:</h4>
            <ul className="list-disc list-inside space-y-1 text-gray-600">
              {prediction.recommendedActions.map((recommendation, index) => (
                <li key={index}>{recommendation}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="mt-4 p-3 bg-red-100 border border-red-300 rounded-md">
          <p className="text-red-700">{error}</p>
        </div>
      )}

      <div className="flex justify-between mt-6">
        <Button
          variant="outline"
          onClick={prevStep}
          className="px-6"
        >
          Previous
        </Button>
        <Button
          variant="primary"
          onClick={handleSubmit}
          isLoading={isSubmitting}
          className="px-6"
        >
          {prediction ? 'Recalculate Prediction' : 'Submit for Prediction'}
        </Button>
      </div>
    </div>
  );
};