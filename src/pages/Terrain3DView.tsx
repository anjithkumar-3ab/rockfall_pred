import { useState, useEffect, useMemo } from 'react';
import DeckGL from '@deck.gl/react';
import { TerrainLayer } from '@deck.gl/geo-layers';
import { HeatmapLayer } from '@deck.gl/aggregation-layers';
import { Map } from 'react-map-gl/maplibre';
import axios from 'axios';

interface TerrainAnalysisData {
  stats: {
    elevation: { min: number; max: number; mean: number; std: number };
    slope: { min: number; max: number; mean: number; std: number };
    twi: { min: number; max: number; mean: number; std: number };
    spi: { min: number; max: number; mean: number; std: number };
  };
  rasters: {
    elevation: number[][];
    slope: number[][];
    twi: number[][];
    spi: number[][];
  };
  metadata: {
    lat: number;
    lon: number;
    size: number;
    resolution: number;
    width: number;
    height: number;
    subsample: number;
  };
}

// Free terrain tiles
const TERRAIN_IMAGE = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png';
const TERRAIN_MESH = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png';

// Mapbox or Maptiler key can be used for better tiles
const MAP_STYLE = 'https://demotiles.maplibre.org/style.json';

interface Terrain3DViewProps {
  initialLatitude?: number;
  initialLongitude?: number;
  initialZoom?: number;
}

export const Terrain3DView = ({ 
  initialLatitude = 37.7749, 
  initialLongitude = -122.4194,
  initialZoom = 12
}: Terrain3DViewProps) => {
  interface ViewState {
    latitude: number;
    longitude: number;
    zoom: number;
    pitch: number;
    bearing: number;
  }
  
  const [viewState, setViewState] = useState<ViewState>({
    latitude: initialLatitude,
    longitude: initialLongitude,
    zoom: initialZoom,
    pitch: 45,
    bearing: 0
  });
  
  const [terrainData, setTerrainData] = useState<TerrainAnalysisData | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [selectedIndex, setSelectedIndex] = useState<string>('elevation');
  
  const indices = [
    { value: 'elevation', label: 'Elevation' },
    { value: 'slope', label: 'Slope' },
    { value: 'twi', label: 'Topographic Wetness Index' },
    { value: 'spi', label: 'Stream Power Index' }
  ];

  const fetchTerrainData = async () => {
    try {
      setLoading(true);
      const apiUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
      
      const response = await axios.get(`${apiUrl}/terrain/analyze`, {
        params: {
          lat: viewState.latitude,
          lon: viewState.longitude,
          size: 0.1, // Smaller size for better detail
          resolution: 30
        }
      });
      
      if (response.data?.success && response.data?.data) {
        setTerrainData(response.data.data);
      } else {
        console.error('Failed to fetch terrain data:', response.data?.error || 'Unknown error');
      }
    } catch (error) {
      console.error('Error fetching terrain data:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTerrainData();
  }, []);

  // Generate heatmap data from terrain analysis
  const heatmapData = useMemo(() => {
    if (!terrainData) return [];
    
    const { rasters, metadata } = terrainData;
    const selectedRaster = rasters[selectedIndex as keyof typeof rasters];
    
    if (!selectedRaster) return [];
    
    // Calculate coordinates from lat/lon and size
    const points = [];
    const { lat, lon, size } = metadata;
    
    // Calculate step size based on array dimensions
    const latStep = size / selectedRaster.length;
    const lonStep = size / selectedRaster[0].length;
    
    // Calculate start coordinates
    const startLat = lat - size / 2;
    const startLon = lon - size / 2;
    
    // Generate points with coordinates and values
    for (let i = 0; i < selectedRaster.length; i++) {
      for (let j = 0; j < selectedRaster[i].length; j++) {
        const pointLat = startLat + i * latStep;
        const pointLon = startLon + j * lonStep;
        const value = selectedRaster[i][j];
        
        points.push({
          position: [pointLon, pointLat],
          weight: value
        });
      }
    }
    
    return points;
  }, [terrainData, selectedIndex]);

  const layers = [
    // Terrain base layer
    new TerrainLayer({
      id: 'terrain',
      minZoom: 0,
      maxZoom: 23,
      strategy: 'no-overlap',
      elevationDecoder: {
        rScaler: 256,
        gScaler: 1,
        bScaler: 1/256,
        offset: -32768
      },
      elevationData: TERRAIN_MESH,
      texture: TERRAIN_IMAGE,
      wireframe: false,
      color: [255, 255, 255]
    }),
    
    // Risk heatmap overlay
    new HeatmapLayer({
      id: 'heatmap-layer',
      data: heatmapData,
      getPosition: (d: any) => d.position,
      getWeight: (d: any) => d.weight,
      radiusPixels: 50,
      intensity: 1,
      threshold: 0.05
    })
  ];

  return (
    <div className="w-full h-[calc(100vh-64px)]">
      <div className="absolute top-4 left-4 z-10 bg-white bg-opacity-90 p-4 rounded-lg shadow-lg">
        <h2 className="text-lg font-bold mb-2">3D Terrain Analysis</h2>
        
        <div className="mb-4">
          <label className="block text-gray-700 mb-1">Display Index:</label>
          <select
            value={selectedIndex}
            onChange={(e) => setSelectedIndex(e.target.value)}
            className="block w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {indices.map((index) => (
              <option key={index.value} value={index.value}>
                {index.label}
              </option>
            ))}
          </select>
        </div>
        
        {terrainData && (
          <div className="text-sm">
            <p><strong>Location:</strong> {terrainData.metadata.lat.toFixed(4)}, {terrainData.metadata.lon.toFixed(4)}</p>
            <p><strong>Resolution:</strong> {terrainData.metadata.resolution}m</p>
            <p><strong>Size:</strong> {terrainData.metadata.size.toFixed(2)}°</p>
            
            {selectedIndex === 'elevation' && (
              <p><strong>Elevation Range:</strong> {terrainData.stats.elevation.min.toFixed(1)} - {terrainData.stats.elevation.max.toFixed(1)}m</p>
            )}
            
            {selectedIndex === 'slope' && (
              <p><strong>Slope Range:</strong> {terrainData.stats.slope.min.toFixed(1)} - {terrainData.stats.slope.max.toFixed(1)}°</p>
            )}
            
            <button
              onClick={fetchTerrainData}
              disabled={loading}
              className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 w-full"
            >
              {loading ? 'Loading...' : 'Refresh Analysis'}
            </button>
          </div>
        )}
      </div>
      
      <DeckGL
        initialViewState={viewState}
        onViewStateChange={({viewState}: {viewState: ViewState}) => setViewState(viewState)}
        controller={true}
        layers={layers}
      >
        <Map
          mapStyle={MAP_STYLE}
          attributionControl={true}
        />
      </DeckGL>
    </div>
  );
};

export default Terrain3DView;