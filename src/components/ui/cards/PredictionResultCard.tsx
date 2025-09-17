import type { RockfallPrediction } from '../../../types/rockfall';
import { 
  RiskGauge, 
  SeverityIndicator, 
  WarningStatusBadge, 
  RecommendationList 
} from '../../charts';

interface PredictionResultCardProps {
  prediction: RockfallPrediction;
  className?: string;
}

export const PredictionResultCard = ({ 
  prediction, 
  className = '' 
}: PredictionResultCardProps) => {
  return (
    <div className={`bg-white rounded-lg shadow-md overflow-hidden ${className}`}>
      <div className="p-6">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">
          Rockfall Prediction Results
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Left Column - Risk Gauge and Status */}
          <div className="flex flex-col items-center justify-center space-y-6">
            <RiskGauge 
              probability={prediction.probabilityOfFailure} 
              size={200}
              thickness={25}
            />

            <div className="w-full space-y-4">
              <SeverityIndicator 
                severity={prediction.severityLevel} 
                size="md" 
              />
              
              <div className="flex justify-center">
                <WarningStatusBadge 
                  status={prediction.warningStatus} 
                  size="md" 
                />
              </div>
            </div>
          </div>

          {/* Right Column - Details */}
          <div className="space-y-4">
            <div>
              <h4 className="text-sm font-medium text-gray-500 mb-1">
                Confidence Level
              </h4>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full" 
                  style={{width: `${prediction.confidenceLevel * 100}%`}}
                ></div>
              </div>
              <div className="text-right mt-1 text-sm font-medium text-gray-700">
                {(prediction.confidenceLevel * 100).toFixed(0)}%
              </div>
            </div>

            <div>
              <h4 className="text-sm font-medium text-gray-500 mb-1">
                Potential Volume
              </h4>
              <p className="text-lg font-medium text-gray-800">
                {prediction.potentialVolume.toFixed(2)} m³
              </p>
            </div>

            <div>
              <h4 className="text-sm font-medium text-gray-500 mb-1">
                Runout Distance
              </h4>
              <p className="text-lg font-medium text-gray-800">
                {prediction.runoutDistance.toFixed(2)} m
              </p>
            </div>
          </div>
        </div>

        {/* Recommendations Section */}
        <div className="mt-6">
          <RecommendationList recommendations={prediction.recommendedActions} />
        </div>
      </div>
    </div>
  );
};

export default PredictionResultCard;