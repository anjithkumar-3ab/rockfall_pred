import { forwardRef } from 'react';
import type { InputHTMLAttributes } from 'react';

interface CheckboxProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label: string;
  error?: string;
  helpText?: string;
}

export const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(
  ({ label, error, helpText, className = '', ...props }, ref) => {
    const inputId = `checkbox-${label.toLowerCase().replace(/\s+/g, '-')}`;
    
    return (
      <div className="mb-4">
        <div className="flex items-start">
          <div className="flex items-center h-5">
            <input
              id={inputId}
              type="checkbox"
              ref={ref}
              className={`
                w-4 h-4 rounded border-gray-300 text-blue-600
                focus:ring-blue-500 focus:outline-none
                ${error ? 'border-red-500' : ''}
                ${className}
              `}
              {...props}
            />
          </div>
          <div className="ml-3 text-sm">
            <label htmlFor={inputId} className="font-medium text-gray-700">
              {label}
            </label>
            
            {helpText && !error && (
              <p className="text-gray-500">{helpText}</p>
            )}
            
            {error && (
              <p className="text-red-600">{error}</p>
            )}
          </div>
        </div>
      </div>
    );
  }
);

Checkbox.displayName = 'Checkbox';