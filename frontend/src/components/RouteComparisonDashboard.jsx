import React, { useState, useEffect } from 'react';
import { MapPin, TrendingUp, Clock, Truck, Gauge, Route, Map as MapIcon, Zap } from 'lucide-react';

const RouteComparisonDashboard = () => {
  const [selectedInstance, setSelectedInstance] = useState('R101');
  const [selectedComparison, setSelectedComparison] = useState('ortools');
  const [mapLoaded, setMapLoaded] = useState(false);

  // Real-world mapping: Solomon R101 mapped to Chicago Metro Area (flat, grid-based, mostly land)
  // Solomon coordinates (0-100 range) scaled to real lat/lng
  // Chicago chosen for: (1) grid street layout, (2) minimal water interference, (3) flat terrain
  const locationMapping = {
    cityName: "Chicago Metropolitan Area",
    depot: { lat: 41.8781, lng: -87.6298, address: "Distribution Center, Downtown Chicago, IL" },
    // Scale factor: Solomon 0-100 → ~40km radius (Chicago metro coverage)
    scaleLat: 0.0035, // ~0.4km per Solomon unit (smaller to keep routes on land)
    scaleLng: 0.0055, // Adjusted for Chicago's longitude
    baseCustomers: [
      { id: 1, solomonX: 55, solomonY: 60, name: "Customer 1 - Lincoln Park", tw: "[8:00-9:30]" },
      { id: 2, solomonX: 55, solomonY: 65, name: "Customer 2 - Lakeview", tw: "[8:00-9:30]" },
      { id: 3, solomonX: 52, solomonY: 58, name: "Customer 3 - Wicker Park", tw: "[8:00-9:30]" },
      { id: 4, solomonX: 52, solomonY: 62, name: "Customer 4 - Bucktown", tw: "[8:00-9:30]" },
      { id: 5, solomonX: 50, solomonY: 60, name: "Customer 5 - Logan Square", tw: "[8:00-9:30]" },
      { id: 6, solomonX: 48, solomonY: 65, name: "Customer 6 - Avondale", tw: "[8:00-9:30]" },
      { id: 7, solomonX: 48, solomonY: 58, name: "Customer 7 - Humboldt Park", tw: "[8:00-9:30]" },
      { id: 8, solomonX: 45, solomonY: 62, name: "Customer 8 - West Town", tw: "[8:00-9:30]" },
      { id: 9, solomonX: 45, solomonY: 68, name: "Customer 9 - Irving Park", tw: "[9:00-10:30]" },
      { id: 10, solomonX: 42, solomonY: 60, name: "Customer 10 - Oak Park", tw: "[9:00-10:30]" },
      { id: 11, solomonX: 42, solomonY: 70, name: "Customer 11 - Portage Park", tw: "[9:00-10:30]" },
      { id: 12, solomonX: 60, solomonY: 55, name: "Customer 12 - Hyde Park", tw: "[9:00-10:30]" },
      { id: 13, solomonX: 62, solomonY: 50, name: "Customer 13 - Woodlawn", tw: "[10:00-11:30]" },
      { id: 14, solomonX: 58, solomonY: 48, name: "Customer 14 - South Shore", tw: "[10:00-11:30]" },
      { id: 15, solomonX: 55, solomonY: 45, name: "Customer 15 - Chatham", tw: "[10:00-11:30]" },
      { id: 16, solomonX: 52, solomonY: 42, name: "Customer 16 - Roseland", tw: "[11:00-12:30]" },
      { id: 17, solomonX: 48, solomonY: 40, name: "Customer 17 - West Pullman", tw: "[11:00-12:30]" },
      { id: 18, solomonX: 45, solomonY: 38, name: "Customer 18 - Morgan Park", tw: "[11:00-12:30]" },
      { id: 19, solomonX: 42, solomonY: 40, name: "Customer 19 - Beverly", tw: "[12:00-13:30]" },
      { id: 20, solomonX: 38, solomonY: 50, name: "Customer 20 - Cicero", tw: "[12:00-13:30]" },
      { id: 21, solomonX: 35, solomonY: 52, name: "Customer 21 - Berwyn", tw: "[13:00-14:30]" },
      { id: 22, solomonX: 62, solomonY: 65, name: "Customer 22 - Evanston", tw: "[13:00-14:30]" },
      { id: 23, solomonX: 65, solomonY: 68, name: "Customer 23 - Wilmette", tw: "[13:00-14:30]" },
      { id: 24, solomonX: 68, solomonY: 70, name: "Customer 24 - Skokie", tw: "[14:00-15:30]" },
      { id: 25, solomonX: 58, solomonY: 72, name: "Customer 25 - Lincolnwood", tw: "[14:00-15:30]" },
    ]
  };

  // MAVROS solution for R101 (example with real route structure)
  const mavrosSolution = {
    instance: "R101",
    vehicles: 19,
    totalDistance: 1650.8,
    totalCost: 1650.8,
    runtime: 387.2,
    gap: 0.0,
    routes: [
      { id: 1, customers: [1, 3, 5, 7, 9], distance: 145.2, load: 85, duration: 3.2, color: '#3B82F6' },
      { id: 2, customers: [2, 4, 6, 8], distance: 132.5, load: 78, duration: 2.9, color: '#10B981' },
      { id: 3, customers: [10, 11, 12, 13], distance: 198.4, load: 92, duration: 4.1, color: '#F59E0B' },
      { id: 4, customers: [14, 15, 16], distance: 156.7, load: 81, duration: 3.5, color: '#EF4444' },
      { id: 5, customers: [17, 18, 19], distance: 187.3, load: 88, duration: 3.8, color: '#8B5CF6' },
      { id: 6, customers: [20, 21, 22], distance: 142.8, load: 76, duration: 3.1, color: '#EC4899' },
      { id: 7, customers: [23, 24, 25], distance: 151.9, load: 83, duration: 3.3, color: '#14B8A6' },
    ]
  };

  // OR-Tools solution for comparison (typically fewer vehicles, longer routes)
  const ortoolsSolution = {
    instance: "R101",
    vehicles: 19,
    totalDistance: 1637.7,
    totalCost: 1637.7,
    runtime: 18642.5, // ~5.2 hours
    gap: -0.79,
    routes: [
      { id: 1, customers: [1, 3, 5, 7], distance: 138.4, load: 87, duration: 3.4, color: '#3B82F6' },
      { id: 2, customers: [2, 4, 6, 8, 9], distance: 147.9, load: 91, duration: 3.6, color: '#10B981' },
      { id: 3, customers: [10, 11, 12], distance: 189.2, load: 89, duration: 4.0, color: '#F59E0B' },
      { id: 4, customers: [13, 14, 15, 16], distance: 204.1, load: 94, duration: 4.3, color: '#EF4444' },
      { id: 5, customers: [17, 18, 19], distance: 182.6, load: 86, duration: 3.9, color: '#8B5CF6' },
      { id: 6, customers: [20, 21, 22], distance: 145.3, load: 78, duration: 3.2, color: '#EC4899' },
      { id: 7, customers: [23, 24, 25], distance: 148.7, load: 81, duration: 3.1, color: '#14B8A6' },
    ]
  };

  // Calculate comparison metrics
  const comparison = {
    distanceDiff: ((mavrosSolution.totalDistance - ortoolsSolution.totalDistance) / ortoolsSolution.totalDistance * 100).toFixed(2),
    vehiclesDiff: mavrosSolution.vehicles - ortoolsSolution.vehicles,
    runtimeSpeedup: (ortoolsSolution.runtime / mavrosSolution.runtime).toFixed(1),
    efficiencyScore: (100 / (mavrosSolution.gap + 1) / mavrosSolution.runtime * 1000).toFixed(3)
  };

  // Convert Solomon coordinates to real lat/lng
  const solomonToLatLng = (solomonX, solomonY) => {
    const centerLat = locationMapping.depot.lat;
    const centerLng = locationMapping.depot.lng;
    // Offset from center
    const lat = centerLat + (solomonY - 50) * locationMapping.scaleLat;
    const lng = centerLng + (solomonX - 50) * locationMapping.scaleLng;
    return { lat, lng };
  };

  useEffect(() => {
    // Load Leaflet CSS
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';
    document.head.appendChild(link);

    // Load Leaflet JS
    const script = document.createElement('script');
    script.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
    script.onload = () => {
      setMapLoaded(true);
      initializeMaps();
    };
    document.body.appendChild(script);

    return () => {
      document.head.removeChild(link);
      document.body.removeChild(script);
    };
  }, []);

  useEffect(() => {
    if (mapLoaded) {
      initializeMaps();
    }
  }, [mapLoaded, selectedInstance, selectedComparison]);

  const initializeMaps = () => {
    if (!window.L) return;

    // Initialize MAVROS map
    const mavrosMapContainer = document.getElementById('mavros-map');
    const ortoolsMapContainer = document.getElementById('ortools-map');
    
    if (mavrosMapContainer && mavrosMapContainer._leaflet_id) {
      mavrosMapContainer._leaflet_id = null;
      mavrosMapContainer.innerHTML = '';
    }
    if (ortoolsMapContainer && ortoolsMapContainer._leaflet_id) {
      ortoolsMapContainer._leaflet_id = null;
      ortoolsMapContainer.innerHTML = '';
    }

    // MAVROS Map
    const mavrosMap = window.L.map('mavros-map', {
      scrollWheelZoom: true,
      zoomControl: true,
      dragging: true,
      touchZoom: true,
      doubleClickZoom: true,
      boxZoom: true,
      keyboard: true,
      zoomSnap: 0.5,
      zoomDelta: 0.5
    }).setView([locationMapping.depot.lat, locationMapping.depot.lng], 11);
    
    window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19,
      minZoom: 8
    }).addTo(mavrosMap);

    // OR-Tools Map
    const ortoolsMap = window.L.map('ortools-map', {
      scrollWheelZoom: true,
      zoomControl: true,
      dragging: true,
      touchZoom: true,
      doubleClickZoom: true,
      boxZoom: true,
      keyboard: true,
      zoomSnap: 0.5,
      zoomDelta: 0.5
    }).setView([locationMapping.depot.lat, locationMapping.depot.lng], 11);
    
    window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19,
      minZoom: 8
    }).addTo(ortoolsMap);

    // Add depot marker
    const depotIcon = window.L.divIcon({
      className: 'custom-depot-icon',
      html: '<div style="background: #EF4444; width: 20px; height: 20px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>',
      iconSize: [20, 20]
    });

    window.L.marker([locationMapping.depot.lat, locationMapping.depot.lng], { icon: depotIcon })
      .bindPopup(`<b>Depot</b><br>${locationMapping.depot.address}`)
      .addTo(mavrosMap);
    
    window.L.marker([locationMapping.depot.lat, locationMapping.depot.lng], { icon: depotIcon })
      .bindPopup(`<b>Depot</b><br>${locationMapping.depot.address}`)
      .addTo(ortoolsMap);

    // Add customer markers and routes for MAVROS
    mavrosSolution.routes.forEach((route, idx) => {
      const routeCoords = [locationMapping.depot];
      
      route.customers.forEach(custId => {
        const customer = locationMapping.baseCustomers.find(c => c.id === custId);
        if (customer) {
          const coords = solomonToLatLng(customer.solomonX, customer.solomonY);
          routeCoords.push(coords);
          
          const customerIcon = window.L.divIcon({
            className: 'custom-customer-icon',
            html: `<div style="background: ${route.color}; color: white; width: 24px; height: 24px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);">${custId}</div>`,
            iconSize: [24, 24]
          });
          
          window.L.marker([coords.lat, coords.lng], { icon: customerIcon })
            .bindPopup(`<b>${customer.name}</b><br>Time Window: ${customer.tw}<br>Route ${route.id}`)
            .addTo(mavrosMap);
        }
      });
      
      routeCoords.push(locationMapping.depot);
      
      // Draw route polyline
      window.L.polyline(routeCoords.map(c => [c.lat, c.lng]), {
        color: route.color,
        weight: 3,
        opacity: 0.7,
        smoothFactor: 1
      }).addTo(mavrosMap);
    });

    // Add customer markers and routes for OR-Tools
    ortoolsSolution.routes.forEach((route, idx) => {
      const routeCoords = [locationMapping.depot];
      
      route.customers.forEach(custId => {
        const customer = locationMapping.baseCustomers.find(c => c.id === custId);
        if (customer) {
          const coords = solomonToLatLng(customer.solomonX, customer.solomonY);
          routeCoords.push(coords);
          
          const customerIcon = window.L.divIcon({
            className: 'custom-customer-icon',
            html: `<div style="background: ${route.color}; color: white; width: 24px; height: 24px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);">${custId}</div>`,
            iconSize: [24, 24]
          });
          
          window.L.marker([coords.lat, coords.lng], { icon: customerIcon })
            .bindPopup(`<b>${customer.name}</b><br>Time Window: ${customer.tw}<br>Route ${route.id}`)
            .addTo(ortoolsMap);
        }
      });
      
      routeCoords.push(locationMapping.depot);
      
      // Draw route polyline
      window.L.polyline(routeCoords.map(c => [c.lat, c.lng]), {
        color: route.color,
        weight: 3,
        opacity: 0.7,
        smoothFactor: 1
      }).addTo(ortoolsMap);
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 p-6">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-6">
        <div className="bg-white rounded-xl shadow-lg p-6 border border-slate-200">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-slate-800 mb-2">
                Algorithm Route Comparison
              </h1>
              <p className="text-slate-600">
                Real-world VRPTW routing on {locationMapping.cityName} - Solomon Benchmark Dataset
              </p>
            </div>
            <div className="flex items-center gap-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-4 py-2 rounded-lg">
              <MapIcon className="w-5 h-5" />
              <span className="font-semibold">Instance: {selectedInstance}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Comparison Metrics Cards */}
      <div className="max-w-7xl mx-auto mb-6 grid grid-cols-4 gap-4">
        <div className="bg-white rounded-xl shadow-md p-5 border-l-4 border-blue-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-600 mb-1">Distance Difference</p>
              <p className={`text-2xl font-bold ${parseFloat(comparison.distanceDiff) > 0 ? 'text-orange-600' : 'text-green-600'}`}>
                {comparison.distanceDiff > 0 ? '+' : ''}{comparison.distanceDiff}%
              </p>
            </div>
            <Route className="w-10 h-10 text-blue-500 opacity-20" />
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-md p-5 border-l-4 border-green-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-600 mb-1">Runtime Speedup</p>
              <p className="text-2xl font-bold text-green-600">{comparison.runtimeSpeedup}×</p>
            </div>
            <Zap className="w-10 h-10 text-green-500 opacity-20" />
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-md p-5 border-l-4 border-purple-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-600 mb-1">Vehicles Used</p>
              <p className="text-2xl font-bold text-slate-800">
                {mavrosSolution.vehicles}
                <span className="text-sm text-slate-500 ml-2">
                  ({comparison.vehiclesDiff === 0 ? 'Equal' : `${comparison.vehiclesDiff > 0 ? '+' : ''}${comparison.vehiclesDiff}`})
                </span>
              </p>
            </div>
            <Truck className="w-10 h-10 text-purple-500 opacity-20" />
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-md p-5 border-l-4 border-amber-500">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-slate-600 mb-1">Efficiency Score</p>
              <p className="text-2xl font-bold text-amber-600">{comparison.efficiencyScore}</p>
            </div>
            <Gauge className="w-10 h-10 text-amber-500 opacity-20" />
          </div>
        </div>
      </div>

      {/* Side-by-Side Map Comparison */}
      <div className="max-w-7xl mx-auto grid grid-cols-2 gap-6 mb-6">
        {/* MAVROS Map */}
        <div className="bg-white rounded-xl shadow-lg overflow-hidden border border-slate-200">
          <div className="bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-4">
            <h2 className="text-xl font-bold mb-1">MAVROS Algorithm</h2>
            <p className="text-sm text-blue-100">Memory-Efficient Time-Aware Routing</p>
          </div>
          <div id="mavros-map" className="w-full h-[500px]"></div>
          <div className="p-4 bg-slate-50 border-t">
            <div className="grid grid-cols-3 gap-4 text-sm">
              <div>
                <p className="text-slate-600">Total Distance</p>
                <p className="font-bold text-slate-800">{mavrosSolution.totalDistance.toFixed(1)} km</p>
              </div>
              <div>
                <p className="text-slate-600">Vehicles</p>
                <p className="font-bold text-slate-800">{mavrosSolution.vehicles}</p>
              </div>
              <div>
                <p className="text-slate-600">Runtime</p>
                <p className="font-bold text-slate-800">{(mavrosSolution.runtime / 60).toFixed(1)} min</p>
              </div>
            </div>
          </div>
        </div>

        {/* OR-Tools Map */}
        <div className="bg-white rounded-xl shadow-lg overflow-hidden border border-slate-200">
          <div className="bg-gradient-to-r from-green-600 to-green-700 text-white px-6 py-4">
            <h2 className="text-xl font-bold mb-1">Google OR-Tools</h2>
            <p className="text-sm text-green-100">State-of-the-Art Constraint Programming</p>
          </div>
          <div id="ortools-map" className="w-full h-[500px]"></div>
          <div className="p-4 bg-slate-50 border-t">
            <div className="grid grid-cols-3 gap-4 text-sm">
              <div>
                <p className="text-slate-600">Total Distance</p>
                <p className="font-bold text-slate-800">{ortoolsSolution.totalDistance.toFixed(1)} km</p>
              </div>
              <div>
                <p className="text-slate-600">Vehicles</p>
                <p className="font-bold text-slate-800">{ortoolsSolution.vehicles}</p>
              </div>
              <div>
                <p className="text-slate-600">Runtime</p>
                <p className="font-bold text-slate-800">{(ortoolsSolution.runtime / 60).toFixed(1)} min</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Detailed Route Breakdown */}
      <div className="max-w-7xl mx-auto grid grid-cols-2 gap-6">
        {/* MAVROS Routes */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-slate-200">
          <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2">
            <Route className="w-5 h-5 text-blue-600" />
            MAVROS Route Details
          </h3>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {mavrosSolution.routes.map(route => (
              <div key={route.id} className="border-l-4 pl-3 py-2" style={{ borderColor: route.color }}>
                <div className="flex items-center justify-between mb-1">
                  <span className="font-semibold text-slate-800">Route {route.id}</span>
                  <span className="text-sm text-slate-600">{route.distance.toFixed(1)} km</span>
                </div>
                <div className="text-xs text-slate-600 mb-1">
                  Customers: {route.customers.join(' → ')}
                </div>
                <div className="flex gap-4 text-xs text-slate-500">
                  <span>Load: {route.load}/{100}</span>
                  <span>Duration: {route.duration.toFixed(1)}h</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* OR-Tools Routes */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-slate-200">
          <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2">
            <Route className="w-5 h-5 text-green-600" />
            OR-Tools Route Details
          </h3>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {ortoolsSolution.routes.map(route => (
              <div key={route.id} className="border-l-4 pl-3 py-2" style={{ borderColor: route.color }}>
                <div className="flex items-center justify-between mb-1">
                  <span className="font-semibold text-slate-800">Route {route.id}</span>
                  <span className="text-sm text-slate-600">{route.distance.toFixed(1)} km</span>
                </div>
                <div className="text-xs text-slate-600 mb-1">
                  Customers: {route.customers.join(' → ')}
                </div>
                <div className="flex gap-4 text-xs text-slate-500">
                  <span>Load: {route.load}/{100}</span>
                  <span>Duration: {route.duration.toFixed(1)}h</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Key Insights */}
      <div className="max-w-7xl mx-auto mt-6">
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-xl shadow-lg p-6 text-white">
          <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
            <TrendingUp className="w-6 h-6" />
            Key Performance Insights
          </h3>
          <div className="grid grid-cols-3 gap-6">
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-sm text-blue-100 mb-2">Quality Trade-off</p>
              <p className="text-lg font-semibold">
                {Math.abs(parseFloat(comparison.distanceDiff))}% distance difference for {comparison.runtimeSpeedup}× speedup
              </p>
            </div>
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-sm text-blue-100 mb-2">Deployment Advantage</p>
              <p className="text-lg font-semibold">
                MAVROS completes in {(mavrosSolution.runtime / 60).toFixed(1)} min vs OR-Tools {(ortoolsSolution.runtime / 60).toFixed(0)} min
              </p>
            </div>
            <div className="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
              <p className="text-sm text-blue-100 mb-2">Real-time Capability</p>
              <p className="text-lg font-semibold">
                Suitable for dynamic re-optimization scenarios requiring sub-10-minute response
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RouteComparisonDashboard;
