import { RockfallFormProvider, FormStep, useRockfallForm } from './RockfallFormContext';
import { GeologicalParametersForm } from './GeologicalParametersForm';
import { EnvironmentalParametersForm } from './EnvironmentalParametersForm';
import { HistoricalParametersForm } from './HistoricalParametersForm';
import { HumanFactorsForm } from './HumanFactorsForm';
import { ReviewForm } from './ReviewForm';

interface RockfallFormProps {
  className?: string;
}

// Form content wrapper component to solve TypeScript rendering issue
const FormContent = () => {
  // Import FormContext directly in this component
  const { state } = useRockfallForm();
  
  // Render the appropriate form based on the current step
  const renderStepContent = (step: number) => {
    switch (step) {
      case FormStep.GEOLOGICAL:
        return <GeologicalParametersForm />;
      case FormStep.ENVIRONMENTAL:
        return <EnvironmentalParametersForm />;
      case FormStep.HISTORICAL:
        return <HistoricalParametersForm />;
      case FormStep.HUMAN_FACTORS:
        return <HumanFactorsForm />;
      case FormStep.REVIEW:
        return <ReviewForm />;
      default:
        return <GeologicalParametersForm />;
    }
  };
  
  // Define step labels
  const stepLabels = [
    'Geological',
    'Environmental',
    'Historical',
    'Human Factors',
    'Review',
  ];
  
  return (
    <div className="bg-white shadow-md rounded-lg p-6">
      {/* Form progress indicator */}
      <div className="mb-8">
        <div className="flex flex-wrap items-center justify-between">
          <div className="flex flex-wrap items-center">
            {stepLabels.map((label, index) => (
              <div key={label} className="flex items-center mb-2 mr-2">
                <div
                  className={`rounded-full h-8 w-8 flex items-center justify-center border-2 
                    ${
                      state.currentStep === index
                        ? 'bg-blue-600 border-blue-600 text-white'
                        : state.currentStep > index
                        ? 'bg-green-500 border-green-500 text-white'
                        : 'bg-white border-gray-300 text-gray-500'
                    }`}
                >
                  {state.currentStep > index ? (
                    // Checkmark for completed steps
                    <svg
                      className="w-4 h-4"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                        clipRule="evenodd"
                      />
                    </svg>
                  ) : (
                    // Step number for current and future steps
                    <span className="text-sm font-medium">
                      {index + 1}
                    </span>
                  )}
                </div>
                <div className="ml-2 text-sm font-medium text-gray-700">
                  {label}
                </div>
                {index < 4 && (
                  <div
                    className={`hidden md:block w-8 h-0.5 mx-2
                      ${
                        state.currentStep > index
                          ? 'bg-green-500'
                          : 'bg-gray-300'
                      }`}
                  />
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Form content */}
      <div className="bg-white rounded-md border border-gray-200 p-5">
        {renderStepContent(state.currentStep)}
      </div>
      
      {/* Form information */}
      <div className="mt-6 text-sm text-gray-500 bg-gray-50 p-4 rounded-md">
        {state.currentStep === FormStep.GEOLOGICAL && (
          <p>
            <strong>Tip:</strong> Geological parameters are critical for accurate risk assessment. 
            Make sure to provide precise measurements of slope angle and rock properties.
          </p>
        )}
        {state.currentStep === FormStep.ENVIRONMENTAL && (
          <p>
            <strong>Tip:</strong> Environmental factors like rainfall intensity and seismic activity 
            significantly influence rockfall probability. Consider seasonal variations.
          </p>
        )}
        {state.currentStep === FormStep.HISTORICAL && (
          <p>
            <strong>Tip:</strong> Historical rockfall data helps calibrate predictions. 
            If you're unsure about previous events, consider consulting local geological records.
          </p>
        )}
        {state.currentStep === FormStep.HUMAN_FACTORS && (
          <p>
            <strong>Tip:</strong> Human activities like blasting and excavation can trigger rockfalls. 
            Be sure to include any relevant activities in the area.
          </p>
        )}
        {state.currentStep === FormStep.REVIEW && (
          <p>
            <strong>Tip:</strong> Review all parameters carefully before submission. 
            For more accurate results, you can upload an image of the slope area.
          </p>
        )}
      </div>
    </div>
  );
};

export const RockfallForm = ({ className = '' }: RockfallFormProps) => {
  return (
    <RockfallFormProvider>
      <div className={className}>
        <FormContent />
      </div>
    </RockfallFormProvider>
  );
};

export default RockfallForm;