import type { RockfallPrediction } from '../../types/rockfall';

interface SeverityIndicatorProps {
  severity: RockfallPrediction['severityLevel'];
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
  className?: string;
}

export const SeverityIndicator = ({
  severity,
  size = 'md',
  showLabel = true,
  className = '',
}: SeverityIndicatorProps) => {
  // Define colors for different severity levels
  const colorMap: Record<RockfallPrediction['severityLevel'], string> = {
    'low': 'bg-green-500',
    'moderate': 'bg-yellow-500',
    'high': 'bg-orange-500',
    'very high': 'bg-red-500',
  };

  // Define text colors for different severity levels
  const textColorMap: Record<RockfallPrediction['severityLevel'], string> = {
    'low': 'text-green-800',
    'moderate': 'text-yellow-800',
    'high': 'text-orange-800',
    'very high': 'text-red-800',
  };

  // Define background colors for different severity levels
  const bgColorMap: Record<RockfallPrediction['severityLevel'], string> = {
    'low': 'bg-green-100',
    'moderate': 'bg-yellow-100',
    'high': 'bg-orange-100',
    'very high': 'bg-red-100',
  };

  // Define sizes for the indicator
  const sizeMap = {
    sm: 'h-4 w-full',
    md: 'h-6 w-full',
    lg: 'h-8 w-full',
  };

  // Define label sizes
  const labelSizeMap = {
    sm: 'text-xs',
    md: 'text-sm',
    lg: 'text-base',
  };

  return (
    <div className={`${className}`}>
      {showLabel && (
        <div className={`mb-1 font-medium ${labelSizeMap[size]} ${textColorMap[severity]}`}>
          {severity.charAt(0).toUpperCase() + severity.slice(1)} Severity
        </div>
      )}

      <div className={`rounded-full ${bgColorMap[severity]} ${sizeMap[size]} relative overflow-hidden`}>
        <div 
          className={`absolute left-0 top-0 h-full ${colorMap[severity]}`}
          style={{ 
            width: severity === 'low' ? '25%' : 
                  severity === 'moderate' ? '50%' : 
                  severity === 'high' ? '75%' : '100%' 
          }}
        />
      </div>

      {!showLabel && (
        <div className={`mt-1 text-center ${labelSizeMap[size]} font-medium ${textColorMap[severity]}`}>
          {severity.charAt(0).toUpperCase() + severity.slice(1)}
        </div>
      )}
    </div>
  );
};

export default SeverityIndicator;