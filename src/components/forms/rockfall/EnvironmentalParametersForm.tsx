import { useEffect } from 'react';
import { useRockfallForm } from './RockfallFormContext';
import { RangeSlider } from '../../ui/form';
import { Button } from '../../ui/Button';
import { rockfallValidationRules, validateForm } from '../../../utils/validators/formValidators';

export const EnvironmentalParametersForm = () => {
  const { state, setField, setErrors, nextStep, prevStep } = useRockfallForm();
  const { formData, errors } = state;

  // Validate on field change
  useEffect(() => {
    const environmentalFields = [
      'rainfallIntensity',
      'seismicActivity',
      'temperatureVariation',
      'weatheringDegree',
    ] as const;

    // Get only validation rules for environmental fields
    const environmentalRules = {} as any;
    environmentalFields.forEach(field => {
      environmentalRules[field] = rockfallValidationRules[field];
    });

    // Extract only environmental fields from form data
    const environmentalData = {} as any;
    environmentalFields.forEach(field => {
      environmentalData[field] = formData[field];
    });

    // Validate only the environmental fields
    const validationErrors = validateForm(environmentalData, environmentalRules);
    setErrors(validationErrors);
  }, [
    formData.rainfallIntensity, 
    formData.seismicActivity, 
    formData.temperatureVariation, 
    formData.weatheringDegree
  ]);

  // Handle next button click
  const handleNext = () => {
    // Check if there are any errors in environmental fields
    const hasErrors = Object.values(errors).some(
      error => error !== null && error !== undefined
    );
    
    if (!hasErrors) {
      nextStep();
    }
  };

  return (
    <div className="space-y-6 py-4">
      <h2 className="text-xl font-semibold text-gray-800">Environmental Parameters</h2>
      <p className="text-gray-600">
        Environmental conditions can significantly impact rockfall risk.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <RangeSlider
          label="Rainfall Intensity"
          min={0}
          max={200}
          step={1}
          unit="mm/day"
          value={formData.rainfallIntensity}
          onChange={(e) => setField('rainfallIntensity', Number(e.target.value))}
          error={errors.rainfallIntensity || undefined}
          helpText="Recent or forecasted rainfall intensity in mm/day"
        />

        <RangeSlider
          label="Seismic Activity"
          min={0}
          max={1}
          step={0.01}
          unit="g"
          value={formData.seismicActivity}
          onChange={(e) => setField('seismicActivity', Number(e.target.value))}
          error={errors.seismicActivity || undefined}
          helpText="Peak Ground Acceleration (PGA) in g units"
        />

        <RangeSlider
          label="Temperature Variation"
          min={0}
          max={40}
          step={0.5}
          unit="°C"
          value={formData.temperatureVariation}
          onChange={(e) => setField('temperatureVariation', Number(e.target.value))}
          error={errors.temperatureVariation || undefined}
          helpText="Diurnal temperature range in degrees Celsius"
        />

        <RangeSlider
          label="Weathering Degree"
          min={0}
          max={5}
          step={0.5}
          value={formData.weatheringDegree}
          onChange={(e) => setField('weatheringDegree', Number(e.target.value))}
          error={errors.weatheringDegree || undefined}
          helpText="Scale from 0 (fresh) to 5 (completely weathered)"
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