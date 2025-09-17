import apiClient from './client';
import { rockfallService } from './rockfallService';
import { mockRockfallService } from './mockRockfallService';

// Use the mock service when in development mode or no API URL is provided
const IS_MOCK = import.meta.env.VITE_USE_MOCK_API === 'true' || 
  !import.meta.env.VITE_API_BASE_URL;

// Export the appropriate service based on the environment
export const RockfallAPI = IS_MOCK ? mockRockfallService : rockfallService;

export {
  apiClient,
  rockfallService,
  mockRockfallService
};