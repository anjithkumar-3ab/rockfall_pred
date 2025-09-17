import type { RockfallPrediction } from '../../types/rockfall';

interface WarningStatusBadgeProps {
  status: RockfallPrediction['warningStatus'];
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const WarningStatusBadge = ({
  status,
  size = 'md',
  className = '',
}: WarningStatusBadgeProps) => {
  // Define colors for different warning statuses
  const colorMap: Record<RockfallPrediction['warningStatus'], string> = {
    'safe': 'bg-green-100 text-green-800 border-green-200',
    'watch': 'bg-blue-100 text-blue-800 border-blue-200',
    'warning': 'bg-yellow-100 text-yellow-800 border-yellow-200',
    'danger': 'bg-red-100 text-red-800 border-red-200',
  };

  // Define icons for different warning statuses
  const IconComponent = () => {
    switch (status) {
      case 'safe':
        return (
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'watch':
        return (
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10 12a2 2 0 100-4 2 2 0 000 4z" />
            <path
              fillRule="evenodd"
              d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'warning':
        return (
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'danger':
        return (
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
              clipRule="evenodd"
            />
          </svg>
        );
      default:
        return null;
    }
  };

  // Define sizes
  const sizeClasses = {
    sm: 'text-xs py-0.5 px-2',
    md: 'text-sm py-1 px-3',
    lg: 'text-base py-1.5 px-4',
  };

  return (
    <div
      className={`
        inline-flex items-center border rounded-full 
        font-medium ${colorMap[status]} ${sizeClasses[size]} ${className}
      `}
    >
      <span className="mr-1.5">
        <IconComponent />
      </span>
      <span>
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </span>
    </div>
  );
};

export default WarningStatusBadge;