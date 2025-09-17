import { useState } from 'react';
import { Link } from 'react-router-dom';

interface NavigationItem {
  name: string;
  to: string;
}

interface HeaderProps {
  title?: string;
  navigation?: NavigationItem[];
  className?: string;
}

export const Header = ({ 
  title = 'Rockfall Prediction System',
  navigation = [],
  className = '' 
}: HeaderProps) => {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className={`bg-blue-700 shadow-md ${className}`}>
      <div className="container mx-auto px-4 py-3">
        <div className="flex items-center justify-between">
          {/* Logo/Title */}
          <div className="flex items-center space-x-3">
            <svg 
              className="h-8 w-8 text-white" 
              xmlns="http://www.w3.org/2000/svg" 
              viewBox="0 0 24 24" 
              fill="none" 
              stroke="currentColor" 
              strokeWidth="2" 
              strokeLinecap="round" 
              strokeLinejoin="round"
            >
              <path d="M18 8V6a2 2 0 00-2-2H4a2 2 0 00-2 2v12c0 1.1.9 2 2 2h12a2 2 0 002-2v-2" />
              <path d="M18 8v10M18 8h4" />
              <path d="M15 2v3M9 2v3M3 9h18" />
              <path d="M3 15h18" />
            </svg>
            <h1 className="text-white font-bold text-xl md:text-2xl">
              {title}
            </h1>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:block">
            <ul className="flex space-x-6">
              {navigation.map((item) => (
                <li key={item.name}>
                  <Link
                    to={item.to}
                    className="text-blue-100 hover:text-white transition-colors duration-200 text-sm font-medium"
                  >
                    {item.name}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          {/* Mobile Menu Button */}
          <div className="md:hidden">
            <button
              className="text-white hover:text-blue-200 focus:outline-none"
              onClick={() => setMenuOpen(!menuOpen)}
            >
              <svg
                className="h-6 w-6"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                {menuOpen ? (
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                ) : (
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M4 6h16M4 12h16M4 18h16"
                  />
                )}
              </svg>
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        {menuOpen && (
          <nav className="md:hidden mt-3">
            <ul className="space-y-2 pt-2 border-t border-blue-600">
              {navigation.map((item) => (
                <li key={item.name}>
                  <Link
                    to={item.to}
                    className="block py-2 text-blue-100 hover:text-white transition-colors duration-200 text-sm font-medium"
                    onClick={() => setMenuOpen(false)}
                  >
                    {item.name}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        )}
      </div>
    </header>
  );
};

export default Header;