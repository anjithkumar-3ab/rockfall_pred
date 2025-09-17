# Developer Setup Guide: Rockfall Prediction Application

This guide provides instructions for developers to set up and contribute to the Rockfall Prediction Application.

## Prerequisites

Before you begin, ensure you have the following installed:

- Node.js (v18.0 or higher)
- npm or yarn
- Git
- A code editor (VS Code recommended)

## Initial Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/rockfall-prediction.git
   cd rockfall-prediction
   ```

2. Install dependencies:
   ```bash
   npm install
   # or
   yarn
   ```

3. Create a `.env` file in the root directory with the following content:
   ```
   VITE_API_BASE_URL=http://localhost:3000/api
   ```

4. Start the development server:
   ```bash
   npm run dev
   # or
   yarn dev
   ```

5. The application should now be running at [http://localhost:5173](http://localhost:5173)

## Project Configuration

### TypeScript Configuration

The project uses TypeScript with the following configuration files:
- `tsconfig.json`: Base TypeScript configuration
- `tsconfig.app.json`: Application-specific configuration
- `tsconfig.node.json`: Node.js specific configuration

### Vite Configuration

Vite is configured in `vite.config.ts`. The project uses the following plugins:
- `@vitejs/plugin-react`: For React support
- `@tailwindcss/vite`: For Tailwind CSS integration

### ESLint Configuration

ESLint is configured in `eslint.config.js` and provides linting for TypeScript and React.

### Tailwind CSS Configuration

Tailwind CSS is configured in `tailwind.config.js` and `postcss.config.js`.

## Development Workflow

### Directory Structure

Follow the project's directory structure:
- Keep components in their appropriate directories
- Create new components in the relevant category folder
- Place utility functions in the `utils` directory
- Define new types in the `types` directory

### Component Creation

When creating new components:
1. Create a TypeScript file with the component name (e.g., `MyComponent.tsx`)
2. Define props using TypeScript interfaces
3. Implement the component using functional component pattern
4. Export the component as default and named export

Example:
```tsx
interface MyComponentProps {
  title: string;
  onClick?: () => void;
}

export const MyComponent = ({ title, onClick }: MyComponentProps) => {
  return (
    <div className="p-4 bg-white rounded shadow" onClick={onClick}>
      <h2 className="text-lg font-bold">{title}</h2>
    </div>
  );
};

export default MyComponent;
```

### API Integration

When working with API endpoints:
1. Define types in `src/types/api.ts` or `src/types/rockfall.ts`
2. Implement service methods in `src/services/api/rockfallService.ts`
3. Use the service in components via hooks

### Styling Guidelines

The project uses Tailwind CSS for styling:
1. Use Tailwind utility classes directly in components
2. Create component-specific styles in the component file
3. Use consistent color variables and spacing
4. Follow responsive design principles

### Testing

The project uses the following testing approach:
1. Create test files with `.test.tsx` or `.spec.tsx` extension
2. Use Jest and React Testing Library
3. Focus on component behavior rather than implementation details

Example test:
```tsx
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MyComponent } from './MyComponent';

describe('MyComponent', () => {
  it('renders the title', () => {
    render(<MyComponent title="Test Title" />);
    expect(screen.getByText('Test Title')).toBeInTheDocument();
  });
  
  it('calls onClick when clicked', async () => {
    const handleClick = vi.fn();
    render(<MyComponent title="Clickable" onClick={handleClick} />);
    await userEvent.click(screen.getByText('Clickable'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

## Mock Data Development

During development, the application uses mock data provided by `mockRockfallService.ts`.

To modify or extend the mock data:
1. Update the mock generation functions in `src/services/api/mockRockfallService.ts`
2. Adjust the mock algorithm in `mockPrediction()` function
3. Add new mock data types as needed

## Building for Production

To create a production build:

```bash
npm run build
# or
yarn build
```

The build artifacts will be stored in the `dist/` directory.

To preview the production build locally:

```bash
npm run preview
# or
yarn preview
```

## Deployment

### Static Hosting

The application can be deployed to any static hosting service:
1. Build the application
2. Upload the contents of the `dist` directory to your hosting provider
3. Configure environment variables if needed

### Environment Configuration

For different environments, create separate `.env` files:
- `.env.development` for development
- `.env.production` for production
- `.env.staging` for staging

## Troubleshooting

### Common Issues

#### API Connection Problems

If you're having issues connecting to the API:
1. Check that the API server is running
2. Verify the `VITE_API_BASE_URL` environment variable
3. Check for CORS issues in browser developer tools

#### Build Errors

If you encounter build errors:
1. Check for TypeScript errors in your code
2. Verify that all dependencies are installed
3. Clear the node_modules folder and reinstall dependencies

#### React Hook Errors

If you see React hook errors:
1. Ensure hooks are called at the top level of your component
2. Verify that hooks are not called conditionally
3. Check that you're using functional components, not class components

## Contributing

When contributing to the project:
1. Create a feature branch from `main`
2. Make your changes
3. Write or update tests
4. Submit a pull request with a clear description of the changes

## Additional Resources

- [React Documentation](https://react.dev/docs/getting-started)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/intro.html)
- [Vite Documentation](https://vitejs.dev/guide/)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)