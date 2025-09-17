import { createContext, useContext, useReducer } from 'react';
import type { ReactNode } from 'react';
import type { RockfallInputParams } from '../../../types/rockfall';

// Form steps
export const FormStep = {
  GEOLOGICAL: 0,
  ENVIRONMENTAL: 1,
  HISTORICAL: 2,
  HUMAN_FACTORS: 3,
  REVIEW: 4
} as const;

export type FormStepType = typeof FormStep[keyof typeof FormStep];

// Form context state
interface FormState {
  currentStep: FormStepType;
  formData: Partial<RockfallInputParams>;
  errors: Partial<Record<keyof RockfallInputParams, string | null>>;
  isSubmitting: boolean;
}

// Form actions
type FormAction =
  | { type: 'SET_FIELD'; field: keyof RockfallInputParams; value: any }
  | { type: 'SET_ERRORS'; errors: Partial<Record<keyof RockfallInputParams, string | null>> }
  | { type: 'NEXT_STEP' }
  | { type: 'PREV_STEP' }
  | { type: 'GO_TO_STEP'; step: FormStepType }
  | { type: 'SET_SUBMITTING'; isSubmitting: boolean }
  | { type: 'RESET_FORM' };

// Default initial state
const initialState: FormState = {
  currentStep: FormStep.GEOLOGICAL,
  formData: {
    // Default values
    slopeAngle: 60,
    slopeHeight: 100,
    rockMassRating: 50,
    discontinuitySpacing: 1,
    discontinuityOrientation: 45,
    rockDensity: 2500,
    rainfallIntensity: 20,
    seismicActivity: 0.2,
    temperatureVariation: 15,
    weatheringDegree: 2,
    previousRockfalls: 0,
    timeSinceLastEvent: 365,
    blastingActivity: false,
    excavationNearby: false,
    imageBase64: '', // Added for YOLO model
  },
  errors: {},
  isSubmitting: false,
};

// Form reducer
const formReducer = (state: FormState, action: FormAction): FormState => {
  switch (action.type) {
    case 'SET_FIELD':
      return {
        ...state,
        formData: {
          ...state.formData,
          [action.field]: action.value,
        },
      };
    case 'SET_ERRORS':
      return {
        ...state,
        errors: action.errors,
      };
    case 'NEXT_STEP':
      return {
        ...state,
        currentStep: Math.min(state.currentStep + 1, FormStep.REVIEW) as FormStepType,
      };
    case 'PREV_STEP':
      return {
        ...state,
        currentStep: Math.max(state.currentStep - 1, FormStep.GEOLOGICAL) as FormStepType,
      };
    case 'GO_TO_STEP':
      return {
        ...state,
        currentStep: action.step,
      };
    case 'SET_SUBMITTING':
      return {
        ...state,
        isSubmitting: action.isSubmitting,
      };
    case 'RESET_FORM':
      return initialState;
    default:
      return state;
  }
};

// Create form context
interface FormContextType {
  state: FormState;
  setField: (field: keyof RockfallInputParams, value: any) => void;
  setErrors: (errors: Partial<Record<keyof RockfallInputParams, string | null>>) => void;
  nextStep: () => void;
  prevStep: () => void;
  goToStep: (step: FormStepType) => void;
  setSubmitting: (isSubmitting: boolean) => void;
  resetForm: () => void;
}

const RockfallFormContext = createContext<FormContextType | null>(null);

// Form provider props
interface RockfallFormProviderProps {
  children: ReactNode;
  initialData?: Partial<RockfallInputParams>;
}

// Form provider component
export const RockfallFormProvider = ({ 
  children, 
  initialData 
}: RockfallFormProviderProps) => {
  const [state, dispatch] = useReducer(
    formReducer, 
    {
      ...initialState,
      formData: { ...initialState.formData, ...initialData }
    }
  );

  const setField = (field: keyof RockfallInputParams, value: any) => {
    dispatch({ type: 'SET_FIELD', field, value });
  };

  const setErrors = (errors: Partial<Record<keyof RockfallInputParams, string | null>>) => {
    dispatch({ type: 'SET_ERRORS', errors });
  };

  const nextStep = () => {
    dispatch({ type: 'NEXT_STEP' });
  };

  const prevStep = () => {
    dispatch({ type: 'PREV_STEP' });
  };

  const goToStep = (step: FormStepType) => {
    dispatch({ type: 'GO_TO_STEP', step });
  };

  const setSubmitting = (isSubmitting: boolean) => {
    dispatch({ type: 'SET_SUBMITTING', isSubmitting });
  };

  const resetForm = () => {
    dispatch({ type: 'RESET_FORM' });
  };

  return (
    <RockfallFormContext.Provider
      value={{
        state,
        setField,
        setErrors,
        nextStep,
        prevStep,
        goToStep,
        setSubmitting,
        resetForm,
      }}
    >
      {children}
    </RockfallFormContext.Provider>
  );
};

// Form context hook
export const useRockfallForm = () => {
  const context = useContext(RockfallFormContext);
  if (!context) {
    throw new Error('useRockfallForm must be used within a RockfallFormProvider');
  }
  return context;
};