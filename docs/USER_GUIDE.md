# User Guide: Rockfall Prediction Application

This guide provides detailed instructions on how to use the Rockfall Prediction Application to assess rockfall risks and interpret prediction results.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Creating a New Prediction](#creating-a-new-prediction)
3. [Understanding the Dashboard](#understanding-the-dashboard)
4. [Reviewing Prediction Results](#reviewing-prediction-results)
5. [Analyzing Historical Data](#analyzing-historical-data)
6. [Frequently Asked Questions](#frequently-asked-questions)

## Getting Started

### Accessing the Application

1. Open your web browser and navigate to the application URL
2. The homepage displays the dashboard with the latest prediction (if available)
3. If this is your first time, you'll see a prompt to create a new prediction

### Navigation

The application has several main sections:
- **Dashboard**: Overview of latest prediction and historical data
- **Input**: Form for creating new predictions
- **Results**: Detailed view of prediction results
- **Historical Data**: Analysis of past predictions

Use the navigation menu or the quick action cards on the dashboard to move between sections.

## Creating a New Prediction

Creating a new prediction involves a multi-step process to collect all necessary parameters:

### Step 1: Geological Parameters

Enter the following geological data:
- **Slope Angle**: Measure the angle of the slope face in degrees
- **Slope Height**: Record the vertical height of the slope in meters
- **Rock Mass Rating**: Enter the RMR value (0-100) based on standard assessment
- **Discontinuity Spacing**: Measure average spacing between fractures in meters
- **Discontinuity Orientation**: Record the angle relative to the slope face in degrees
- **Rock Density**: Enter the rock density in kg/m³

Click "Next" to proceed to the next step.

### Step 2: Environmental Parameters

Enter the following environmental data:
- **Rainfall Intensity**: Record recent or forecasted rainfall in mm/day
- **Seismic Activity**: Enter Peak Ground Acceleration (PGA) in g
- **Temperature Variation**: Record daily temperature fluctuation in degrees Celsius
- **Weathering Degree**: Assess the weathering level on a scale from 0-5

Click "Next" to continue.

### Step 3: Historical Parameters

Enter historical data:
- **Previous Rockfalls**: Record the number of previous rockfall events in this location
- **Time Since Last Event**: Enter the number of days since the last recorded event

Click "Next" to proceed.

### Step 4: Human Factors

Indicate any human activities that may affect stability:
- **Blasting Activity**: Check if blasting is conducted nearby
- **Excavation Nearby**: Check if excavation is happening in the vicinity

Click "Next" to review your inputs.

### Step 5: Review and Submit

Review all entered parameters for accuracy. You can navigate back to any section to make corrections.

Click "Submit" to generate the prediction.

## Understanding the Dashboard

The dashboard provides a quick overview of the current risk situation:

### Risk Gauge

The semi-circular gauge displays the probability of rockfall:
- **Green (0-25%)**: Low risk
- **Yellow (25-50%)**: Moderate risk
- **Orange (50-75%)**: High risk
- **Red (75-100%)**: Very high risk

### Key Information Panel

This panel displays critical information:
- **Severity Level**: Overall severity classification
- **Potential Volume**: Estimated rockfall volume in cubic meters
- **Runout Distance**: Expected travel distance in meters
- **Top Recommendation**: The most critical safety recommendation

### Historical Chart

The line chart shows risk probability trends over time, allowing you to identify patterns and changes in risk levels.

## Reviewing Prediction Results

The Results page provides detailed information about a prediction:

### Prediction Overview

This section shows:
- **Date and Time**: When the prediction was generated
- **Overall Risk Status**: Visual indicator of risk level
- **Confidence Level**: How confident the model is in its prediction

### Detailed Parameters

All input parameters are displayed for reference, organized by category.

### Recommendations

A prioritized list of safety recommendations based on the prediction results. These may include:
- Monitoring requirements
- Safety measures
- Operational adjustments
- Emergency procedures

### Parameter Impact Analysis

This section shows how each parameter contributes to the overall risk assessment, helping you understand which factors are most significant.

## Analyzing Historical Data

The Historical Data page allows you to explore past predictions:

### Filtering and Sorting

Use the filter options to:
- Select a date range
- Filter by severity level
- Sort by different parameters

### Trend Analysis

The trend charts help identify:
- Seasonal patterns
- Long-term risk trends
- Correlation between parameters
- Effectiveness of mitigation measures

### Exporting Data

You can export historical data for offline analysis by clicking the "Export" button and selecting your preferred format (CSV, Excel).

## Frequently Asked Questions

### How accurate is the prediction model?

The prediction model has been calibrated using historical data and geological expertise. The confidence level indicator provides an estimate of the prediction reliability.

### How often should I create new predictions?

It's recommended to create new predictions:
- After significant rainfall events
- Following seismic activity
- When conducting operations that may affect slope stability
- At regular intervals (weekly or monthly) for high-risk areas

### What should I do if the prediction shows high risk?

If the prediction indicates high risk:
1. Review the recommended actions
2. Implement appropriate safety measures
3. Consider evacuation if necessary
4. Increase monitoring frequency
5. Consult a geotechnical expert

### Can I compare different scenarios?

Yes, you can create multiple predictions with different parameter values to compare scenarios and understand how changes might affect risk levels.

### How do I interpret the warning status?

The warning status provides a quick assessment of the situation:
- **Safe**: Normal operations can continue
- **Watch**: Increased vigilance is recommended
- **Warning**: Precautionary measures should be implemented
- **Danger**: Immediate safety measures are required

### Is offline access available?

Currently, the application requires internet connection. Future versions will include offline capabilities for field use.