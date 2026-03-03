import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, Menu } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import Sidebar from '../components/Sidebar';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';

const BACKEND_URL = "http://localhost:8001"//process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981', '#06b6d4', '#6366f1'];

const DashboardsPage = () => {
  const [departmentData, setDepartmentData] = useState({});
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [selectedDept, setSelectedDept] = useState('all');

  useEffect(() => {
    loadAllData();
  }, []);

  const loadAllData = async () => {
    try {
      const response = await axios.get(`${API}/departments`);
      const depts = response.data.departments;

      for (const dept of depts) {
        const dataResponse = await axios.get(`${API}/data/${dept.id}`);
        setDepartmentData(prev => ({
          ...prev,
          [dept.id]: dataResponse.data.data
        }));
      }
    } catch (error) {
      console.error('Failed to load data:', error);
    }
  };

  // Prepare HR data for charts
  const hrChartData = departmentData.hr ? departmentData.hr.map(emp => ({
    name: emp.name.split(' ')[0],
    salary: emp.salary,
    position: emp.position
  })) : [];

  const hrStatusData = departmentData.hr ? [
    { name: 'Active', value: departmentData.hr.filter(e => e.status === 'Active').length },
    { name: 'On Leave', value: departmentData.hr.filter(e => e.status === 'On Leave').length }
  ] : [];

  // Prepare Finance data for charts
  const financeChartData = departmentData.finance ? departmentData.finance.map(proj => ({
    name: proj.project.split(' ').slice(-1)[0],
    budget: proj.budget,
    spent: proj.spent,
    remaining: proj.budget - proj.spent
  })) : [];

  const financeStatusData = departmentData.finance ? [
    { name: 'On Track', value: departmentData.finance.filter(p => p.status === 'On Track').length },
    { name: 'At Risk', value: departmentData.finance.filter(p => p.status === 'At Risk').length }
  ] : [];

  // Prepare Projects data for charts
  const projectsChartData = departmentData.projects ? departmentData.projects.map(proj => ({
    name: proj.name.split(' ').slice(-1)[0],
    completion: parseInt(proj.status),
    team_size: proj.team_size
  })) : [];

  const projectsPriorityData = departmentData.projects ? [
    { name: 'High', value: departmentData.projects.filter(p => p.priority === 'High').length },
    { name: 'Medium', value: departmentData.projects.filter(p => p.priority === 'Medium').length },
    { name: 'Low', value: departmentData.projects.filter(p => p.priority === 'Low').length }
  ] : [];

  // Knowledge Base data
  const kbCategoryData = departmentData.knowledge_base ?
    Object.entries(
      departmentData.knowledge_base.reduce((acc, doc) => {
        acc[doc.category] = (acc[doc.category] || 0) + doc.views;
        return acc;
      }, {})
    ).map(([name, value]) => ({ name, value }))
    : [];

  // Reports data
  const reportsTypeData = departmentData.reports ?
    Object.entries(
      departmentData.reports.reduce((acc, report) => {
        acc[report.type] = (acc[report.type] || 0) + 1;
        return acc;
      }, {})
    ).map(([name, value]) => ({ name, value }))
    : [];

  const renderCustomLabel = (entry) => {
    return `${entry.name}: ${entry.value}`;
  };

  return (
    <div className="flex h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <Sidebar isOpen={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />

      <div className="flex-1 overflow-y-auto">
        {/* Header */}
        <div className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between shadow-sm sticky top-0 z-10">
          <div className="flex items-center gap-4">
            {!sidebarOpen && (
              <button
                data-testid="toggle-sidebar-btn"
                onClick={() => setSidebarOpen(true)}
                className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
              >
                <Menu className="h-5 w-5" />
              </button>
            )}
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-purple-500 to-pink-600 rounded-lg">
                <TrendingUp className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Data Visualizations</h1>
                <p className="text-sm text-slate-500">Interactive charts and insights</p>
              </div>
            </div>
          </div>
          <Select value={selectedDept} onValueChange={setSelectedDept}>
            <SelectTrigger className="w-[180px]" data-testid="dept-filter-select">
              <SelectValue placeholder="Filter by dept" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Departments</SelectItem>
              <SelectItem value="hr">HR</SelectItem>
              <SelectItem value="finance">Finance</SelectItem>
              <SelectItem value="projects">Projects</SelectItem>
              <SelectItem value="knowledge_base">Knowledge Base</SelectItem>
              <SelectItem value="reports">Reports</SelectItem>
            </SelectContent>
          </Select>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6 max-w-7xl mx-auto">
          {/* HR Section */}
          {(selectedDept === 'all' || selectedDept === 'hr') && departmentData.hr && (
            <div className="space-y-4" data-testid="hr-visualizations">
              <h2 className="text-xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Human Resources</h2>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card className="shadow-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Employee Salaries</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={hrChartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="name" stroke="#64748b" />
                        <YAxis stroke="#64748b" />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                          formatter={(value) => `$${value.toLocaleString()}`}
                        />
                        <Legend />
                        <Bar dataKey="salary" fill="#3b82f6" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>

                <Card className="shadow-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Employee Status Distribution</CardTitle>
                  </CardHeader>
                  <CardContent className="flex justify-center">
                    <ResponsiveContainer width="100%" height={300}>
                      <PieChart>
                        <Pie
                          data={hrStatusData}
                          cx="50%"
                          cy="50%"
                          labelLine={false}
                          label={renderCustomLabel}
                          outerRadius={100}
                          fill="#8884d8"
                          dataKey="value"
                        >
                          {hrStatusData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </div>
            </div>
          )}

          {/* Finance Section */}
          {(selectedDept === 'all' || selectedDept === 'finance') && departmentData.finance && (
            <div className="space-y-4" data-testid="finance-visualizations">
              <h2 className="text-xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Finance</h2>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card className="shadow-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Budget vs Spending</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={financeChartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="name" stroke="#64748b" />
                        <YAxis stroke="#64748b" />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                          formatter={(value) => `$${value.toLocaleString()}`}
                        />
                        <Legend />
                        <Bar dataKey="budget" fill="#10b981" radius={[8, 8, 0, 0]} />
                        <Bar dataKey="spent" fill="#f59e0b" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>

                <Card className="shadow-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Project Status</CardTitle>
                  </CardHeader>
                  <CardContent className="flex justify-center">
                    <ResponsiveContainer width="100%" height={300}>
                      <PieChart>
                        <Pie
                          data={financeStatusData}
                          cx="50%"
                          cy="50%"
                          labelLine={false}
                          label={renderCustomLabel}
                          outerRadius={100}
                          fill="#8884d8"
                          dataKey="value"
                        >
                          {financeStatusData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </div>
            </div>
          )}

          {/* Projects Section */}
          {(selectedDept === 'all' || selectedDept === 'projects') && departmentData.projects && (
            <div className="space-y-4" data-testid="projects-visualizations">
              <h2 className="text-xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Projects</h2>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card className="shadow-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Project Completion Status</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={projectsChartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="name" stroke="#64748b" />
                        <YAxis stroke="#64748b" />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                          formatter={(value, name) => {
                            if (name === 'completion') return `${value}%`;
                            return value;
                          }}
                        />
                        <Legend />
                        <Bar dataKey="completion" fill="#8b5cf6" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>

                <Card className="shadow-md">
                  <CardHeader>
                    <CardTitle className="text-lg">Priority Distribution</CardTitle>
                  </CardHeader>
                  <CardContent className="flex justify-center">
                    <ResponsiveContainer width="100%" height={300}>
                      <PieChart>
                        <Pie
                          data={projectsPriorityData}
                          cx="50%"
                          cy="50%"
                          labelLine={false}
                          label={renderCustomLabel}
                          outerRadius={100}
                          fill="#8884d8"
                          dataKey="value"
                        >
                          {projectsPriorityData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </div>
            </div>
          )}

          {/* Knowledge Base Section */}
          {(selectedDept === 'all' || selectedDept === 'knowledge_base') && departmentData.knowledge_base && (
            <div className="space-y-4" data-testid="kb-visualizations">
              <h2 className="text-xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Knowledge Base</h2>
              <Card className="shadow-md">
                <CardHeader>
                  <CardTitle className="text-lg">Views by Category</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={kbCategoryData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="name" stroke="#64748b" />
                      <YAxis stroke="#64748b" />
                      <Tooltip
                        contentStyle={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px' }}
                      />
                      <Legend />
                      <Bar dataKey="value" fill="#06b6d4" radius={[8, 8, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          )}

          {/* Reports Section */}
          {(selectedDept === 'all' || selectedDept === 'reports') && departmentData.reports && (
            <div className="space-y-4" data-testid="reports-visualizations">
              <h2 className="text-xl font-bold text-slate-800" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Reports</h2>
              <Card className="shadow-md">
                <CardHeader>
                  <CardTitle className="text-lg">Report Types Distribution</CardTitle>
                </CardHeader>
                <CardContent className="flex justify-center">
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={reportsTypeData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={renderCustomLabel}
                        outerRadius={100}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {reportsTypeData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DashboardsPage;
