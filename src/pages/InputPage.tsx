import { MainLayout } from '../components/layout';
import { PageHeader } from '../components/layout/DashboardLayout';
import { RockfallForm } from '../components/forms/rockfall';

export const InputPage = () => {
  return (
    <MainLayout>
      <PageHeader 
        title="Rockfall Risk Assessment" 
        subtitle="Enter parameters to predict rockfall risk and receive detailed analysis"
      />
      
      <div className="px-4 py-6 bg-blue-50 border border-blue-200 rounded-lg mb-6">
        <h3 className="text-lg font-medium text-blue-800 mb-2">How the prediction works</h3>
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1">
            <div className="flex items-start">
              <div className="bg-blue-100 p-2 rounded-full mr-3">
                <svg className="w-5 h-5 text-blue-700" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path>
                </svg>
              </div>
              <div>
                <h4 className="text-blue-800 font-medium">Advanced ML Models</h4>
                <p className="text-sm text-blue-600">Our system uses XGBoost, Random Forest, SVM, and ensemble models to provide accurate predictions.</p>
              </div>
            </div>
          </div>
          
          <div className="flex-1">
            <div className="flex items-start">
              <div className="bg-blue-100 p-2 rounded-full mr-3">
                <svg className="w-5 h-5 text-blue-700" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"></path>
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z"></path>
                </svg>
              </div>
              <div>
                <h4 className="text-blue-800 font-medium">Computer Vision</h4>
                <p className="text-sm text-blue-600">Upload images for enhanced analysis using our YOLO-based rock detection system.</p>
              </div>
            </div>
          </div>
          
          <div className="flex-1">
            <div className="flex items-start">
              <div className="bg-blue-100 p-2 rounded-full mr-3">
                <svg className="w-5 h-5 text-blue-700" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
                </svg>
              </div>
              <div>
                <h4 className="text-blue-800 font-medium">DEM Integration</h4>
                <p className="text-sm text-blue-600">Advanced terrain analysis for comprehensive rockfall risk assessment.</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <RockfallForm />
      </div>
      
      <div className="mt-8 bg-gray-50 p-6 rounded-lg">
        <h3 className="text-lg font-medium text-gray-800 mb-3">How to use this tool</h3>
        <ol className="list-decimal list-inside space-y-2 text-gray-600 pl-4">
          <li>Fill in the <strong>Geological Parameters</strong> including slope angle, height, and rock properties.</li>
          <li>Enter <strong>Environmental Parameters</strong> such as rainfall and seismic activity.</li>
          <li>Provide <strong>Historical Data</strong> about previous rockfalls in the area.</li>
          <li>Indicate <strong>Human Factors</strong> like blasting or excavation activities.</li>
          <li>Optionally upload an <strong>Image</strong> for enhanced visual analysis.</li>
          <li><strong>Review</strong> all parameters before submitting for prediction.</li>
        </ol>
        <p className="mt-4 text-sm text-gray-500">
          For best results, provide accurate measurements and recent images of the slope area.
          Our ensemble model combines multiple prediction methods to deliver comprehensive risk assessment.
        </p>
      </div>
    </MainLayout>
  );
};

export default InputPage;