import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Database, Download, ChevronDown, ChevronUp, Menu } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '../components/ui/accordion';
import Sidebar from '../components/Sidebar';

const BACKEND_URL = "http://localhost:8001"//process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const DataPage = () => {
  const [departments, setDepartments] = useState([]);
  const [departmentData, setDepartmentData] = useState({});
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    loadDepartments();
  }, []);

  const loadDepartments = async () => {
    try {
      const response = await axios.get(`${API}/departments`);
      setDepartments(response.data.departments);

      // Load data for all departments
      for (const dept of response.data.departments) {
        const dataResponse = await axios.get(`${API}/data/${dept.id}`);
        setDepartmentData(prev => ({
          ...prev,
          [dept.id]: dataResponse.data.data
        }));
      }
    } catch (error) {
      console.error('Failed to load departments:', error);
    }
  };

  const exportToCSV = (deptId, deptName) => {
    const data = departmentData[deptId];
    if (!data || data.length === 0) return;

    // Get headers from first object
    const headers = Object.keys(data[0]);

    // Create CSV content
    let csv = headers.join(',') + '\n';
    data.forEach(row => {
      csv += headers.map(header => {
        const value = row[header];
        // Escape values that contain commas or quotes
        if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
          return `"${value.replace(/"/g, '""')}"`;
        }
        return value;
      }).join(',') + '\n';
    });

    // Download
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${deptName.replace(/\s+/g, '_')}_data.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const renderTable = (data, deptId) => {
    if (!data || data.length === 0) return <p className="text-slate-500">No data available</p>;

    const headers = Object.keys(data[0]);

    return (
      <div className="overflow-x-auto rounded-lg border border-slate-200">
        <table className="w-full" data-testid={`data-table-${deptId}`}>
          <thead className="bg-gradient-to-r from-slate-50 to-slate-100 border-b border-slate-200">
            <tr>
              {headers.map(header => (
                <th
                  key={header}
                  className="px-4 py-3 text-left text-sm font-semibold text-slate-700 capitalize"
                >
                  {header.replace(/_/g, ' ')}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="bg-white">
            {data.map((row, index) => (
              <tr
                key={index}
                data-testid={`table-row-${deptId}-${index}`}
                className="border-b border-slate-100 hover:bg-slate-50 transition-colors"
              >
                {headers.map(header => (
                  <td key={header} className="px-4 py-3 text-sm text-slate-700">
                    {typeof row[header] === 'number' && header.toLowerCase().includes('budget') ||
                      typeof row[header] === 'number' && header.toLowerCase().includes('salary') ||
                      typeof row[header] === 'number' && header.toLowerCase().includes('spent')
                      ? `$${row[header].toLocaleString()}`
                      : row[header]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  return (
    <div className="flex h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <Sidebar isOpen={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />

      <div className="flex-1 overflow-y-auto">
        {/* Header */}
        <div className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between shadow-sm sticky top-0 z-10">
          <div className="flex items-center gap-4">
            {!sidebarOpen && (
              <Button
                data-testid="toggle-sidebar-btn"
                variant="ghost"
                size="icon"
                onClick={() => setSidebarOpen(true)}
              >
                <Menu className="h-5 w-5" />
              </Button>
            )}
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-lg">
                <Database className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Company Data</h1>
                <p className="text-sm text-slate-500">View and export departmental information</p>
              </div>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 max-w-7xl mx-auto">
          <Accordion type="multiple" className="space-y-4">
            {departments.map((dept) => (
              <AccordionItem
                key={dept.id}
                value={dept.id}
                className="border border-slate-200 rounded-xl overflow-hidden bg-white shadow-sm"
                data-testid={`accordion-${dept.id}`}
              >
                <AccordionTrigger className="px-6 py-4 hover:bg-slate-50 transition-colors">
                  <div className="flex items-center justify-between w-full pr-4">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-gradient-to-br from-blue-100 to-indigo-100 rounded-lg">
                        <Database className="h-5 w-5 text-blue-600" />
                      </div>
                      <div className="text-left">
                        <h3 className="text-lg font-semibold text-slate-800">{dept.name}</h3>
                        <p className="text-sm text-slate-500">{dept.count} records</p>
                      </div>
                    </div>
                    <Button
                      data-testid={`export-${dept.id}-btn`}
                      variant="outline"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation();
                        exportToCSV(dept.id, dept.name);
                      }}
                      className="gap-2 mr-2"
                    >
                      <Download className="h-4 w-4" />
                      Export CSV
                    </Button>
                  </div>
                </AccordionTrigger>
                <AccordionContent className="px-6 pb-6">
                  {renderTable(departmentData[dept.id], dept.id)}
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </div>
      </div>
    </div>
  );
};

export default DataPage;
