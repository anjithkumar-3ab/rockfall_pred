import { forwardRef } from 'react';
import type { ButtonHTMLAttributes } from 'react';

type ButtonVariant = 'primary' | 'secondary' | 'outline' | 'danger' | 'success';
type ButtonSize = 'sm' | 'md' | 'lg';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  isLoading?: boolean;
  fullWidth?: boolean;
  icon?: React.ReactNode;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ 
    children, 
    variant = 'primary', 
    size = 'md', 
    isLoading = false,
    fullWidth = false,
    icon,
    className = '',
    disabled,
    ...props 
  }, ref) => {
    // Define variant styles
    const variantStyles: Record<ButtonVariant, string> = {
      primary: 'bg-blue-600 hover:bg-blue-700 text-white border border-transparent',
      secondary: 'bg-gray-200 hover:bg-gray-300 text-gray-800 border border-transparent',
      outline: 'bg-transparent hover:bg-gray-100 text-gray-700 border border-gray-300',
      danger: 'bg-red-600 hover:bg-red-700 text-white border border-transparent',
      success: 'bg-green-600 hover:bg-green-700 text-white border border-transparent',
    };

    // Define size styles
    const sizeStyles: Record<ButtonSize, string> = {
      sm: 'text-xs py-1 px-2',
      md: 'text-sm py-2 px-4',
      lg: 'text-base py-2 px-6',
    };

    // Full width style
    const widthStyle = fullWidth ? 'w-full' : '';

    return (
      <button
        ref={ref}
        className={`
          font-medium rounded-md focus:outline-none focus:ring-2 focus:ring-offset-2
          focus:ring-blue-500 transition-colors duration-200 ease-in-out
          inline-flex items-center justify-center
          ${disabled || isLoading ? 'opacity-60 cursor-not-allowed' : ''}
          ${variantStyles[variant]}
          ${sizeStyles[size]}
          ${widthStyle}
          ${className}
        `}
        disabled={disabled || isLoading}
        {...props}
      >
        {isLoading && (
          <svg 
            className="animate-spin -ml-1 mr-2 h-4 w-4 text-current" 
            xmlns="http://www.w3.org/2000/svg"
            fill="none" 
            viewBox="0 0 24 24"
          >
            <circle 
              className="opacity-25" 
              cx="12" 
              cy="12" 
              r="10" 
              stroke="currentColor" 
              strokeWidth="4"
            />
            <path 
              className="opacity-75" 
              fill="currentColor" 
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        )}
        {icon && !isLoading && <span className="mr-2">{icon}</span>}
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';