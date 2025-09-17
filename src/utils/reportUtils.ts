import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';
import type { RockfallPrediction } from '../types/rockfall';

interface TerrainData {
  id?: string;
  date: string;
  demAnalysis: NonNullable<RockfallPrediction['demAnalysis']>;
  siteInfo?: {
    name: string;
    location: string;
    altitude: number;
    coordinates: [number, number]; // [latitude, longitude]
  };
}

/**
 * Generate a PDF report from terrain analysis data
 * @param terrainData - The terrain data
 * @param canvasElement - Optional canvas element to include as visualization
 * @returns - Promise that resolves when PDF is generated and downloaded
 */
export const generateTerrainReport = async (
  terrainData: TerrainData,
  canvasElement?: HTMLCanvasElement | null
): Promise<void> => {
  const pdf = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4',
  });
  
  // PDF dimensions
  const pageWidth = pdf.internal.pageSize.getWidth();
  const pageHeight = pdf.internal.pageSize.getHeight();
  const margin = 20;
  const contentWidth = pageWidth - 2 * margin;
  
  // Function to add text with proper wrapping
  const addWrappedText = (text: string, x: number, y: number, maxWidth: number, lineHeight: number = 7): number => {
    const lines = pdf.splitTextToSize(text, maxWidth);
    pdf.text(lines, x, y);
    return y + (lines.length * lineHeight);
  };
  
  let yPosition = margin;
  
  // Add logo placeholder (in a real app, replace with actual logo)
  pdf.setDrawColor(200, 200, 200);
  pdf.rect(margin, yPosition, 40, 15);
  pdf.setFontSize(10);
  pdf.setTextColor(150, 150, 150);
  pdf.text('LOGO', margin + 20, yPosition + 10, { align: 'center' });
  
  // Add report title
  yPosition += 25;
  pdf.setFontSize(24);
  pdf.setTextColor(33, 33, 33);
  pdf.text('Terrain Analysis Report', pageWidth / 2, yPosition, { align: 'center' });
  
  // Add report date
  yPosition += 10;
  pdf.setFontSize(12);
  pdf.setTextColor(100, 100, 100);
  pdf.text(
    `Generated on ${new Date().toLocaleDateString()} at ${new Date().toLocaleTimeString()}`,
    pageWidth / 2,
    yPosition,
    { align: 'center' }
  );
  
  // Add horizontal line
  yPosition += 10;
  pdf.setDrawColor(220, 220, 220);
  pdf.line(margin, yPosition, pageWidth - margin, yPosition);
  
  // Add site information section
  yPosition += 15;
  pdf.setFontSize(16);
  pdf.setTextColor(33, 33, 33);
  pdf.text('Site Information', margin, yPosition);
  
  // Add site details
  yPosition += 10;
  pdf.setFontSize(12);
  pdf.setTextColor(80, 80, 80);
  
  const siteInfo = terrainData.siteInfo || {
    name: 'Unknown Site',
    location: 'Unknown Location',
    altitude: 0,
    coordinates: [0, 0],
  };
  
  pdf.text(`Site Name: ${siteInfo.name}`, margin, yPosition);
  yPosition += 7;
  pdf.text(`Location: ${siteInfo.location}`, margin, yPosition);
  yPosition += 7;
  pdf.text(`Altitude: ${siteInfo.altitude} m`, margin, yPosition);
  yPosition += 7;
  pdf.text(
    `Coordinates: ${siteInfo.coordinates[0].toFixed(4)}, ${siteInfo.coordinates[1].toFixed(4)}`,
    margin,
    yPosition
  );
  yPosition += 7;
  pdf.text(`Analysis Date: ${new Date(terrainData.date).toLocaleDateString()}`, margin, yPosition);
  
  // Add terrain analysis section
  yPosition += 15;
  pdf.setFontSize(16);
  pdf.setTextColor(33, 33, 33);
  pdf.text('Terrain Analysis Results', margin, yPosition);
  
  // Add analysis metrics
  yPosition += 10;
  pdf.setFontSize(12);
  pdf.setTextColor(80, 80, 80);
  
  pdf.text(`Stability Score: ${(terrainData.demAnalysis.stabilityScore * 100).toFixed(0)}%`, margin, yPosition);
  yPosition += 7;
  pdf.text(`Roughness Index: ${terrainData.demAnalysis.roughnessIndex.toFixed(2)}`, margin, yPosition);
  yPosition += 7;
  pdf.text(`Elevation Change: ${terrainData.demAnalysis.elevationChange.toFixed(2)} m`, margin, yPosition);
  yPosition += 7;
  pdf.text(`Volume Estimate: ${terrainData.demAnalysis.volumeEstimate.toFixed(1)} m³`, margin, yPosition);
  
  // Add risk assessment
  yPosition += 15;
  pdf.setFontSize(16);
  pdf.setTextColor(33, 33, 33);
  pdf.text('Risk Assessment', margin, yPosition);
  
  // Determine risk level based on stability score
  let riskLevel = 'Low Risk';
  let riskColor = [39, 174, 96]; // Green
  
  if (terrainData.demAnalysis.stabilityScore < 0.33) {
    riskLevel = 'High Risk';
    riskColor = [231, 76, 60]; // Red
  } else if (terrainData.demAnalysis.stabilityScore < 0.66) {
    riskLevel = 'Moderate Risk';
    riskColor = [241, 196, 15]; // Yellow
  }
  
  // Add risk level
  yPosition += 10;
  pdf.setFontSize(14);
  pdf.setTextColor(riskColor[0], riskColor[1], riskColor[2]);
  pdf.text(`${riskLevel}`, margin, yPosition);
  
  // Add risk description
  yPosition += 10;
  pdf.setFontSize(12);
  pdf.setTextColor(80, 80, 80);
  
  let riskDescription = 'The terrain appears stable with minimal risk of rockfall events.';
  
  if (terrainData.demAnalysis.stabilityScore < 0.33) {
    riskDescription = 'The terrain shows significant instability. Immediate action is recommended to mitigate rockfall risks.';
  } else if (terrainData.demAnalysis.stabilityScore < 0.66) {
    riskDescription = 'The terrain shows moderate risk factors. Regular monitoring and preventive measures are recommended.';
  }
  
  yPosition = addWrappedText(riskDescription, margin, yPosition, contentWidth);
  
  // Add terrain visualization if available
  if (canvasElement) {
    try {
      // Add a page break if we're too far down the page
      if (yPosition > pageHeight - 100) {
        pdf.addPage();
        yPosition = margin;
      } else {
        yPosition += 15;
      }
      
      pdf.setFontSize(16);
      pdf.setTextColor(33, 33, 33);
      pdf.text('Terrain Visualization', margin, yPosition);
      yPosition += 10;
      
      // Convert canvas to image
      const canvasImage = await html2canvas(canvasElement);
      const imageData = canvasImage.toDataURL('image/png');
      
      // Calculate dimensions to fit within page
      const imageWidth = Math.min(contentWidth, 160);
      const aspectRatio = canvasElement.height / canvasElement.width;
      const imageHeight = imageWidth * aspectRatio;
      
      // Add the image
      pdf.addImage(imageData, 'PNG', margin, yPosition, imageWidth, imageHeight);
      yPosition += imageHeight + 10;
    } catch (err) {
      console.error('Error adding visualization to PDF:', err);
    }
  }
  
  // Add recommendations section
  if (yPosition > pageHeight - 70) {
    pdf.addPage();
    yPosition = margin;
  } else {
    yPosition += 15;
  }
  
  pdf.setFontSize(16);
  pdf.setTextColor(33, 33, 33);
  pdf.text('Recommendations', margin, yPosition);
  
  yPosition += 10;
  pdf.setFontSize(12);
  pdf.setTextColor(80, 80, 80);
  
  let recommendations = '';
  
  if (terrainData.demAnalysis.stabilityScore < 0.33) {
    recommendations = 
      '1. Immediate installation of rockfall barriers\n' +
      '2. Regular monitoring with geotechnical instrumentation\n' +
      '3. Consider slope reinforcement or rock removal\n' +
      '4. Restrict access to the area until mitigation is complete';
  } else if (terrainData.demAnalysis.stabilityScore < 0.66) {
    recommendations = 
      '1. Implement regular monitoring schedule\n' +
      '2. Install warning signs in the area\n' +
      '3. Develop contingency plans for potential rockfall events\n' +
      '4. Consider preventive maintenance such as rock scaling';
  } else {
    recommendations = 
      '1. Routine inspections during extreme weather events\n' +
      '2. Documentation of any observed changes\n' +
      '3. Maintain vegetation management practices';
  }
  
  yPosition = addWrappedText(recommendations, margin, yPosition, contentWidth, 8);
  
  // Add footer
  const footerY = pageHeight - 10;
  pdf.setFontSize(8);
  pdf.setTextColor(150, 150, 150);
  pdf.text('Generated by Rockfall Prediction System', pageWidth / 2, footerY, { align: 'center' });
  pdf.text(`Page 1 of ${pdf.getNumberOfPages()}`, pageWidth - margin, footerY, { align: 'right' });
  
  // Save the PDF
  pdf.save(`terrain-report-${terrainData.id || new Date().toISOString().slice(0, 10)}.pdf`);
};