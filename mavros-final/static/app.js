// RouteFlow - Enhanced with Real Map (Leaflet + OpenStreetMap) Overlay

const API_BASE = window.location.origin

// DOM Elements
const solveBtn = document.getElementById("solve-btn")
const instanceSelect = document.getElementById("instance-select")
const customerCount = document.getElementById("customer-count")
const customerDisplay = document.getElementById("customer-display")
const resultsPanel = document.getElementById("results-panel")
const loadingState = document.getElementById("loading-state")
const routeCanvas = document.getElementById("route-canvas")
const canvasLegend = document.getElementById("canvas-legend")
const routeTooltip = document.getElementById("route-tooltip")

// Result elements
const totalCostEl = document.getElementById("total-cost")
const numVehiclesEl = document.getElementById("num-vehicles")
const solveTimeEl = document.getElementById("solve-time")
const feasibleEl = document.getElementById("feasible")
const routesList = document.getElementById("routes-list")

const ROUTE_COLORS = [
    "#6366F1", "#06B6D4", "#F97316", "#10B981", "#8B5CF6",
    "#EC4899", "#F59E0B", "#14B8A6", "#3B82F6", "#A855F7",
    "#D946EF", "#0EA5E9", "#84CC16", "#06B6D4", "#4F46E5",
]

// Convert minutes-from-09:00 to a readable time string (for Mumbai windows)
function minutesToTime(mins) {
    if (mins === undefined || mins === null) return '?'
    const base = 9 * 60  // 09:00
    const total = base + mins
    const h = Math.floor(total / 60) % 24
    const m = total % 60
    return `${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}`
}

let currentData = null
let highlightedRoute = null
let selectedRoute = null
let animationFrameId = null

// ── Map globals ──────────────────────────────────────────────
// Map projection — defaults to Manhattan (Solomon benchmarks).
// When a Mumbai instance is loaded, these are swapped to Mumbai coordinates.
// For Mumbai, customers already carry real lat/lon in the response; we use those directly.
const MANHATTAN_CENTER = { lat: 40.760, lng: -73.975 }
const MANHATTAN_SCALE  = { lat: 0.0009, lng: 0.0011 }

let MAP_CENTER_LAT  = MANHATTAN_CENTER.lat
let MAP_CENTER_LNG  = MANHATTAN_CENTER.lng
let COORD_SCALE_LAT = MANHATTAN_SCALE.lat
let COORD_SCALE_LNG = MANHATTAN_SCALE.lng
let IS_MUMBAI_MODE  = false   // true when mumbai_delivery instance is active

let leafletMap = null          // Leaflet map instance
let mapLayers = []             // Route polylines + markers
let allMapMarkers = []         // Customer markers for toggling opacity

function initMap() {
    if (leafletMap) return   // already initialised

    leafletMap = L.map('route-map', {
        zoomControl: true,
        attributionControl: true,
    }).setView([MAP_CENTER_LAT, MAP_CENTER_LNG], 13)

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19,
    }).addTo(leafletMap)

    document.getElementById('map-reset-btn').addEventListener('click', () => {
        if (currentData) {
            fitMapToBounds()
        } else {
            leafletMap.setView([MAP_CENTER_LAT, MAP_CENTER_LNG], 13)
        }
    })
}

// Convert Solomon (x, y) → [lat, lng].
// If the customer object carries real lat/lon (Mumbai mode), use those directly.
function toLatLng(x, y, customer) {
    if (IS_MUMBAI_MODE && customer && customer.lat !== undefined) {
        return [customer.lat, customer.lon]
    }
    const lat = MAP_CENTER_LAT + (y - 50) * COORD_SCALE_LAT
    const lng = MAP_CENTER_LNG + (x - 50) * COORD_SCALE_LNG
    return [lat, lng]
}

// Depot lat/lng helper
function depotLatLng(depot) {
    if (IS_MUMBAI_MODE && depot.lat !== undefined) {
        return [depot.lat, depot.lon]
    }
    return toLatLng(depot.x, depot.y)
}

function clearMapLayers() {
    mapLayers.forEach(l => {
        if (l.polyline) leafletMap.removeLayer(l.polyline)
        if (l.markers)  l.markers.forEach(m => leafletMap.removeLayer(m))
    })
    mapLayers = []
    allMapMarkers = []
}

function fitMapToBounds() {
    if (!currentData) return
    const depotLL = depotLatLng(currentData.depot)
    const custLLs = currentData.customers.map(c => toLatLng(c.x, c.y, c))
    leafletMap.fitBounds(L.latLngBounds([depotLL, ...custLLs]), { padding: [40, 40] })
}
// ─────────────────────────────────────────────────────────────

// Update customer count display
customerCount.addEventListener("input", (e) => {
    customerDisplay.textContent = e.target.value
})

// Initialise map on page load
window.addEventListener('DOMContentLoaded', () => { initMap() })

// Solve button handler
solveBtn.addEventListener("click", async () => {
    const instanceFile = instanceSelect.value
    const maxCustomers = Number.parseInt(customerCount.value)

    solveBtn.disabled = true
    loadingState.classList.add("active")

    resultsPanel.classList.add("hidden")
    selectedRoute = null
    highlightedRoute = null

    try {
        const response = await fetch(`${API_BASE}/api/solve`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                instance_file: instanceFile,
                max_customers: maxCustomers,
            }),
        })

        const data = await response.json()

        if (data.success) {
            // Switch map projection if needed
            IS_MUMBAI_MODE = !!data.is_mumbai
            if (IS_MUMBAI_MODE) {
                // Mumbai: depot at Bhiwandi, customers use real lat/lon
                MAP_CENTER_LAT  = 19.1000
                MAP_CENTER_LNG  = 72.8800
                COORD_SCALE_LAT = 0.0
                COORD_SCALE_LNG = 0.0
                document.querySelector('.map-badge').textContent = '📍 OpenStreetMap · Mumbai, India'
                // Show operating day info in badge
                if (data.mumbai_meta) {
                    document.querySelector('.map-badge').textContent =
                        `📍 Mumbai · ${data.mumbai_meta.operating_day_start}–${data.mumbai_meta.operating_day_end} · ${data.mumbai_meta.speed_kmh} km/h`
                }
            } else {
                MAP_CENTER_LAT  = MANHATTAN_CENTER.lat
                MAP_CENTER_LNG  = MANHATTAN_CENTER.lng
                COORD_SCALE_LAT = MANHATTAN_SCALE.lat
                COORD_SCALE_LNG = MANHATTAN_SCALE.lng
                document.querySelector('.map-badge').textContent = '📍 OpenStreetMap · Manhattan, NY'
            }

            currentData = data
            displayResults(data)
            visualizeRoutes(data)
            if (data.ortools_baseline) {
                displayComparisonChart(data)
            }
        } else {
            alert(`Error: ${data.error}`)
        }
    } catch (error) {
        alert(`Failed to solve: ${error.message}`)
    } finally {
        solveBtn.disabled = false
        loadingState.classList.remove("active")
    }
})

// Display results
function displayResults(data) {
    totalCostEl.textContent = data.total_cost.toFixed(2)
    numVehiclesEl.textContent = data.num_vehicles
    solveTimeEl.textContent = `${data.solve_time}s`

    feasibleEl.textContent = data.feasible ? "✓ Feasible" : "✗ Infeasible"
    feasibleEl.className = data.feasible ? "stat-badge" : "stat-badge status-infeasible"

    routesList.innerHTML = ""
    data.routes.forEach((route, index) => {
        const routeItem = document.createElement("div")
        routeItem.className = "route-item"
        routeItem.dataset.routeIndex = index
        routeItem.innerHTML = `
      <div class="route-info">
        <div>
          <div class="route-name">Route ${route.route_id}</div>
          <div class="route-details">${route.num_customers} stops • Load: ${route.load}</div>
        </div>
        <div class="route-cost">$${route.cost.toFixed(2)}</div>
      </div>
    `

        // Click to select/lock route
        routeItem.addEventListener('click', () => {
            if (selectedRoute === index) {
                selectedRoute = null  // Deselect
                routeItem.classList.remove('selected')
            } else {
                // Remove previous selection
                document.querySelectorAll('.route-item').forEach(item => item.classList.remove('selected'))
                selectedRoute = index
                routeItem.classList.add('selected')
            }
            visualizeRoutes(currentData)
        })

        // Hover preview (only if not selected)
        routeItem.addEventListener('mouseenter', () => {
            if (selectedRoute === null) {
                setHighlightedRoute(index)
            }
        })

        routeItem.addEventListener('mouseleave', () => {
            if (selectedRoute === null) {
                setHighlightedRoute(null)
            }
        })

        routesList.appendChild(routeItem)
    })

    resultsPanel.classList.remove("hidden")
}

// Display comparison chart
function displayComparisonChart(data) {
    const comparisonSection = document.getElementById('comparison-section')
    if (!comparisonSection) return

    const canvas = document.getElementById('comparison-chart')
    const ctx = canvas.getContext('2d')

    canvas.width = canvas.offsetWidth
    canvas.height = 280

    const custom = {
        cost: data.total_cost,
        vehicles: data.num_vehicles,
        time: data.solve_time
    }

    const ortools = data.ortools_baseline

    const costGap = ((custom.cost - ortools.total_cost) / ortools.total_cost * 100).toFixed(1)
    const speedup = (ortools.solve_time / custom.time).toFixed(1)

    const costGapEl = document.getElementById('cost-gap')
    const speedAdvEl = document.getElementById('speed-advantage')

    if (costGapEl) {
        costGapEl.textContent = `${costGap > 0 ? '+' : ''}${costGap}%`
        costGapEl.style.color = costGap > 0 ? '#F59E0B' : '#10B981'
    }

    if (speedAdvEl) {
        speedAdvEl.textContent = `${speedup}x faster`
        speedAdvEl.style.color = '#10B981'
    }

    const metrics = [
        { label: 'Total Cost', custom: custom.cost, ortools: ortools.total_cost, max: Math.max(custom.cost, ortools.total_cost) * 1.1 },
        { label: 'Vehicles', custom: custom.vehicles, ortools: ortools.num_vehicles, max: Math.max(custom.vehicles, ortools.num_vehicles) + 2 },
        { label: 'Time (s)', custom: custom.time, ortools: ortools.solve_time, max: Math.max(custom.time, ortools.solve_time) * 1.1 }
    ]

    const barHeight = 60
    const barSpacing = 30
    const leftMargin = 100
    const chartWidth = canvas.width - leftMargin - 40

    ctx.clearRect(0, 0, canvas.width, canvas.height)

    metrics.forEach((metric, index) => {
        const y = index * (barHeight + barSpacing) + 20

        ctx.fillStyle = '#F1F5F9'
        ctx.font = 'bold 13px Inter'
        ctx.textAlign = 'right'
        ctx.fillText(metric.label, leftMargin - 15, y + 35)

        const customWidth = (metric.custom / metric.max) * chartWidth
        const gradient1 = ctx.createLinearGradient(leftMargin, 0, leftMargin + customWidth, 0)
        gradient1.addColorStop(0, '#6366F1')
        gradient1.addColorStop(1, '#8B5CF6')

        ctx.fillStyle = gradient1
        ctx.fillRect(leftMargin, y, customWidth, 25)

        ctx.fillStyle = '#F1F5F9'
        ctx.font = 'bold 12px Inter'
        ctx.textAlign = 'left'
        ctx.fillText(metric.custom.toFixed(metric.label === 'Vehicles' ? 0 : 1), leftMargin + customWidth + 8, y + 17)

        const ortoolsWidth = (metric.ortools / metric.max) * chartWidth
        const gradient2 = ctx.createLinearGradient(leftMargin, 0, leftMargin + ortoolsWidth, 0)
        gradient2.addColorStop(0, '#06B6D4')
        gradient2.addColorStop(1, '#14B8A6')

        ctx.fillStyle = gradient2
        ctx.fillRect(leftMargin, y + 30, ortoolsWidth, 25)

        ctx.fillStyle = '#F1F5F9'
        ctx.fillText(metric.ortools.toFixed(metric.label === 'Vehicles' ? 0 : 1), leftMargin + ortoolsWidth + 8, y + 47)
    })

    const legendY = canvas.height - 25

    ctx.fillStyle = '#6366F1'
    ctx.fillRect(leftMargin, legendY, 20, 12)
    ctx.fillStyle = '#F1F5F9'
    ctx.font = '11px Inter'
    ctx.textAlign = 'left'
    ctx.fillText('Custom Solver', leftMargin + 28, legendY + 10)

    ctx.fillStyle = '#06B6D4'
    ctx.fillRect(leftMargin + 140, legendY, 20, 12)
    ctx.fillStyle = '#F1F5F9'
    ctx.fillText('OR-Tools', leftMargin + 168, legendY + 10)

    comparisonSection.classList.remove('hidden')
}

// Set highlighted route
function setHighlightedRoute(index) {
    if (highlightedRoute === index) return
    highlightedRoute = index
    applyMapHighlight()
}


// ── Leaflet route highlighting ────────────────────────────────
// Each entry in mapLayers: { polyline, markers, routeIndex }
function applyMapHighlight() {
    const active = selectedRoute !== null ? selectedRoute : highlightedRoute
    mapLayers.forEach(layer => {
        const isActive = (active === null) || (layer.routeIndex === active)
        layer.polyline.setStyle({
            opacity: isActive ? 0.92 : 0.15,
            weight:  isActive ? 5    : 2.5,
        })
        layer.markers.forEach(m => {
            const el = m.getElement()
            if (el) el.style.opacity = isActive ? '1' : '0.18'
        })
    })
}

// ── Main Leaflet visualization ────────────────────────────────
function visualizeRoutes(data) {
    if (!leafletMap) initMap()
    clearMapLayers()
    canvasLegend.innerHTML = ''

    const activeRoute = selectedRoute !== null ? selectedRoute : highlightedRoute

    // ── Draw each route as a polyline + customer markers ──────
    data.routes.forEach((route, index) => {
        const color = ROUTE_COLORS[index % ROUTE_COLORS.length]
        const isActive = (activeRoute === null) || (activeRoute === index)

        // Build lat/lng path: depot → customers → depot
        const depotLL  = depotLatLng(data.depot)
        const routeLLs = [depotLL,
            ...route.customers.map(c => toLatLng(c.x, c.y, c)),
            depotLL
        ]

        // Polyline
        const polyline = L.polyline(routeLLs, {
            color,
            weight:  isActive ? 5 : 2.5,
            opacity: isActive ? 0.92 : 0.15,
            lineJoin: 'round',
        }).addTo(leafletMap)

        // Bind a popup to the polyline
        polyline.bindPopup(`
            <div style="font-family:Inter,sans-serif;min-width:160px">
                <strong style="color:${color};font-size:14px">Route ${route.route_id}</strong><br>
                🛑 ${route.num_customers} stops &nbsp;|&nbsp; 📦 Load: ${route.load}<br>
                💰 Cost: <strong>$${route.cost.toFixed(2)}</strong>
            </div>
        `)

        // Customer circle markers
        const markers = route.customers.map((customer, ci) => {
            const ll = toLatLng(customer.x, customer.y, customer)

            // Build a tiny SVG pin icon using the route colour
            const svgIcon = L.divIcon({
                className: '',
                html: `<svg width="20" height="20" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="10" cy="10" r="7" fill="${color}" stroke="#1e293b" stroke-width="2"/>
                    <text x="10" y="14" text-anchor="middle" font-size="7" font-family="Inter,sans-serif"
                          font-weight="bold" fill="#fff">${customer.id}</text>
                </svg>`,
                iconSize:   [20, 20],
                iconAnchor: [10, 10],
                popupAnchor:[0, -12],
            })

            const marker = L.marker(ll, { icon: svgIcon }).addTo(leafletMap)
            const windowLabel = IS_MUMBAI_MODE
                ? `${minutesToTime(customer.earliest)}–${minutesToTime(customer.latest)}`
                : `[${customer.earliest}, ${customer.latest}]`
            const locationExtra = IS_MUMBAI_MODE && customer.zone
                ? `<br>📌 ${customer.zone.replace(/_/g,' ')} · ${customer.location_type || ''}`
                : `<br>📍 x:${customer.x.toFixed(1)}, y:${customer.y.toFixed(1)}`
            marker.bindPopup(`
                <div class="customer-popup" style="font-family:Inter,sans-serif;min-width:185px">
                    <strong style="color:${color}">Customer #${customer.id}</strong><br>
                    📦 Demand: ${customer.demand}<br>
                    ⏰ Window: ${windowLabel}<br>
                    🔧 Service: ${customer.service_time} min${locationExtra}<br>
                    🛣️ Route ${route.route_id} · Stop ${ci + 1}
                </div>
            `)

            if (!isActive) {
                const el = marker.getElement()
                if (el) el.style.opacity = '0.18'
                // element may not exist yet – set after add via event
                marker.on('add', () => {
                    const e = marker.getElement()
                    if (e) e.style.opacity = isActive ? '1' : '0.18'
                })
            }

            return marker
        })

        // Store for highlighting
        mapLayers.push({ polyline, markers, routeIndex: index })
        allMapMarkers.push(...markers)

        // ── Click / hover wiring on polyline ──────────────────
        polyline.on('click', () => {
            if (selectedRoute === index) {
                selectedRoute = null
                document.querySelectorAll('.route-item').forEach(i => i.classList.remove('selected'))
            } else {
                document.querySelectorAll('.route-item').forEach(i => i.classList.remove('selected'))
                selectedRoute = index
                const ri = document.querySelector(`[data-route-index="${index}"]`)
                if (ri) ri.classList.add('selected')
            }
            applyMapHighlight()
        })

        polyline.on('mouseover', () => {
            if (selectedRoute === null) { highlightedRoute = index; applyMapHighlight() }
        })
        polyline.on('mouseout', () => {
            if (selectedRoute === null) { highlightedRoute = null; applyMapHighlight() }
        })
    })

    // ── Depot marker ─────────────────────────────────────────
    const depotLL = depotLatLng(data.depot)
    const depotIcon = L.divIcon({
        className: '',
        html: `<svg width="36" height="42" viewBox="0 0 36 42" xmlns="http://www.w3.org/2000/svg">
            <ellipse cx="18" cy="40" rx="8" ry="3" fill="rgba(0,0,0,0.25)"/>
            <path d="M18 0 C8 0 0 8 0 18 C0 30 18 42 18 42 C18 42 36 30 36 18 C36 8 28 0 18 0Z"
                  fill="#EF4444" stroke="white" stroke-width="2"/>
            <text x="18" y="22" text-anchor="middle" font-size="9" font-family="Outfit,sans-serif"
                  font-weight="800" fill="white">DEPOT</text>
        </svg>`,
        iconSize:   [36, 42],
        iconAnchor: [18, 42],
        popupAnchor:[0, -44],
    })

    const depotMarker = L.marker(depotLL, { icon: depotIcon, zIndexOffset: 1000 }).addTo(leafletMap)
    const depotName = IS_MUMBAI_MODE && data.depot.name
        ? data.depot.name.replace(/_/g,' ')
        : `x:${data.depot.x}, y:${data.depot.y}`
    const depotCoords = IS_MUMBAI_MODE && data.depot.lat
        ? `🌐 ${data.depot.lat.toFixed(4)}°N, ${data.depot.lon.toFixed(4)}°E`
        : `📍 Solomon x:${data.depot.x}, y:${data.depot.y}`
    depotMarker.bindPopup(`
        <div class="depot-popup" style="font-family:Inter,sans-serif">
            <strong style="color:#EF4444;font-size:15px">🏭 ${depotName}</strong><br>
            ${depotCoords}<br>
            🚛 ${data.routes.length} vehicles dispatched
        </div>
    `)
    mapLayers.push({ polyline: depotMarker, markers: [], routeIndex: -1 })

    // ── Fit map to show all points ────────────────────────────
    fitMapToBounds()

    // ── Build legend (overlaid on map) ────────────────────────
    data.routes.forEach((route, index) => {
        const color = ROUTE_COLORS[index % ROUTE_COLORS.length]
        const legendItem = document.createElement('div')
        legendItem.className = 'legend-item'
        legendItem.dataset.routeIndex = index
        legendItem.innerHTML = `
            <div class="legend-color" style="background:${color}"></div>
            <span>Route ${route.route_id} (${route.num_customers} stops)</span>
        `

        legendItem.addEventListener('click', () => {
            if (selectedRoute === index) {
                selectedRoute = null
                document.querySelectorAll('.route-item,.legend-item').forEach(i => i.classList.remove('selected'))
            } else {
                document.querySelectorAll('.route-item,.legend-item').forEach(i => i.classList.remove('selected'))
                selectedRoute = index
                legendItem.classList.add('selected')
                const ri = document.querySelector(`.route-item[data-route-index="${index}"]`)
                if (ri) ri.classList.add('selected')
            }
            applyMapHighlight()
        })

        legendItem.addEventListener('mouseenter', () => {
            if (selectedRoute === null) { highlightedRoute = index; applyMapHighlight() }
        })
        legendItem.addEventListener('mouseleave', () => {
            if (selectedRoute === null) { highlightedRoute = null; applyMapHighlight() }
        })

        canvasLegend.appendChild(legendItem)
    })

    canvasLegend.classList.remove('hidden')
}

console.log("RouteFlow loaded – Leaflet real-map overlay enabled")
