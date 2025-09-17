import { useEffect } from 'react';
import { useRockfallForm } from './RockfallFormContext';
import { Checkbox } from '../../ui/form';
import { Button } from '../../ui/Button';
import { rockfallValidationRules, validateForm } from '../../../utils/validators/formValidators';

export const HumanFactorsForm = () => {
  const { state, setField, setErrors, nextStep, prevStep } = useRockfallForm();
  const { formData, errors } = state;

  // Validate on field change
  useEffect(() => {
    const humanFactorsFields = [
      'blastingActivity',
      'excavationNearby',
    ] as const;

    // Get only validation rules for human factors fields
    const humanFactorsRules = {} as any;
    humanFactorsFields.forEach(field => {
      humanFactorsRules[field] = rockfallValidationRules[field];
    });

    // Extract only human factors fields from form data
    const humanFactorsData = {} as any;
    humanFactorsFields.forEach(field => {
      humanFactorsData[field] = formData[field];
    });

    // Validate only the human factors fields
    const validationErrors = validateForm(humanFactorsData, humanFactorsRules);
    setErrors(validationErrors);
  }, [formData.blastingActivity, formData.excavationNearby]);

  // Handle next button click
  const handleNext = () => {
    // Check if there are any errors in human factors fields
    const hasErrors = Object.values(errors).some(
      error => error !== null && error !== undefined
    );
    
    if (!hasErrors) {
      nextStep();
    }
  };

  return (
    <div className="space-y-6 py-4">
      <h2 className="text-xl font-semibold text-gray-800">Human Factors</h2>
      <p className="text-gray-600">
        Human activities can influence slope stability and rockfall risk.
      </p>

      <div className="grid grid-cols-1 gap-4">
        <Checkbox
          label="Blasting Activity"
          checked={formData.blastingActivity}
          onChange={(e) => setField('blastingActivity', e.target.checked)}
          error={errors.blastingActivity || undefined}
          helpText="Check if blasting operations are being conducted nearby"
        />

        <Checkbox
          label="Excavation Nearby"
          checked={formData.excavationNearby}
          onChange={(e) => setField('excavationNearby', e.target.checked)}
          error={errors.excavationNearby || undefined}
          helpText="Check if excavation work is happening in the vicinity"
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