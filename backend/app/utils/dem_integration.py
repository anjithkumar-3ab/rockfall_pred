"""
Digital Elevation Model (DEM) integration and analysis module

This module handles fetching SRTM DEM tiles, processing them to compute terrain indices
such as slope, curvature, Topographic Wetness Index (TWI), and Stream Power Index (SPI).
"""

import os
import logging
import numpy as np
from pathlib import Path
import richdem as rd
from owslib.wmts import WebMapTileService
import pyproj
import rasterio
from rasterio.transform import from_origin
from app.core.config import settings

logger = logging.getLogger(__name__)

class DEMAnalytics:
    """
    Digital Elevation Model (DEM) analytics and processing
    """
    
    def __init__(self):
        """Initialize the DEM analytics module"""
        self.cache_dir = settings.DEM_CACHE_DIR
        self.wmts_url = "https://tiles.maps.eox.at/wmts"
        self.wmts_layer = "terrain-light"  # Example layer, can be adjusted based on available data
        
        # Create cache directory if it doesn't exist
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Initialize WMTS client
        try:
            self.wmts = WebMapTileService(self.wmts_url)
            logger.info(f"WMTS service initialized: {self.wmts_url}")
        except Exception as e:
            logger.error(f"Failed to initialize WMTS service: {str(e)}")
            self.wmts = None
            
    def fetch_dem_tile(self, lat, lon, size=1.0, resolution=30):
        """
        Fetch DEM tile for a given latitude and longitude
        
        Args:
            lat (float): Latitude in degrees
            lon (float): Longitude in degrees
            size (float): Size of the tile in degrees
            resolution (int): Resolution in meters
            
        Returns:
            tuple: (dem_data, geotransform)
        """
        try:
            # Check if tile exists in cache
            cache_file = self.cache_dir / f"dem_{lat:.4f}_{lon:.4f}_{size}_{resolution}.tif"
            if cache_file.exists():
                logger.info(f"Using cached DEM tile: {cache_file}")
                return self._read_dem_from_cache(cache_file)
                
            # Calculate tile parameters
            tile_size_px = int(size * 111320 / resolution)  # 1 degree ≈ 111.32 km at the equator
            
            # Get DEM data from WMTS
            if self.wmts is None:
                logger.error("WMTS service not initialized")
                return None, None
                
            # Define bbox
            min_lon = lon - size/2
            max_lon = lon + size/2
            min_lat = lat - size/2
            max_lat = lat + size/2
            
            # Mock DEM data for development (replace with actual WMTS fetch)
            # In a real implementation, you would call self.wmts.getmap() or similar
            dem_data = self._generate_mock_dem_data(min_lat, min_lon, max_lat, max_lon, 
                                                   tile_size_px, tile_size_px)
            
            # Save to cache
            geotransform = from_origin(min_lon, max_lat, resolution/111320, resolution/111320)
            self._save_dem_to_cache(dem_data, geotransform, cache_file)
            
            return dem_data, geotransform
            
        except Exception as e:
            logger.error(f"Error fetching DEM tile: {str(e)}")
            return None, None
            
    def _generate_mock_dem_data(self, min_lat, min_lon, max_lat, max_lon, width, height):
        """
        Generate mock DEM data for development purposes
        
        Args:
            min_lat, min_lon, max_lat, max_lon: Bounding box coordinates
            width, height: Dimensions of the output array
            
        Returns:
            numpy.ndarray: Mock DEM data
        """
        # Generate a base elevation
        base_elevation = 500 + (min_lat + min_lon) * 10
        
        # Create a grid
        x = np.linspace(0, 1, width)
        y = np.linspace(0, 1, height)
        xx, yy = np.meshgrid(x, y)
        
        # Generate terrain with some hills and valleys
        # Adding several sine waves of different frequencies creates realistic-looking terrain
        dem = base_elevation + \
              100 * np.sin(6 * np.pi * xx) * np.sin(6 * np.pi * yy) + \
              50 * np.sin(12 * np.pi * xx) * np.sin(8 * np.pi * yy) + \
              30 * np.sin(15 * np.pi * xx * yy)
        
        # Add some noise for texture
        noise = np.random.normal(0, 5, (height, width))
        dem += noise
        
        return dem
            
    def _read_dem_from_cache(self, cache_file):
        """
        Read DEM data from cache file
        
        Args:
            cache_file (Path): Path to the cache file
            
        Returns:
            tuple: (dem_data, geotransform)
        """
        with rasterio.open(cache_file) as src:
            dem_data = src.read(1)
            geotransform = src.transform
            return dem_data, geotransform
            
    def _save_dem_to_cache(self, dem_data, geotransform, cache_file):
        """
        Save DEM data to cache file
        
        Args:
            dem_data (numpy.ndarray): DEM data
            geotransform (Affine): Geotransformation
            cache_file (Path): Path to the cache file
        """
        height, width = dem_data.shape
        with rasterio.open(
            cache_file,
            'w',
            driver='GTiff',
            height=height,
            width=width,
            count=1,
            dtype=dem_data.dtype,
            crs='+proj=longlat +ellps=WGS84 +datum=WGS84 +no_defs',
            transform=geotransform,
        ) as dst:
            dst.write(dem_data, 1)
            
    def compute_terrain_indices(self, lat, lon, size=1.0, resolution=30):
        """
        Compute terrain indices for a given area
        
        Args:
            lat (float): Latitude in degrees
            lon (float): Longitude in degrees
            size (float): Size of the area in degrees
            resolution (int): Resolution in meters
            
        Returns:
            dict: Dictionary with terrain indices
        """
        try:
            # Fetch DEM data
            dem_data, geotransform = self.fetch_dem_tile(lat, lon, size, resolution)
            if dem_data is None:
                logger.error("Failed to fetch DEM data")
                return None
                
            # Create RichDEM object
            rdem = rd.rdarray(dem_data, no_data=-9999)
            
            # Calculate slope (in degrees)
            slope = rd.TerrainAttribute(rdem, attrib='slope_degrees')
            
            # Calculate curvature
            curvature = rd.TerrainAttribute(rdem, attrib='curvature')
            
            # Calculate aspect (in degrees)
            aspect = rd.TerrainAttribute(rdem, attrib='aspect')
            
            # Calculate flow accumulation
            flow_dir = rd.FlowDirectionD8(rdem)
            flow_acc = rd.FlowAccumulation(flow_dir, method='D8')
            
            # Calculate TWI (Topographic Wetness Index)
            # TWI = ln(flow_accumulation / tan(slope))
            # Convert slope from degrees to radians and avoid division by zero
            slope_rad = np.radians(slope)
            slope_tan = np.tan(slope_rad)
            slope_tan[slope_tan < 0.001] = 0.001  # Avoid division by zero
            
            # Add 1 to flow_acc to avoid log(0)
            twi = np.log((flow_acc + 1) / slope_tan)
            
            # Calculate SPI (Stream Power Index)
            # SPI = flow_accumulation * tan(slope)
            spi = flow_acc * slope_tan
            
            # Calculate statistics for each index
            stats = {
                "elevation": {
                    "min": float(np.min(dem_data)),
                    "max": float(np.max(dem_data)),
                    "mean": float(np.mean(dem_data)),
                    "std": float(np.std(dem_data))
                },
                "slope": {
                    "min": float(np.min(slope)),
                    "max": float(np.max(slope)),
                    "mean": float(np.mean(slope)),
                    "std": float(np.std(slope))
                },
                "curvature": {
                    "min": float(np.min(curvature)),
                    "max": float(np.max(curvature)),
                    "mean": float(np.mean(curvature)),
                    "std": float(np.std(curvature))
                },
                "twi": {
                    "min": float(np.min(twi)),
                    "max": float(np.max(twi)),
                    "mean": float(np.mean(twi)),
                    "std": float(np.std(twi))
                },
                "spi": {
                    "min": float(np.min(spi)),
                    "max": float(np.max(spi)),
                    "mean": float(np.mean(spi)),
                    "std": float(np.std(spi))
                }
            }
            
            # Store rasters for visualization
            # We need to convert to Python native types for JSON serialization
            # and subsample to reduce data size
            subsample = 10  # Take every 10th point
            rasters = {
                "elevation": dem_data[::subsample, ::subsample].tolist(),
                "slope": slope[::subsample, ::subsample].tolist(),
                "twi": twi[::subsample, ::subsample].tolist(),
                "spi": spi[::subsample, ::subsample].tolist(),
            }
            
            # Combine results
            result = {
                "stats": stats,
                "rasters": rasters,
                "metadata": {
                    "lat": lat,
                    "lon": lon,
                    "size": size,
                    "resolution": resolution,
                    "cellsize": size / dem_data.shape[0],
                    "width": dem_data.shape[1],
                    "height": dem_data.shape[0],
                    "subsample": subsample
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error computing terrain indices: {str(e)}")
            return None

# Initialize the DEM analytics module
dem_analytics = DEMAnalytics()