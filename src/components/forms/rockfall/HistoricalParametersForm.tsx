import { useEffect } from 'react';
import { useRockfallForm } from './RockfallFormContext';
import { Input } from '../../ui/form';
import { Button } from '../../ui/Button';
import { rockfallValidationRules, validateForm } from '../../../utils/validators/formValidators';

export const HistoricalParametersForm = () => {
  const { state, setField, setErrors, nextStep, prevStep } = useRockfallForm();
  const { formData, errors } = state;

  // Validate on field change
  useEffect(() => {
    const historicalFields = [
      'previousRockfalls',
      'timeSinceLastEvent',
    ] as const;

    // Get only validation rules for historical fields
    const historicalRules = {} as any;
    historicalFields.forEach(field => {
      historicalRules[field] = rockfallValidationRules[field];
    });

    // Extract only historical fields from form data
    const historicalData = {} as any;
    historicalFields.forEach(field => {
      historicalData[field] = formData[field];
    });

    // Validate only the historical fields
    const validationErrors = validateForm(historicalData, historicalRules);
    setErrors(validationErrors);
  }, [formData.previousRockfalls, formData.timeSinceLastEvent]);

  // Handle next button click
  const handleNext = () => {
    // Check if there are any errors in historical fields
    const hasErrors = Object.values(errors).some(
      error => error !== null && error !== undefined
    );
    
    if (!hasErrors) {
      nextStep();
    }
  };

  return (
    <div className="space-y-6 py-4">
      <h2 className="text-xl font-semibold text-gray-800">Historical Data</h2>
      <p className="text-gray-600">
        Past rockfall events can help predict future occurrences.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Input
          label="Previous Rockfalls"
          type="number"
          value={formData.previousRockfalls}
          onChange={(e) => setField('previousRockfalls', Number(e.target.value))}
          error={errors.previousRockfalls || undefined}
          helpText="Number of documented rockfall events in this area"
          min={0}
          step={1}
        />

        <Input
          label="Time Since Last Event"
          type="number"
          unit="days"
          value={formData.timeSinceLastEvent}
          onChange={(e) => setField('timeSinceLastEvent', Number(e.target.value))}
          error={errors.timeSinceLastEvent || undefined}
          helpText="Days since the last recorded rockfall event"
          min={0}
          step={1}
        />
      </div>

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
          onClick={handleNext}
          className="px-6"
        >
          Next
        </Button>
      </div>
    </div>
  );
};