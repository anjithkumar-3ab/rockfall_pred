/**
 * Utility functions for exporting canvas visualizations
 */

/**
 * Capture a canvas element as an image and download it
 * @param canvas - The canvas element to capture
 * @param filename - The filename for the downloaded image
 * @param format - The image format (default: 'png')
 */
export const captureCanvasAsImage = (
  canvas: HTMLCanvasElement | null, 
  filename: string, 
  format: 'png' | 'jpeg' | 'webp' = 'png'
): void => {
  if (!canvas) {
    console.error('Canvas element is null');
    return;
  }

  // Get the MIME type based on the format
  const mimeType = `image/${format}`;
  
  try {
    // Create the image data URL
    const imageDataURL = canvas.toDataURL(mimeType);
    
    // Create a link element and trigger download
    const link = document.createElement('a');
    link.href = imageDataURL;
    link.download = `${filename}.${format}`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  } catch (error) {
    console.error('Error capturing canvas as image:', error);
  }
};

/**
 * Add a watermark to a canvas
 * @param canvas - The canvas element to add watermark to
 * @param text - The watermark text
 */
export const addWatermark = (canvas: HTMLCanvasElement | null, text: string): void => {
  if (!canvas) return;
  
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  
  // Save current context state
  ctx.save();
  
  // Set watermark style
  ctx.font = '14px Arial';
  ctx.fillStyle = 'rgba(0, 0, 0, 0.3)';
  ctx.textAlign = 'end';
  ctx.textBaseline = 'bottom';
  
  // Position watermark in bottom right corner with padding
  const padding = 10;
  ctx.fillText(text, canvas.width - padding, canvas.height - padding);
  
  // Restore context
  ctx.restore();
};