import { useRef, useEffect, useState, useCallback } from 'react';
import type { RockfallPrediction } from '../../../types/rockfall';
import { TerrainControl } from './TerrainControl';
import { captureCanvasAsImage, addWatermark } from '../../../utils/canvasUtils';

interface DEMVisualizationProps {
  demAnalysis: RockfallPrediction['demAnalysis'];
  className?: string;
  siteInfo?: {
    name: string;
    date?: string;
  };
  allowFullScreen?: boolean;
}

export const DEMVisualization = ({ 
  demAnalysis, 
  className = '',
  siteInfo = { name: 'Terrain Analysis' },
  allowFullScreen = true
}: DEMVisualizationProps) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<HTMLCanvasElement>(null);
  const [isRotating, setIsRotating] = useState(false);
  const [rotationAngle, setRotationAngle] = useState(15);
  const [elevationScale, setElevationScale] = useState(1.0);
  const [tiltAngle, setTiltAngle] = useState(10); // Reduced initial tilt for better visibility
  const [viewMode, setViewMode] = useState<'default' | 'wireframe' | 'heatmap'>('default');
  const [isFullScreen, setIsFullScreen] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  
  // Initial setup
  useEffect(() => {
    if (!isInitialized && demAnalysis) {
      console.log("Initializing 3D visualization with data:", demAnalysis);
      setIsInitialized(true);
    }
  }, [demAnalysis, isInitialized]);

  // Function to toggle rotation animation
  const toggleRotation = () => {
    setIsRotating(!isRotating);
  };
  
  // Function to toggle full screen mode
  const toggleFullScreen = useCallback(() => {
    setIsFullScreen(prev => !prev);
  }, []);

  // Function to capture and download canvas as image
  const captureTerrainImage = useCallback(() => {
    if (chartRef.current) {
      // Add watermark before capturing
      addWatermark(chartRef.current, `${siteInfo.name} - Terrain Analysis`);
      
      // Capture and download
      captureCanvasAsImage(
        chartRef.current, 
        `terrain-visualization-${new Date().toISOString().slice(0, 10)}`,
        'png'
      );
      
      // Redraw the canvas without watermark
      setTimeout(() => {
        // This will trigger a redraw via the useEffect
        setRotationAngle(rotationAngle);
      }, 100);
    }
  }, [chartRef, siteInfo, rotationAngle]);

  // Effect for rotation animation
  useEffect(() => {
    let animationFrame: number;
    
    if (isRotating) {
      const animate = () => {
        setRotationAngle(prev => (prev + 1) % 360);
        animationFrame = requestAnimationFrame(animate);
      };
      animationFrame = requestAnimationFrame(animate);
    }
    
    return () => {
      if (animationFrame) {
        cancelAnimationFrame(animationFrame);
      }
    };
  }, [isRotating]);
  
  // Debug rendering
  useEffect(() => {
    console.log("DEMVisualization rendering with data:", !!demAnalysis);
    console.log("Canvas ref exists:", !!chartRef.current);
  }, [demAnalysis]);

  useEffect(() => {
    console.log("Rendering canvas with data:", demAnalysis);
    
    if (!chartRef.current) {
      console.error("Canvas ref is null");
      return;
    }
    
    if (!demAnalysis) {
      console.error("No DEM analysis data provided");
      return;
    }
    
    // This implementation uses Canvas2D for enhanced 3D-like visualization
    const ctx = chartRef.current.getContext('2d');
    if (!ctx) {
      console.error("Failed to get canvas context");
      return;
    }
    
    console.log("Canvas size:", chartRef.current.width, "x", chartRef.current.height);
    
    // Clear canvas
    ctx.clearRect(0, 0, chartRef.current.width, chartRef.current.height);
    
    // Adjust canvas size if in fullscreen mode
    if (isFullScreen && containerRef.current) {
      const container = containerRef.current;
      chartRef.current.width = container.clientWidth;
      chartRef.current.height = container.clientHeight - 100; // Leave space for controls
      console.log("Adjusted canvas size for fullscreen:", chartRef.current.width, "x", chartRef.current.height);
    }
    
    // Canvas dimensions
    const width = chartRef.current.width;
    const height = chartRef.current.height;
    const padding = 20;
    
    // Draw the background with sky gradient
    const skyGradient = ctx.createLinearGradient(0, 0, 0, height - padding);
    skyGradient.addColorStop(0, '#87CEEB'); // Sky blue
    skyGradient.addColorStop(1, '#E0F7FA'); // Light blue at horizon
    ctx.fillStyle = skyGradient;
    ctx.fillRect(0, 0, width, height - padding);
    
    // Draw the ground
    ctx.fillStyle = '#8B4513'; // Brown for ground
    ctx.fillRect(0, height - padding, width, padding);
    
    // Get slope profile data
    const slopeProfile = demAnalysis.slopeProfile || [];
    const dataPoints = slopeProfile.length;
    
    // If no data points, create some sample data for visualization
    if (dataPoints === 0) {
      console.warn("No slope profile data found, using sample data");
      // Generate mock data based on other metrics
      for (let i = 0; i < 50; i++) {
        const baseHeight = 100;
        const variation = 20 * (demAnalysis.roughnessIndex || 0.5);
        const value = baseHeight + Math.sin(i/5) * variation + Math.random() * variation * 0.5;
        slopeProfile.push(value);
      }
    }
    
    console.log(`Slope profile data: ${slopeProfile.length} points, range: ${Math.min(...slopeProfile)} to ${Math.max(...slopeProfile)}`);
    
    if (dataPoints > 0) {
      const pointSpacing = (width - 2 * padding) / (dataPoints - 1);
      
      // Find min and max values for scaling
      const minVal = Math.min(...slopeProfile);
      const maxVal = Math.max(...slopeProfile);
      const valueRange = Math.max(1, maxVal - minVal); // Prevent division by zero
      
      // Calculate coordinates for the terrain profile
      const terrainPoints = slopeProfile.map((value, index) => {
        const x = padding + index * pointSpacing;
        // Apply elevation scale to enhance/reduce terrain height
        const y = height - padding - ((value - minVal) / valueRange) * (height - 2 * padding) * 0.8 * elevationScale;
        return { x, y };
      });
      
      // Apply tilt angle for perspective (used implicitly in rotation styling)
      
      // Render based on the selected view mode
      if (viewMode === 'wireframe') {
        // Wireframe view - draw lines for elevation contours
        const contourLevels = 15;
        const contourStep = valueRange / contourLevels;
        
        // Draw contour lines
        for (let level = 0; level <= contourLevels; level++) {
          const contourValue = minVal + (level * contourStep);
          
          ctx.beginPath();
          let firstPoint = true;
          
          terrainPoints.forEach((point, i) => {
            const value = slopeProfile[i];
            if (Math.abs(value - contourValue) < contourStep * 0.1) {
              if (firstPoint) {
                ctx.moveTo(point.x, point.y);
                firstPoint = false;
              } else {
                ctx.lineTo(point.x, point.y);
              }
            }
          });
          
          ctx.strokeStyle = 'rgba(0, 100, 200, 0.5)';
          ctx.lineWidth = 1;
          ctx.stroke();
        }
        
        // Draw vertical grid lines
        for (let i = 0; i < dataPoints; i += Math.max(1, Math.floor(dataPoints / 20))) {
          const point = terrainPoints[i];
          ctx.beginPath();
          ctx.moveTo(point.x, point.y);
          ctx.lineTo(point.x, height - padding);
          ctx.strokeStyle = 'rgba(0, 0, 0, 0.2)';
          ctx.lineWidth = 0.5;
          ctx.stroke();
        }
        
        // Draw top terrain line with enhanced width
        ctx.beginPath();
        terrainPoints.forEach((point, index) => {
          if (index === 0) {
            ctx.moveTo(point.x, point.y);
          } else {
            ctx.lineTo(point.x, point.y);
          }
        });
        
        ctx.strokeStyle = '#0066cc';
        ctx.lineWidth = 2;
        ctx.stroke();
      }
      else if (viewMode === 'heatmap') {
        // Heatmap view - color coded by elevation and risk
        
        // Draw base terrain shape
        ctx.beginPath();
        ctx.moveTo(terrainPoints[0].x, terrainPoints[0].y);
        
        terrainPoints.forEach(point => {
          ctx.lineTo(point.x, point.y);
        });
        
        ctx.lineTo(terrainPoints[dataPoints - 1].x, height);
        ctx.lineTo(terrainPoints[0].x, height);
        ctx.closePath();
        
        // Fill with base color
        ctx.fillStyle = '#333';
        ctx.fill();
        
        // Draw heat gradient based on elevation and risk
        for (let i = 0; i < dataPoints - 1; i++) {
          const x1 = terrainPoints[i].x;
          const y1 = terrainPoints[i].y;
          const x2 = terrainPoints[i + 1].x;
          const y2 = terrainPoints[i + 1].y;
          
          // Calculate risk value (normalized 0-1)
          const normalizedValue = (slopeProfile[i] - minVal) / valueRange;
          const riskFactor = Math.min(1, normalizedValue * (1 + (1 - demAnalysis.stabilityScore)));
          
          // Get color based on risk factor
          let color;
          if (riskFactor < 0.33) {
            color = `rgba(0, 200, 0, 0.7)`; // Green for low risk
          } else if (riskFactor < 0.66) {
            color = `rgba(255, 200, 0, 0.7)`; // Yellow for medium risk
          } else {
            color = `rgba(255, 0, 0, 0.7)`; // Red for high risk
          }
          
          // Draw a colored quad from terrain surface to ground
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
          ctx.lineTo(x2, height);
          ctx.lineTo(x1, height);
          ctx.closePath();
          
          ctx.fillStyle = color;
          ctx.fill();
        }
        
        // Draw top terrain line
        ctx.beginPath();
        terrainPoints.forEach((point, index) => {
          if (index === 0) {
            ctx.moveTo(point.x, point.y);
          } else {
            ctx.lineTo(point.x, point.y);
          }
        });
        
        ctx.strokeStyle = 'white';
        ctx.lineWidth = 2;
        ctx.stroke();
      }
      else {
        // Default 3D view
        const layers = 15; // Number of layers for depth effect
        const layerStep = 2; // Pixels between layers
        const depthColorStep = 5; // Color darkness step for each layer
        
        for (let layer = layers; layer >= 0; layer--) {
          // Start a new path for this terrain layer
          ctx.beginPath();
          
          // Calculate vertical offset for this layer (creates the 3D effect)
          const layerOffset = layer * layerStep;
          
          // Move to the first point with depth offset
          ctx.moveTo(terrainPoints[0].x, terrainPoints[0].y + layerOffset);
          
          // Draw the terrain profile with depth
          terrainPoints.forEach((point) => {
            ctx.lineTo(point.x, point.y + layerOffset);
          });
          
          // Complete the terrain shape
          ctx.lineTo(terrainPoints[dataPoints - 1].x, height);
          ctx.lineTo(terrainPoints[0].x, height);
          ctx.closePath();
          
          // Create color for this layer based on depth
          const layerDepth = Math.floor(depthColorStep * layer);
          const r = Math.min(120, 75 - layerDepth);
          const g = Math.min(180, 130 - layerDepth);
          const b = Math.min(90, 50 - layerDepth);
          
          // Fill terrain with gradient
          const terrainGradient = ctx.createLinearGradient(0, 0, width * 0.2, height);
          terrainGradient.addColorStop(0, `rgb(${r}, ${g}, ${b})`);
          terrainGradient.addColorStop(0.7, `rgb(${r*0.8}, ${g*0.8}, ${b*0.8})`);
          terrainGradient.addColorStop(1, `rgb(${r*0.6}, ${g*0.6}, ${b*0.6})`);
          
          ctx.fillStyle = terrainGradient;
          ctx.fill();
          
          // Add subtle border to each layer
          ctx.strokeStyle = `rgba(0, 0, 0, 0.1)`;
          ctx.lineWidth = 0.5;
          ctx.stroke();
        }
      }
      
      // Draw the top terrain line with enhanced width
      ctx.beginPath();
      terrainPoints.forEach((point, index) => {
        if (index === 0) {
          ctx.moveTo(point.x, point.y);
        } else {
          ctx.lineTo(point.x, point.y);
        }
      });
      
      // Highlight the top edge
      ctx.strokeStyle = '#006400'; // Dark green
      ctx.lineWidth = 2;
      ctx.stroke();
      
      // Add elevation markers at key points
      const markerPoints = [0, Math.floor(dataPoints / 2), dataPoints - 1]; // Start, middle, end
      markerPoints.forEach(index => {
        if (index < dataPoints) {
          const point = terrainPoints[index];
          const elevation = slopeProfile[index];
          
          // Draw marker line
          ctx.beginPath();
          ctx.moveTo(point.x, point.y);
          ctx.lineTo(point.x, point.y - 15);
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.7)';
          ctx.lineWidth = 1;
          ctx.stroke();
          
          // Draw elevation value
          ctx.fillStyle = 'white';
          ctx.font = 'bold 10px Arial';
          ctx.textAlign = 'center';
          ctx.fillText(`${elevation.toFixed(0)}m`, point.x, point.y - 20);
        }
      });
    }
    
    // Add shaded areas for risk zones if stability score is low
    if (demAnalysis.stabilityScore < 0.5) {
      const riskZoneX = padding + (width - 2 * padding) * 0.7; // Position at 70% of profile
      
      // Create a risk highlight
      ctx.beginPath();
      ctx.moveTo(riskZoneX, height - padding);
      ctx.lineTo(riskZoneX + 30, height - padding);
      ctx.lineTo(riskZoneX + 15, height - padding - 60);
      ctx.closePath();
      
      // Fill with semi-transparent red
      ctx.fillStyle = 'rgba(255, 0, 0, 0.2)';
      ctx.fill();
      
      // Add warning text
      ctx.fillStyle = 'rgba(255, 0, 0, 0.9)';
      ctx.font = 'bold 10px Arial';
      ctx.textAlign = 'center';
      ctx.fillText('RISK', riskZoneX + 15, height - padding - 30);
    }
    
    // Add compass for orientation
    const compassSize = 30;
    const compassX = width - compassSize - 5;
    const compassY = 5 + compassSize;
    
    // Draw compass circle
    ctx.beginPath();
    ctx.arc(compassX, compassY, compassSize, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.7)';
    ctx.fill();
    ctx.strokeStyle = '#333';
    ctx.lineWidth = 1;
    ctx.stroke();
    
    // Draw compass directions
    const directions = ['N', 'E', 'S', 'W'];
    directions.forEach((dir, i) => {
      const angle = (i * Math.PI / 2);
      const dirX = compassX + Math.sin(angle) * (compassSize - 10);
      const dirY = compassY - Math.cos(angle) * (compassSize - 10);
      
      ctx.fillStyle = dir === 'N' ? 'red' : '#333';
      ctx.font = 'bold 10px Arial';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(dir, dirX, dirY);
    });
    
    // Draw compass needle
    ctx.beginPath();
    ctx.moveTo(compassX, compassY);
    ctx.lineTo(compassX, compassY - compassSize + 5);
    ctx.strokeStyle = 'red';
    ctx.lineWidth = 2;
    ctx.stroke();
    
    ctx.beginPath();
    ctx.moveTo(compassX, compassY);
    ctx.lineTo(compassX, compassY + compassSize - 5);
    ctx.strokeStyle = '#333';
    ctx.lineWidth = 2;
    ctx.stroke();
    
    // Add legend
    ctx.fillStyle = '#1f2937';
    ctx.font = '10px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Terrain Elevation Profile', width / 2, height - 5);
    
  }, [demAnalysis, rotationAngle, elevationScale, viewMode, tiltAngle, isFullScreen]);

  // Ensure we have valid data to display
  if (!demAnalysis) {
    return (
      <div className="bg-white rounded-lg shadow-md overflow-hidden p-6">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">
          3D Terrain Analysis
        </h3>
        <div className="p-12 text-center">
          <svg className="w-16 h-16 text-gray-400 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h3 className="mt-4 text-lg font-medium text-gray-900">No Terrain Data Available</h3>
          <p className="mt-1 text-sm text-gray-500">
            The terrain data is missing or incomplete. Please check the data source or try another analysis.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div 
      ref={containerRef}
      className={`${isFullScreen ? 'fixed inset-0 z-50 bg-gray-900' : 'bg-white rounded-lg shadow-md overflow-hidden'} ${className}`}
    >
      <div className={`${isFullScreen ? 'p-0' : 'p-6'} h-full`}>
        {!isFullScreen && (
          <h3 className="text-xl font-semibold text-gray-800 mb-4">
            3D Terrain Analysis
          </h3>
        )}

        <div className={`${isFullScreen ? '' : 'grid grid-cols-1 md:grid-cols-2 gap-6'}`}>
          {/* Main 3D Profile Visualization */}
          <div className={`flex flex-col ${isFullScreen ? 'h-full' : ''}`}>
            <div className="relative w-full">
              <canvas 
                ref={chartRef} 
                width={isFullScreen ? 800 : 400} 
                height={isFullScreen ? 600 : 300}
                className={`${isFullScreen ? 'w-full h-full' : 'w-full h-auto'} border rounded-lg mb-2 bg-white`}
                style={{ 
                  transform: `rotateY(${rotationAngle}deg) rotateX(${tiltAngle}deg)`,
                  transformStyle: 'preserve-3d',
                  transition: isRotating ? 'none' : 'transform 0.5s ease',
                  display: 'block', // Ensure the canvas is displayed
                  minHeight: '200px' // Ensure minimum height
                }}
              ></canvas>
              
              {/* View Mode Indicator */}
              <div className="absolute top-2 left-2 bg-gray-800 bg-opacity-50 text-white px-2 py-1 rounded text-xs">
                {viewMode === 'default' && 'Standard 3D View'}
                {viewMode === 'wireframe' && 'Wireframe View'}
                {viewMode === 'heatmap' && 'Risk Heatmap View'}
              </div>
              
              {/* Full Screen Exit Button (only shown in full screen) */}
              {isFullScreen && (
                <button 
                  onClick={toggleFullScreen}
                  className="absolute top-2 right-2 p-2 bg-gray-800 bg-opacity-70 text-white rounded-full hover:bg-opacity-100"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              )}
            </div>
            
            {/* Terrain Controls - now with expanded features */}
            <TerrainControl
              rotationAngle={rotationAngle}
              setRotationAngle={setRotationAngle}
              isRotating={isRotating}
              toggleRotation={toggleRotation}
              elevationScale={elevationScale}
              setElevationScale={setElevationScale}
              viewMode={viewMode}
              setViewMode={setViewMode}
              isFullScreen={isFullScreen}
              toggleFullScreen={toggleFullScreen}
              tiltAngle={tiltAngle}
              setTiltAngle={setTiltAngle}
            />
            
            {!isFullScreen && (
              <div className="flex items-center justify-between mt-2">
                <div className="flex items-center space-x-2">
                  <p className="text-sm text-gray-500">Terrain Elevation Profile</p>
                  <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                    3D View
                  </span>
                </div>
                
                <div className="flex items-center space-x-2">
                  {demAnalysis.stabilityScore < 0.5 && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-red-100 text-red-800">
                      Unstable Terrain
                    </span>
                  )}
                  
                  <button 
                    onClick={captureTerrainImage}
                    className="inline-flex items-center px-2 py-1 border border-gray-300 rounded-md text-xs font-medium bg-white hover:bg-gray-50 focus:outline-none focus:ring-1 focus:ring-blue-500"
                  >
                    <svg className="w-4 h-4 mr-1" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M4 5a2 2 0 00-2 2v8a2 2 0 002 2h12a2 2 0 002-2V7a2 2 0 00-2-2h-1.586a1 1 0 01-.707-.293l-1.121-1.121A2 2 0 0011.172 3H8.828a2 2 0 00-1.414.586L6.293 4.707A1 1 0 015.586 5H4zm6 9a3 3 0 100-6 3 3 0 000 6z" clipRule="evenodd" />
                    </svg>
                    Capture Image
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Right Column - DEM Analysis Metrics (hidden in full screen) */}
          {!isFullScreen && (
            <div className="space-y-4">
              <div className="mb-2 pb-2 border-b border-gray-200">
                <h4 className="text-sm font-medium text-gray-700">3D Terrain Metrics</h4>
                <button
                  onClick={toggleFullScreen}
                  className="mt-2 inline-flex items-center px-2 py-1 border border-gray-300 rounded-md text-xs font-medium bg-white hover:bg-gray-50 focus:outline-none focus:ring-1 focus:ring-blue-500"
                >
                  <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5v-4m0 4h-4m4 0l-5-5" />
                  </svg>
                  Full Screen View
                </button>
              </div>
              
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
                  <div className="text-xs text-gray-500 uppercase tracking-wide">Roughness</div>
                  <div className="text-lg font-semibold flex items-center">
                    {demAnalysis.roughnessIndex.toFixed(2)}
                    {demAnalysis.roughnessIndex > 0.7 && (
                      <span className="ml-2 inline-block w-3 h-3 rounded-full bg-red-500" title="High roughness"></span>
                    )}
                  </div>
                </div>
                
                <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
                  <div className="text-xs text-gray-500 uppercase tracking-wide">Volume</div>
                  <div className="text-lg font-semibold">{demAnalysis.volumeEstimate.toFixed(1)} m³</div>
                </div>
              </div>
              
              <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between">
                  <div className="text-xs text-gray-500 uppercase tracking-wide">Elevation Change</div>
                  <span className={`inline-flex items-center px-1.5 py-0.5 rounded-full text-xs font-medium ${
                    Math.abs(demAnalysis.elevationChange) > 2 ? 'bg-amber-100 text-amber-800' : 'bg-green-100 text-green-800'
                  }`}>
                    {Math.abs(demAnalysis.elevationChange) > 2 ? 'Significant' : 'Minimal'}
                  </span>
                </div>
                <div className="text-lg font-semibold flex items-center">
                  {demAnalysis.elevationChange > 0 ? '+' : ''}{demAnalysis.elevationChange.toFixed(2)} m
                  <svg className="w-4 h-4 ml-1" viewBox="0 0 24 24" fill="none" stroke="currentColor" 
                    style={{
                      transform: `rotate(${demAnalysis.elevationChange > 0 ? 180 : 0}deg)`,
                      color: demAnalysis.elevationChange > 0 ? '#ef4444' : '#22c55e'
                    }}
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
                  </svg>
                </div>
              </div>
              
              <div>
                <div className="flex items-center justify-between mb-1">
                  <div className="text-sm font-medium text-gray-700">
                    Terrain Stability
                  </div>
                  <div className="text-sm font-medium">
                    {(demAnalysis.stabilityScore * 100).toFixed(0)}%
                  </div>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2.5 mb-1">
                  <div 
                    className={`h-2.5 rounded-full ${
                      demAnalysis.stabilityScore > 0.66 
                        ? 'bg-green-500' 
                        : demAnalysis.stabilityScore > 0.33 
                        ? 'bg-yellow-500' 
                        : 'bg-red-500'
                    }`}
                    style={{
                      width: `${demAnalysis.stabilityScore * 100}%`,
                      transition: 'width 1s ease-in-out'
                    }}
                  ></div>
                </div>
                <div className="flex justify-between text-xs text-gray-500">
                  <span>Unstable</span>
                  <span>Moderate</span>
                  <span>Stable</span>
                </div>
              </div>
              
              {demAnalysis.stabilityScore < 0.5 && (
                <div className="p-3 rounded-lg bg-red-50 border border-red-200 mt-3">
                  <div className="flex items-center">
                    <svg className="w-5 h-5 text-red-500 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                    <span className="text-sm font-medium text-red-800">Potential Rockfall Risk</span>
                  </div>
                  <p className="text-xs text-red-700 mt-1">
                    This terrain has characteristics associated with instability. Further assessment recommended.
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DEMVisualization;