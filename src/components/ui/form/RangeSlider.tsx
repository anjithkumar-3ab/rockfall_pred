import { forwardRef, useState, useEffect } from 'react';
import type { InputHTMLAttributes } from 'react';

interface RangeSliderProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label: string;
  min: number;
  max: number;
  step?: number;
  error?: string;
  helpText?: string;
  unit?: string;
  showValue?: boolean;
}

export const RangeSlider = forwardRef<HTMLInputElement, RangeSliderProps>(
  ({ 
    label, 
    min, 
    max, 
    step = 1, 
    error, 
    helpText, 
    unit = '', 
    showValue = true,
    value,
    defaultValue,
    className = '', 
    onChange,
    ...props 
  }, ref) => {
    const [displayValue, setDisplayValue] = useState<number>(
      (value !== undefined 
        ? Number(value) 
        : defaultValue !== undefined 
          ? Number(defaultValue) 
          : min) as number
    );
    const inputId = `range-${label.toLowerCase().replace(/\s+/g, '-')}`;

    useEffect(() => {
      if (value !== undefined) {
        setDisplayValue(Number(value));
      }
    }, [value]);

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
      setDisplayValue(Number(e.target.value));
      onChange?.(e);
    };

    // Calculate position of thumb as percentage
    const percentage = ((displayValue - min) / (max - min)) * 100;
    
    return (
      <div className="mb-4">
        <div className="flex justify-between items-center mb-1">
          <label 
            htmlFor={inputId} 
            className="block text-sm font-medium text-gray-700"
          >
            {label}
          </label>
          
          {showValue && (
            <div className="text-sm font-medium text-gray-900">
              {displayValue}{unit}
            </div>
          )}
        </div>
        
        <div className="relative">
          <input
            id={inputId}
            type="range"
            ref={ref}
            min={min}
            max={max}
            step={step}
            onChange={handleChange}
            value={value}
            defaultValue={defaultValue}
            className={`
              w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer
              focus:outline-none focus:ring-2 focus:ring-blue-500
              ${className}
            `}
            style={{
              background: `linear-gradient(to right, #3b82f6 0%, #3b82f6 ${percentage}%, #e5e7eb ${percentage}%, #e5e7eb 100%)`
            }}
            {...props}
          />
        </div>
        
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>{min}{unit}</span>
          <span>{max}{unit}</span>
        </div>
        
        {helpText && !error && (
          <p className="mt-1 text-xs text-gray-500">{helpText}</p>
        )}
        
        {error && (
          <p className="mt-1 text-xs text-red-600">{error}</p>
        )}
      </div>
    );
  }
);

RangeSlider.displayName = 'RangeSlider';