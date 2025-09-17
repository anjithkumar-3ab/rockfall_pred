import { Link } from 'react-router-dom';
import { MainLayout } from '../components/layout';
import { Button } from '../components/ui/Button';

export const NotFoundPage = () => {
  return (
    <MainLayout showSidebar={false}>
      <div className="flex flex-col items-center justify-center min-h-[60vh] text-center">
        <h1 className="text-6xl font-bold text-blue-700">404</h1>
        <h2 className="text-3xl font-semibold text-gray-800 mt-4">Page Not Found</h2>
        <p className="text-gray-600 mt-2 max-w-md">
          The page you are looking for doesn't exist or has been moved.
        </p>
        <div className="mt-8">
          <Link to="/">
            <Button variant="primary" size="lg">
              Return to Dashboard
            </Button>
          </Link>
        </div>
      </div>
    </MainLayout>
  );
};

export default NotFoundPage;