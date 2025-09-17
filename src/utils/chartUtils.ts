/**
 * Creates a gradient fill for charts
 */
interface GradientStop {
  offset: number;
  color: string;
}

interface GradientFillOptions {
  colorStops: GradientStop[];
  height: number;
  width?: number;
  isVertical?: boolean;
}

export const createGradientFill = (
  ctx: CanvasRenderingContext2D,
  options: GradientFillOptions
) => {
  const { colorStops, height, width = 0, isVertical = true } = options;
  
  const gradient = isVertical
    ? ctx.createLinearGradient(0, 0, 0, height)
    : ctx.createLinearGradient(0, 0, width || ctx.canvas.width, 0);
  
  colorStops.forEach(stop => {
    gradient.addColorStop(stop.offset, stop.color);
  });
  
  return gradient;
};

/**
 * Helper to create terrain-based color schemes
 */
export const terrainColorSchemes = {
  standard: [
    { offset: 0, color: 'rgba(0, 128, 0, 0.7)' },     // Green (lower)
    { offset: 0.5, color: 'rgba(139, 69, 19, 0.7)' }, // Brown (middle)
    { offset: 1, color: 'rgba(169, 169, 169, 0.7)' }  // Grey (peaks)
  ],
  desert: [
    { offset: 0, color: 'rgba(244, 164, 96, 0.7)' },  // Sandy (lower)
    { offset: 0.5, color: 'rgba(205, 133, 63, 0.7)' }, // Light brown (middle)
    { offset: 1, color: 'rgba(139, 69, 19, 0.7)' }    // Dark brown (peaks)
  ],
  snow: [
    { offset: 0, color: 'rgba(152, 251, 152, 0.7)' }, // Pale green (lower)
    { offset: 0.3, color: 'rgba(220, 220, 220, 0.7)' }, // Light grey (middle)
    { offset: 1, color: 'rgba(255, 250, 250, 0.7)' }  // Snow white (peaks)
  ]
};

/**
 * Formats numeric values for display with appropriate units
 */
export const formatMetricValue = (value: number, unit: string): string => {
  if (value < 0.01 && value > -0.01) return '0 ' + unit;
  
  if (Math.abs(value) >= 1000000) {
    return `${(value / 1000000).toFixed(2)} M${unit}`;
  } else if (Math.abs(value) >= 1000) {
    return `${(value / 1000).toFixed(2)} k${unit}`;
  } else {
    return `${value.toFixed(2)} ${unit}`;
  }
};