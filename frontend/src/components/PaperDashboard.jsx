import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

/**
 * Professional Dashboard Component for Publication Screenshots
 * 
 * Designed for MAVROS paper results section - clean, informative, publication-ready
 */
const PaperDashboard = () => {
  const [selectedInstance, setSelectedInstance] = useState('R101');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  // Sample data - replace with actual API call
  const sampleResults = {
    'R101': {
      instance: 'R101',
      customers: 100,
      vehicles: 19,
      vehicles_bks: 19,
      cost: 1650.80,
      cost_bks: 1645.79,
      gap: 0.30,
      runtime: 375.2,
      routes: [
        { id: 1, customers: [37, 65, 23, 67, 43], distance: 178.5, utilization: 95 },
        { id: 2, customers: [81, 35, 71, 86, 61], distance: 185.3, utilization: 98 },
        { id: 3, customers: [46, 17, 73, 28, 56], distance: 192.1, utilization: 92 },
        // ... more routes
      ],
      convergence: [
        { iteration: 0, phase: 'Construction', cost: 2845.3 },
        { iteration: 10, phase: 'Construction', cost: 2450.8 },
        { iteration: 20, phase: 'Construction', cost: 2280.5 },
        { iteration: 30, phase: 'Consolidation', cost: 2100.4 },
        { iteration: 50, phase: 'Consolidation', cost: 1890.6 },
        { iteration: 80, phase: 'Consolidation', cost: 1720.2 },
        { iteration: 100, phase: 'Refinement', cost: 1680.5 },
        { iteration: 120, phase: 'Refinement', cost: 1665.3 },
        { iteration: 150, phase: 'Refinement', cost: 1650.8 },
      ],
      phaseTimings: [
        { phase: 'Phase 1: Construction', time: 45, percentage: 12 },
        { phase: 'Phase 2: Consolidation', time: 180, percentage: 48 },
        { phase: 'Phase 3: Refinement', time: 150, percentage: 40 },
      ],
      timeWindows: {
        tight: 45,
        medium: 32,
        loose: 23,
      }
    },
    'C201': {
      instance: 'C201',
      customers: 100,
      vehicles: 3,
      vehicles_bks: 3,
      cost: 591.56,
      cost_bks: 591.56,
      gap: 0.00,
      runtime: 285.7,
      routes: [
        { id: 1, customers: [32, 14, 56, 78, 91, 43, 67, 25, 88, 52], distance: 197.2, utilization: 100 },
        { id: 2, customers: [71, 29, 85, 41, 63, 19, 94, 37, 82, 50], distance: 198.8, utilization: 100 },
        { id: 3, customers: [12, 65, 48, 73, 26, 59, 81, 34, 96, 45], distance: 195.6, utilization: 98 },
      ],
      convergence: [
        { iteration: 0, phase: 'Construction', cost: 785.2 },
        { iteration: 15, phase: 'Construction', cost: 680.5 },
        { iteration: 30, phase: 'Consolidation', cost: 620.4 },
        { iteration: 60, phase: 'Consolidation', cost: 595.8 },
        { iteration: 90, phase: 'Refinement', cost: 591.8 },
        { iteration: 120, phase: 'Refinement', cost: 591.56 },
      ],
      phaseTimings: [
        { phase: 'Phase 1: Construction', time: 38, percentage: 13 },
        { phase: 'Phase 2: Consolidation', time: 125, percentage: 44 },
        { phase: 'Phase 3: Refinement', time: 123, percentage: 43 },
      ],
      timeWindows: {
        tight: 12,
        medium: 45,
        loose: 43,
      }
    }
  };

  useEffect(() => {
    setResults(sampleResults[selectedInstance]);
  }, [selectedInstance]);

  if (!results) return <div className="loading">Loading...</div>;

  return (
    <div className="paper-dashboard">
      <style>{`
        .paper-dashboard {
          font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          min-height: 100vh;
          padding: 20px;
        }

        .dashboard-container {
          max-width: 1400px;
          margin: 0 auto;
          background: white;
          border-radius: 12px;
          box-shadow: 0 10px 40px rgba(0,0,0,0.2);
          padding: 24px;
        }

        .dashboard-header {
          border-bottom: 3px solid #667eea;
          padding-bottom: 16px;
          margin-bottom: 24px;
        }

        .dashboard-title {
          font-size: 28px;
          font-weight: 700;
          color: #1a202c;
          margin: 0 0 8px 0;
        }

        .dashboard-subtitle {
          font-size: 14px;
          color: #718096;
          margin: 0;
        }

        .instance-selector {
          display: flex;
          gap: 12px;
          align-items: center;
          margin-bottom: 20px;
        }

        .instance-selector label {
          font-weight: 600;
          color: #2d3748;
        }

        .instance-selector select {
          padding: 8px 16px;
          border: 2px solid #e2e8f0;
          border-radius: 6px;
          font-size: 14px;
          cursor: pointer;
          transition: border-color 0.2s;
        }

        .instance-selector select:focus {
          outline: none;
          border-color: #667eea;
        }

        .metrics-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 16px;
          margin-bottom: 24px;
        }

        .metric-card {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          padding: 20px;
          border-radius: 10px;
          box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }

        .metric-card.success {
          background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        }

        .metric-card.warning {
          background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%);
        }

        .metric-card.info {
          background: linear-gradient(135deg, #4299e1 0%, #3182ce 100%);
        }

        .metric-label {
          font-size: 12px;
          text-transform: uppercase;
          letter-spacing: 1px;
          opacity: 0.9;
          margin-bottom: 8px;
        }

        .metric-value {
          font-size: 32px;
          font-weight: 700;
          margin-bottom: 4px;
        }

        .metric-subtext {
          font-size: 13px;
          opacity: 0.85;
        }

        .charts-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 20px;
          margin-bottom: 24px;
        }

        .chart-container {
          background: #f7fafc;
          border-radius: 10px;
          padding: 20px;
          box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }

        .chart-title {
          font-size: 16px;
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 16px;
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .chart-icon {
          width: 20px;
          height: 20px;
          border-radius: 4px;
          background: #667eea;
        }

        .routes-panel {
          background: #f7fafc;
          border-radius: 10px;
          padding: 20px;
          margin-bottom: 20px;
        }

        .routes-header {
          font-size: 18px;
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 16px;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .routes-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
          gap: 12px;
        }

        .route-card {
          background: white;
          border-left: 4px solid #667eea;
          border-radius: 6px;
          padding: 12px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }

        .route-card:nth-child(even) {
          border-left-color: #48bb78;
        }

        .route-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
        }

        .route-id {
          font-weight: 600;
          color: #2d3748;
        }

        .route-distance {
          font-size: 13px;
          color: #718096;
        }

        .route-customers {
          font-size: 13px;
          color: #4a5568;
          margin-bottom: 8px;
        }

        .utilization-bar {
          height: 6px;
          background: #e2e8f0;
          border-radius: 3px;
          overflow: hidden;
          margin-top: 8px;
        }

        .utilization-fill {
          height: 100%;
          background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
          transition: width 0.3s;
        }

        .time-window-stats {
          display: flex;
          gap: 16px;
          padding: 16px;
          background: white;
          border-radius: 8px;
          margin-top: 12px;
        }

        .tw-stat {
          flex: 1;
          text-align: center;
        }

        .tw-stat-label {
          font-size: 12px;
          color: #718096;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }

        .tw-stat-value {
          font-size: 24px;
          font-weight: 700;
          color: #2d3748;
          margin-top: 4px;
        }

        .tw-stat.tight .tw-stat-value { color: #e53e3e; }
        .tw-stat.medium .tw-stat-value { color: #ed8936; }
        .tw-stat.loose .tw-stat-value { color: #48bb78; }

        .convergence-chart-large {
          grid-column: 1 / -1;
        }

        .badge {
          display: inline-block;
          padding: 4px 12px;
          border-radius: 12px;
          font-size: 12px;
          font-weight: 600;
          background: #48bb78;
          color: white;
        }

        .badge.optimal {
          background: #48bb78;
        }

        .badge.near-optimal {
          background: #4299e1;
        }

        .badge.good {
          background: #ed8936;
        }
      `}</style>

      <div className="dashboard-container">
        <div className="dashboard-header">
          <h1 className="dashboard-title">MAVROS Performance Dashboard</h1>
          <p className="dashboard-subtitle">
            Memory-Efficient Time-Aware Vehicle Routing Optimization System
          </p>
        </div>

        <div className="instance-selector">
          <label>Instance:</label>
          <select 
            value={selectedInstance} 
            onChange={(e) => setSelectedInstance(e.target.value)}
          >
            <option value="R101">R101 - Random Tight Windows</option>
            <option value="C201">C201 - Clustered Loose Windows (BKS Match)</option>
          </select>
          <span className={`badge ${results.gap === 0 ? 'optimal' : results.gap < 1 ? 'near-optimal' : 'good'}`}>
            {results.gap === 0 ? 'OPTIMAL' : results.gap < 1 ? 'NEAR-OPTIMAL' : 'COMPETITIVE'}
          </span>
        </div>

        <div className="metrics-grid">
          <div className="metric-card success">
            <div className="metric-label">Optimality Gap</div>
            <div className="metric-value">{results.gap.toFixed(2)}%</div>
            <div className="metric-subtext">
              vs BKS: {results.cost_bks.toFixed(2)}
            </div>
          </div>

          <div className="metric-card info">
            <div className="metric-label">Total Cost</div>
            <div className="metric-value">{results.cost.toFixed(2)}</div>
            <div className="metric-subtext">
              {results.routes.length} vehicles deployed
            </div>
          </div>

          <div className="metric-card warning">
            <div className="metric-label">Runtime</div>
            <div className="metric-value">{Math.floor(results.runtime / 60)}:{(results.runtime % 60).toFixed(0).padStart(2, '0')}</div>
            <div className="metric-subtext">
              {results.runtime.toFixed(1)} seconds total
            </div>
          </div>

          <div className="metric-card">
            <div className="metric-label">Fleet Size</div>
            <div className="metric-value">{results.vehicles}</div>
            <div className="metric-subtext">
              BKS: {results.vehicles_bks} vehicles
              {results.vehicles === results.vehicles_bks ? ' ✓' : ''}
            </div>
          </div>
        </div>

        <div className="charts-grid">
          <div className="chart-container convergence-chart-large">
            <div className="chart-title">
              <div className="chart-icon"></div>
              Three-Phase Convergence Behavior
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={results.convergence}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis 
                  dataKey="iteration" 
                  label={{ value: 'Iteration', position: 'insideBottom', offset: -5 }}
                  stroke="#718096"
                />
                <YAxis 
                  label={{ value: 'Solution Cost', angle: -90, position: 'insideLeft' }}
                  stroke="#718096"
                />
                <Tooltip 
                  contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '6px' }}
                />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="cost" 
                  stroke="#667eea" 
                  strokeWidth={3}
                  dot={{ fill: '#667eea', r: 4 }}
                  name="Solution Cost"
                />
              </LineChart>
            </ResponsiveContainer>
            <div className="time-window-stats">
              <div className="tw-stat tight">
                <div className="tw-stat-label">Tight TW</div>
                <div className="tw-stat-value">{results.timeWindows.tight}</div>
              </div>
              <div className="tw-stat medium">
                <div className="tw-stat-label">Medium TW</div>
                <div className="tw-stat-value">{results.timeWindows.medium}</div>
              </div>
              <div className="tw-stat loose">
                <div className="tw-stat-label">Loose TW</div>
                <div className="tw-stat-value">{results.timeWindows.loose}</div>
              </div>
            </div>
          </div>

          <div className="chart-container">
            <div className="chart-title">
              <div className="chart-icon"></div>
              Phase Runtime Distribution
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={results.phaseTimings} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis type="number" stroke="#718096" />
                <YAxis dataKey="phase" type="category" width={150} stroke="#718096" />
                <Tooltip 
                  contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '6px' }}
                />
                <Bar dataKey="time" fill="#667eea" name="Time (seconds)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="routes-panel">
          <div className="routes-header">
            <span>Generated Routes ({results.routes.length} vehicles)</span>
            <span style={{ fontSize: '14px', color: '#718096' }}>
              Total customers served: {results.customers}
            </span>
          </div>
          <div className="routes-grid">
            {results.routes.map(route => (
              <div key={route.id} className="route-card">
                <div className="route-header">
                  <span className="route-id">Route {route.id}</span>
                  <span className="route-distance">{route.distance.toFixed(1)} km</span>
                </div>
                <div className="route-customers">
                  Customers: {route.customers.join(' → ')}
                </div>
                <div style={{ fontSize: '12px', color: '#718096', marginTop: '4px' }}>
                  Capacity utilization: {route.utilization}%
                </div>
                <div className="utilization-bar">
                  <div 
                    className="utilization-fill" 
                    style={{ width: `${route.utilization}%` }}
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PaperDashboard;
