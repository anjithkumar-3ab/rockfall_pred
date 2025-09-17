import { useEffect } from 'react';
import { useRockfallForm } from './RockfallFormContext';
import { Input, RangeSlider } from '../../ui/form';
import { Button } from '../../ui/Button';
import { rockfallValidationRules, validateForm } from '../../../utils/validators/formValidators';

export const GeologicalParametersForm = () => {
  const { state, setField, setErrors, nextStep } = useRockfallForm();
  const { formData, errors } = state;

  // Validate on field change
  useEffect(() => {
    const geologicalFields = [
      'slopeAngle',
      'slopeHeight',
      'rockMassRating',
      'discontinuitySpacing',
      'discontinuityOrientation',
      'rockDensity',
    ] as const;

    // Get only validation rules for geological fields
    const geologicalRules = {} as any;
    geologicalFields.forEach(field => {
      geologicalRules[field] = rockfallValidationRules[field];
    });

    // Extract only geological fields from form data
    const geologicalData = {} as any;
    geologicalFields.forEach(field => {
      geologicalData[field] = formData[field];
    });

    // Validate only the geological fields
    const validationErrors = validateForm(geologicalData, geologicalRules);
    setErrors(validationErrors);
  }, [formData.slopeAngle, formData.slopeHeight, formData.rockMassRating, 
      formData.discontinuitySpacing, formData.discontinuityOrientation, formData.rockDensity]);

  // Handle next button click
  const handleNext = () => {
    // Check if there are any errors in geological fields
    const hasErrors = Object.values(errors).some(error => 
      error !== null && error !== undefined);
    
    if (!hasErrors) {
      nextStep();
    }
  };

  return (
    <div className="space-y-6 py-4">
      <h2 className="text-xl font-semibold text-gray-800">Geological Parameters</h2>
      <p className="text-gray-600">
        Enter the geological characteristics of the slope to assess rockfall risk.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <RangeSlider
          label="Slope Angle"
          min={0}
          max={90}
          step={1}
          unit="°"
          value={formData.slopeAngle}
          onChange={(e) => setField('slopeAngle', Number(e.target.value))}
          error={errors.slopeAngle || undefined}
          helpText="The angle of the slope face in degrees"
        />

        <RangeSlider
          label="Slope Height"
          min={0}
          max={500}
          step={1}
          unit="m"
          value={formData.slopeHeight}
          onChange={(e) => setField('slopeHeight', Number(e.target.value))}
          error={errors.slopeHeight || undefined}
          helpText="The height of the slope in meters"
        />

        <RangeSlider
          label="Rock Mass Rating (RMR)"
          min={0}
          max={100}
          step={1}
          value={formData.rockMassRating}
          onChange={(e) => setField('rockMassRating', Number(e.target.value))}
          error={errors.rockMassRating || undefined}
          helpText="The Rock Mass Rating (0-100), higher is better quality"
        />

        <Input
          label="Discontinuity Spacing"
          type="number"
          unit="m"
          value={formData.discontinuitySpacing}
          onChange={(e) => setField('discontinuitySpacing', Number(e.target.value))}
          error={errors.discontinuitySpacing || undefined}
          helpText="Average spacing between rock discontinuities in meters"
          min={0}
          step={0.1}
        />

        <Input
          label="Discontinuity Orientation"
          type="number"
          unit="°"
          value={formData.discontinuityOrientation}
          onChange={(e) => setField('discontinuityOrientation', Number(e.target.value))}
          error={errors.discontinuityOrientation || undefined}
          helpText="Orientation of discontinuities relative to slope face in degrees"
          min={0}
          max={360}
          step={1}
        />

        <Input
          label="Rock Density"
          type="number"
          unit="kg/m³"
          value={formData.rockDensity}
          onChange={(e) => setField('rockDensity', Number(e.target.value))}
          error={errors.rockDensity || undefined}
          helpText="Density of the rock material in kg/m³"
          min={1000}
          max={5000}
          step={10}
        />
      </div>

      <div className="flex justify-end mt-6">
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