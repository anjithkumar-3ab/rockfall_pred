import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';

interface SidebarItem {
  name: string;
  to: string;
  icon?: React.ReactNode;
}

interface SidebarProps {
  items: SidebarItem[];
  className?: string;
}

export const Sidebar = ({ items, className = '' }: SidebarProps) => {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();

  return (
    <aside
      className={`
        bg-gray-800 text-white transition-all duration-300 ease-in-out
        ${collapsed ? 'w-16' : 'w-64'} 
        ${className}
      `}
    >
      <div className="h-full flex flex-col">
        {/* Sidebar Header */}
        <div className="p-4 flex justify-between items-center border-b border-gray-700">
          {!collapsed && (
            <h2 className="text-lg font-semibold">Navigation</h2>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="p-1 rounded-md hover:bg-gray-700 transition-colors duration-200"
          >
            <svg
              className="h-5 w-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              {collapsed ? (
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M13 5l7 7-7 7M5 5l7 7-7 7"
                />
              ) : (
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M11 19l-7-7 7-7m8 14l-7-7 7-7"
                />
              )}
            </svg>
          </button>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 overflow-y-auto py-4">
          <ul className="space-y-2 px-2">
            {items.map((item) => {
              const isActive = location.pathname === item.to;
              return (
                <li key={item.name}>
                  <Link
                    to={item.to}
                    className={`
                      flex items-center p-2 rounded-md transition-colors duration-200
                      ${isActive 
                        ? 'bg-blue-700 text-white' 
                        : 'text-gray-300 hover:bg-gray-700 hover:text-white'}
                    `}
                  >
                    {item.icon && (
                      <div className="mr-3">{item.icon}</div>
                    )}
                    {!collapsed && <span>{item.name}</span>}
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>
      </div>
    </aside>
  );
};

export default Sidebar;