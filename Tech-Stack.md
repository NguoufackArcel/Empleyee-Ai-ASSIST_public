# Complete tech stack:

## **Programming Language:**
- **JavaScript (ES6+)** with **JSX** syntax for React components

## **Core Framework:**
- **React 19.2.0** - Latest version for building the user interface
- **React Router DOM 7.9.5** - For client-side routing and navigation

## **UI Library & Styling:**
- **TailwindCSS 3.4.18** - Utility-first CSS framework
- **Shadcn UI** - Modern component library built on Radix UI primitives
  - Components used: Accordion, Button, Card, Textarea, Select, etc.
- **Radix UI** - Headless UI primitives for accessibility
- **Lucide React 0.507.0** - Icon library

## **Data Visualization:**
- **Recharts 3.3.0** - For charts (Bar, Pie, Line charts)
- Built-in chart types: BarChart, PieChart, ResponsiveContainer, etc.

## **HTTP Client:**
- **Axios 1.13.1** - For API requests to backend

## **Build Tools:**
- **Create React App (CRA) 5.0.1** - Initial project setup
- **CRACO 7.1.0** - Create React App Configuration Override
- **Webpack 5** (via CRA) - Module bundler
- **Babel** (via CRA) - JavaScript transpiler

## **CSS Processing:**
- **PostCSS 8.5.6** - CSS transformations
- **Autoprefixer 10.4.21** - Vendor prefix automation
- **TailwindCSS Animate 1.0.7** - Animation utilities

## **Package Manager:**
- **Yarn 1.22.22** - Dependency management (not npm)

## **Additional Libraries:**
- **React Hook Form 7.66.0** - Form handling
- **Zod 3.25.76** - Schema validation
- **Sonner 2.0.7** - Toast notifications
- **date-fns 4.1.0** - Date manipulation
- **clsx/tailwind-merge** - Conditional CSS class merging

## **Deployment Platform:**
- **Development**: Supervised by systemd on Linux container
- **Production (Docker)**: 
  - **nginx:alpine** - Web server for serving static files
  - Multi-stage Docker build for optimization

## **Development Server:**
- **React Scripts 5.0.1** - Development server with hot reload
- **Port 3000** (development)
- **Port 80** (production via nginx)

## **File Structure:**
```
frontend/
├── src/
│   ├── pages/           # React pages (ChatPage, DataPage, DashboardsPage)
│   ├── components/      # Reusable components (Sidebar, UI components)
│   ├── App.js          # Main application component
│   ├── App.css         # Global styles
│   └── index.js        # Entry point
├── public/             # Static assets
├── package.json        # Dependencies
└── tailwind.config.js  # Tailwind configuration
```

## **Key Design Patterns:**
- **Functional Components** with Hooks (useState, useEffect, useRef)
- **React Router** for SPA navigation
- **Component-based architecture**
- **CSS-in-JS** via Tailwind utility classes
- **Responsive design** with mobile-first approach

This is a modern, production-ready React stack with excellent performance and developer experience! 🚀