/**
 * Utility functions for exporting data in various formats
 */

/**
 * Convert an object to CSV format
 * @param data - The object to convert to CSV
 * @returns - CSV string
 */
export const objectToCSV = (data: Record<string, any>): string => {
  // Get all unique keys from the object (flattened)
  const keys = flattenObjectKeys(data);
  
  // Create the header row
  const header = keys.join(',');
  
  // Create the data row with values
  const values = keys.map(key => {
    const value = getNestedValue(data, key);
    if (value === null || value === undefined) {
      return '';
    }
    // Escape commas and quotes in values
    if (typeof value === 'string') {
      if (value.includes(',') || value.includes('"') || value.includes('\n')) {
        return `"${value.replace(/"/g, '""')}"`;
      }
      return value;
    }
    return String(value);
  });
  
  return `${header}\n${values.join(',')}`;
};

/**
 * Export data as a downloadable file
 * @param data - The data to export
 * @param filename - The name of the file
 * @param type - The mime type of the file
 */
export const exportFile = (data: string, filename: string, type: string): void => {
  const blob = new Blob([data], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};

/**
 * Export data as JSON file
 * @param data - The data to export
 * @param filename - The name of the file without extension
 */
export const exportAsJSON = (data: any, filename: string): void => {
  const jsonString = JSON.stringify(data, null, 2);
  exportFile(jsonString, `${filename}.json`, 'application/json');
};

/**
 * Export data as CSV file
 * @param data - The data to export
 * @param filename - The name of the file without extension
 */
export const exportAsCSV = (data: Record<string, any>, filename: string): void => {
  const csvString = objectToCSV(data);
  exportFile(csvString, `${filename}.csv`, 'text/csv');
};

// Helper functions

/**
 * Flattens object keys for CSV conversion
 * @param obj - The object to flatten
 * @param prefix - Current key prefix
 * @returns - Array of flattened keys
 */
function flattenObjectKeys(obj: Record<string, any>, prefix = ''): string[] {
  let keys: string[] = [];
  
  for (const key in obj) {
    if (Object.prototype.hasOwnProperty.call(obj, key)) {
      const value = obj[key];
      const newKey = prefix ? `${prefix}.${key}` : key;
      
      if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
        // Recursively flatten object properties
        keys = [...keys, ...flattenObjectKeys(value, newKey)];
      } else {
        keys.push(newKey);
      }
    }
  }
  
  return keys;
}

/**
 * Gets a value from a nested object using a dot-notation path
 * @param obj - The object to get the value from
 * @param path - Dot-notation path to the value
 * @returns - The value at the path
 */
function getNestedValue(obj: Record<string, any>, path: string): any {
  const keys = path.split('.');
  return keys.reduce((o, key) => (o && o[key] !== undefined) ? o[key] : null, obj);
}