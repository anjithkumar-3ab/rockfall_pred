import React from 'react';

interface TerrainControlProps {
  rotationAngle: number;
  setRotationAngle: (angle: number) => void;
  isRotating: boolean;
  toggleRotation: () => void;
  elevationScale?: number;
  setElevationScale?: (scale: number) => void;
  viewMode?: 'default' | 'wireframe' | 'heatmap';
  setViewMode?: (mode: 'default' | 'wireframe' | 'heatmap') => void;
  isFullScreen?: boolean;
  toggleFullScreen?: () => void;
  tiltAngle?: number;
  setTiltAngle?: (angle: number) => void;
}

export const TerrainControl: React.FC<TerrainControlProps> = ({
  rotationAngle,
  setRotationAngle,
  isRotating,
  toggleRotation,
  elevationScale = 1,
  setElevationScale,
  viewMode = 'default',
  setViewMode,
  isFullScreen = false,
  toggleFullScreen,
  tiltAngle = 30,
  setTiltAngle
}) => {
  const handleRotationChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setRotationAngle(parseInt(e.target.value));
  };

  const handleElevationChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (setElevationScale) {
      setElevationScale(parseFloat(e.target.value));
    }
  };
  
  const handleTiltChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (setTiltAngle) {
      setTiltAngle(parseInt(e.target.value));
    }
  };

  return (
    <div className={`flex flex-col space-y-3 p-3 bg-gray-50 rounded-lg border border-gray-200 ${isFullScreen ? 'absolute bottom-4 left-4 z-10 shadow-lg w-72 bg-white bg-opacity-90' : ''}`}>
      {/* Top controls - view options */}
      <div className="flex items-center justify-between">
        <label className="text-xs font-medium text-gray-700">Terrain Controls</label>
        
        <div className="flex items-center space-x-1">
          {/* View Mode Toggle */}
          {setViewMode && (
            <div className="flex border rounded overflow-hidden">
              <button
                onClick={() => setViewMode('default')}
                className={`px-2 py-1 text-xs ${viewMode === 'default' ? 'bg-blue-500 text-white' : 'bg-white text-gray-700'}`}
                title="Default view"
              >
                3D
              </button>
              <button
                onClick={() => setViewMode('wireframe')}
                className={`px-2 py-1 text-xs ${viewMode === 'wireframe' ? 'bg-blue-500 text-white' : 'bg-white text-gray-700'}`}
                title="Wireframe view"
              >
                Wire
              </button>
              <button
                onClick={() => setViewMode('heatmap')}
                className={`px-2 py-1 text-xs ${viewMode === 'heatmap' ? 'bg-blue-500 text-white' : 'bg-white text-gray-700'}`}
                title="Heatmap view"
              >
                Heat
              </button>
            </div>
          )}
          
          {/* Full Screen Toggle */}
          {toggleFullScreen && (
            <button
              onClick={toggleFullScreen}
              className="p-1 rounded bg-gray-200 hover:bg-gray-300 text-gray-700"
              title={isFullScreen ? "Exit full screen" : "Enter full screen"}
            >
              {isFullScreen ? (
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              ) : (
                <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5v-4m0 4h-4m4 0l-5-5" />
                </svg>
              )}
            </button>
          )}
        </div>
      </div>
      
      {/* Rotation controls */}
      <div>
        <div className="flex items-center justify-between">
          <label className="text-xs text-gray-500">Rotation</label>
          <div className="flex items-center space-x-1">
            <button
              onClick={() => setRotationAngle(Math.max(0, rotationAngle - 15))}
              className="p-1 rounded bg-gray-200 hover:bg-gray-300 text-gray-700"
              title="Rotate left"
            >
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
            </button>
            <button
              onClick={toggleRotation}
              className={`p-1 rounded ${isRotating ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-700'} hover:opacity-90`}
              title={isRotating ? "Stop rotation" : "Auto-rotate"}
            >
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            </button>
            <button
              onClick={() => setRotationAngle(Math.min(359, rotationAngle + 15))}
              className="p-1 rounded bg-gray-200 hover:bg-gray-300 text-gray-700"
              title="Rotate right"
            >
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>
        
        <input
          type="range"
          min="0"
          max="359"
          value={rotationAngle}
          onChange={handleRotationChange}
          className="w-full h-1 bg-gray-200 rounded appearance-none cursor-pointer"
        />
      </div>
      
      {/* Elevation Scale controls */}
      {setElevationScale && (
        <div>
          <div className="flex items-center justify-between">
            <label className="text-xs text-gray-500">Elevation Scale</label>
            <span className="text-xs font-medium text-gray-700">{elevationScale.toFixed(1)}x</span>
          </div>
          
          <input
            type="range"
            min="0.5"
            max="2.5"
            step="0.1"
            value={elevationScale}
            onChange={handleElevationChange}
            className="w-full h-1 bg-gray-200 rounded appearance-none cursor-pointer"
          />
        </div>
      )}
      
      {/* Tilt Angle controls */}
      {setTiltAngle && (
        <div>
          <div className="flex items-center justify-between">
            <label className="text-xs text-gray-500">Viewing Angle</label>
            <span className="text-xs font-medium text-gray-700">{tiltAngle}°</span>
          </div>
          
          <input
            type="range"
            min="0"
            max="90"
            value={tiltAngle}
            onChange={handleTiltChange}
            className="w-full h-1 bg-gray-200 rounded appearance-none cursor-pointer"
          />
        </div>
      )}
      
      {/* Additional controls based on view mode */}
      {viewMode === 'heatmap' && (
        <div className="flex items-center justify-between text-xs text-gray-500 pt-1 border-t border-gray-200">
          <span>Low Risk</span>
          <div className="flex-1 h-2 mx-2 rounded-full bg-gradient-to-r from-green-500 via-yellow-500 to-red-500"></div>
          <span>High Risk</span>
        </div>
      )}
    </div>
  );
};

export default TerrainControl;