import type { RockfallInputParams } from '../../types/rockfall';

// Define types for validation
type ValidationRule<T> = {
  validate: (value: T) => boolean;
  message: string;
};

type ValidationRules<T> = {
  [K in keyof T]?: ValidationRule<T[K]>[];
};

// Define parameter ranges
const PARAM_RANGES = {
  slopeAngle: { min: 0, max: 90 },
  slopeHeight: { min: 0, max: 1000 },
  rockMassRating: { min: 0, max: 100 },
  discontinuitySpacing: { min: 0, max: 10 },
  discontinuityOrientation: { min: 0, max: 360 },
  rockDensity: { min: 1000, max: 5000 },
  rainfallIntensity: { min: 0, max: 500 },
  seismicActivity: { min: 0, max: 10 },
  temperatureVariation: { min: 0, max: 50 },
  weatheringDegree: { min: 0, max: 5 },
  previousRockfalls: { min: 0, max: 1000 },
  timeSinceLastEvent: { min: 0, max: 10000 },
};

// Required field validation rule
export const required = <T>(fieldName: string): ValidationRule<T> => ({
  validate: (value: T) => {
    if (value === undefined || value === null) return false;
    if (typeof value === 'string') return value.trim() !== '';
    if (typeof value === 'number') return !isNaN(value);
    return true;
  },
  message: `${fieldName} is required`,
});

// Min value validation rule
export const minValue = <T extends number>(fieldName: string, min: number): ValidationRule<T> => ({
  validate: (value: T) => value >= min,
  message: `${fieldName} must be at least ${min}`,
});

// Max value validation rule
export const maxValue = <T extends number>(fieldName: string, max: number): ValidationRule<T> => ({
  validate: (value: T) => value <= max,
  message: `${fieldName} must be at most ${max}`,
});

// Range validation rule
export const inRange = <T extends number>(
  fieldName: string,
  min: number,
  max: number
): ValidationRule<T> => ({
  validate: (value: T) => value >= min && value <= max,
  message: `${fieldName} must be between ${min} and ${max}`,
});

// Boolean validation rule
export const isBoolean = <T extends boolean>(fieldName: string): ValidationRule<T> => ({
  validate: (value: T) => typeof value === 'boolean',
  message: `${fieldName} must be a boolean value`,
});

// Create validation rules for all rockfall input parameters
export const rockfallValidationRules: ValidationRules<RockfallInputParams> = {
  slopeAngle: [
    required('Slope angle'),
    inRange('Slope angle', PARAM_RANGES.slopeAngle.min, PARAM_RANGES.slopeAngle.max),
  ],
  slopeHeight: [
    required('Slope height'),
    inRange('Slope height', PARAM_RANGES.slopeHeight.min, PARAM_RANGES.slopeHeight.max),
  ],
  rockMassRating: [
    required('Rock mass rating'),
    inRange('Rock mass rating', PARAM_RANGES.rockMassRating.min, PARAM_RANGES.rockMassRating.max),
  ],
  discontinuitySpacing: [
    required('Discontinuity spacing'),
    inRange('Discontinuity spacing', PARAM_RANGES.discontinuitySpacing.min, PARAM_RANGES.discontinuitySpacing.max),
  ],
  discontinuityOrientation: [
    required('Discontinuity orientation'),
    inRange('Discontinuity orientation', PARAM_RANGES.discontinuityOrientation.min, PARAM_RANGES.discontinuityOrientation.max),
  ],
  rockDensity: [
    required('Rock density'),
    inRange('Rock density', PARAM_RANGES.rockDensity.min, PARAM_RANGES.rockDensity.max),
  ],
  rainfallIntensity: [
    required('Rainfall intensity'),
    inRange('Rainfall intensity', PARAM_RANGES.rainfallIntensity.min, PARAM_RANGES.rainfallIntensity.max),
  ],
  seismicActivity: [
    required('Seismic activity'),
    inRange('Seismic activity', PARAM_RANGES.seismicActivity.min, PARAM_RANGES.seismicActivity.max),
  ],
  temperatureVariation: [
    required('Temperature variation'),
    inRange('Temperature variation', PARAM_RANGES.temperatureVariation.min, PARAM_RANGES.temperatureVariation.max),
  ],
  weatheringDegree: [
    required('Weathering degree'),
    inRange('Weathering degree', PARAM_RANGES.weatheringDegree.min, PARAM_RANGES.weatheringDegree.max),
  ],
  previousRockfalls: [
    required('Previous rockfalls'),
    inRange('Previous rockfalls', PARAM_RANGES.previousRockfalls.min, PARAM_RANGES.previousRockfalls.max),
  ],
  timeSinceLastEvent: [
    required('Time since last event'),
    inRange('Time since last event', PARAM_RANGES.timeSinceLastEvent.min, PARAM_RANGES.timeSinceLastEvent.max),
  ],
  blastingActivity: [
    required('Blasting activity'),
    isBoolean('Blasting activity'),
  ],
  excavationNearby: [
    required('Excavation nearby'),
    isBoolean('Excavation nearby'),
  ],
};

// Validate a value with given validation rules
export const validateField = <T, K extends keyof T>(
  value: T[K] | undefined, 
  rules?: ValidationRule<T[K]>[]
): string | null => {
  if (!rules) return null;
  
  for (const rule of rules) {
    if (value === undefined || !rule.validate(value as T[K])) {
      return rule.message;
    }
  }
  
  return null;
};

// Validate all fields in a form
export const validateForm = <T extends Record<string, any>>(
  values: Partial<T>,
  rules: ValidationRules<T>
): Record<keyof T, string | null> => {
  const errors: Partial<Record<keyof T, string | null>> = {};
  
  for (const key in rules) {
    if (Object.prototype.hasOwnProperty.call(rules, key)) {
      const fieldRules = rules[key as keyof T];
      const value = values[key as keyof T];
      const error = validateField(value, fieldRules);
      
      if (error) {
        errors[key as keyof T] = error;
      } else {
        errors[key as keyof T] = null;
      }
    }
  }
  
  return errors as Record<keyof T, string | null>;
};