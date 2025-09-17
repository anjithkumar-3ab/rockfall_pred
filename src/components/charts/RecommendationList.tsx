import type { RockfallPrediction } from '../../types/rockfall';

interface RecommendationListProps {
  recommendations: RockfallPrediction['recommendedActions'];
  className?: string;
}

export const RecommendationList = ({
  recommendations,
  className = '',
}: RecommendationListProps) => {
  if (!recommendations || recommendations.length === 0) {
    return (
      <div className={`bg-gray-50 rounded-lg p-4 text-gray-500 ${className}`}>
        No recommendations available.
      </div>
    );
  }

  return (
    <div className={`bg-blue-50 rounded-lg p-4 ${className}`}>
      <h3 className="text-lg font-medium text-blue-800 mb-3">
        Recommended Actions
      </h3>
      <ul className="space-y-2">
        {recommendations.map((recommendation, index) => (
          <li key={index} className="flex">
            <div className="mr-3 mt-1">
              <svg
                className="h-5 w-5 text-blue-600"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                  clipRule="evenodd"
                />
              </svg>
            </div>
            <div className="text-blue-700">
              {recommendation}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default RecommendationList;