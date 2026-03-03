import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { MessageSquare, Database, TrendingUp, X, Paperclip } from 'lucide-react';
import { Button } from './ui/button';
import { cn } from '../lib/utils';

const Sidebar = ({ isOpen, onToggle }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    { icon: MessageSquare, label: 'Chat', path: '/', testId: 'nav-chat' },
    { icon: TrendingUp, label: 'Dashboards', path: '/dashboards', testId: 'nav-dashboards' },
    { icon: Database, label: 'Data', path: '/data', testId: 'nav-data' },
    { icon: Paperclip, label: 'Generated', path: '/generated', testId: 'nav-generated' },
  ];

  if (!isOpen) return null;

  return (
    <>
      {/* Overlay for mobile */}
      <div
        className="fixed inset-0 bg-black/50 lg:hidden z-40"
        onClick={onToggle}
      />
      
      {/* Sidebar */}
      <div className="w-64 bg-white border-r border-slate-200 flex flex-col shadow-lg fixed lg:relative h-full z-50">
        {/* Header */}
        <div className="p-6 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-800" style={{fontFamily: 'Space Grotesk, sans-serif'}}>CorpIntel</h2>
            <p className="text-xs text-slate-500">Corporate AI Assistant</p>
          </div>
          <Button
            data-testid="close-sidebar-btn"
            variant="ghost"
            size="icon"
            onClick={onToggle}
            className="lg:hidden"
          >
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4">
          <div className="space-y-2">
            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              
              return (
                <button
                  key={item.path}
                  data-testid={item.testId}
                  onClick={() => {
                    navigate(item.path);
                    if (window.innerWidth < 1024) onToggle();
                  }}
                  className={cn(
                    'w-full flex items-center gap-3 px-4 py-3 rounded-lg font-medium transition-colors',
                    isActive
                      ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white shadow-md'
                      : 'text-slate-600 hover:bg-slate-100'
                  )}
                >
                  <Icon className="h-5 w-5" />
                  {item.label}
                </button>
              );
            })}
          </div>
        </nav>

        {/* Footer */}
        <div className="p-4 border-t border-slate-200">
          <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4">
            <p className="text-xs text-slate-600 mb-1 font-semibold">MVP Demo</p>
            <p className="text-xs text-slate-500">Version 1.0.0</p>
          </div>
        </div>
      </div>
    </>
  );
};

export default Sidebar;
