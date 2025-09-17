import { createBrowserRouter, RouterProvider, Navigate } from 'react-router-dom';
import HomePage from './pages/HomePage';
import InputPage from './pages/InputPage';
import ResultsPage from './pages/ResultsPage';
import TerrainAnalysisPage from './pages/TerrainAnalysisPage';
import HistoricalDataPage from './pages/HistoricalDataPage';
import NotFoundPage from './pages/NotFoundPage';
import LiveSensorsPage from './pages/LiveSensorsPage';
import Terrain3DView from './pages/Terrain3DView';
import './App.css';

const router = createBrowserRouter([
  {
    path: '/',
    element: <HomePage />,
  },
  {
    path: '/input',
    element: <InputPage />,
  },
  {
    path: '/results/:predictionId',
    element: <ResultsPage />,
  },
  {
    path: '/terrain/:predictionId',
    element: <TerrainAnalysisPage />,
  },
  {
    path: '/historical',
    element: <HistoricalDataPage />,
  },
  {
    path: '/live-sensors',
    element: <LiveSensorsPage />,
  },
  {
    path: '/terrain-3d',
    element: <Terrain3DView />,
  },
  {
    path: '/404',
    element: <NotFoundPage />,
  },
  {
    path: '*',
    element: <Navigate to="/404" replace />,
  },
]);

function App() {
  return (
    <RouterProvider router={router} />
  );
}

export default App
