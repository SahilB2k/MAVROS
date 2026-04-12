import React, { useRef, useEffect, useState, useCallback } from 'react'
import { Download, RotateCcw, SplitSquareHorizontal, Map } from 'lucide-react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

const ROUTE_COLORS = [
    '#6366F1','#06B6D4','#F97316','#10B981','#8B5CF6',
    '#EC4899','#F59E0B','#14B8A6','#3B82F6','#A855F7',
    '#D946EF','#0EA5E9','#84CC16','#06B6D4','#4F46E5',
]

const LOADING_PHASES = [
    { label:'Fleet Reduction',      sub:'Phase 1: Aggressively minimising number of vehicles…', shortLabel:'Fleet',   pct:20 },
    { label:'Route Consolidation',  sub:'Phase 2: Merging and re-sequencing routes…',            shortLabel:'Consol.', pct:50 },
    { label:'Distance Optimization',sub:'Phase 3: Fine-tuning total travel distance…',           shortLabel:'Optim.',  pct:80 },
    { label:'Finalizing',           sub:'Validating constraints & running OR-Tools comparison…', shortLabel:'Done',    pct:97 },
]

function minutesToTime(mins) {
    if (mins == null) return '?'
    const total = 9 * 60 + Number(mins)
    const h = Math.floor(total / 60) % 24
    const m = total % 60
    return `${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}`
}

// ─── Leaflet Mumbai Map ───────────────────────────────────────────────────────
function MumbaiMap({ results, activeRoute, setActiveRoute }) {
    const mapRef      = useRef(null)
    const leafletRef  = useRef(null)
    const layersRef   = useRef([])

    // Init map once
    useEffect(() => {
        if (leafletRef.current) return
        leafletRef.current = L.map(mapRef.current, { zoomControl: true }).setView([19.10, 72.88], 11)
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
            maxZoom: 19,
        }).addTo(leafletRef.current)
    }, [])

    // Draw routes whenever results / activeRoute changes
    useEffect(() => {
        if (!leafletRef.current || !results) return
        const map = leafletRef.current

        // Clear previous layers
        layersRef.current.forEach(l => map.removeLayer(l))
        layersRef.current = []

        const allLL = []

        // Depot
        const depot = results.depot
        const depotLL = [depot.lat, depot.lon]
        allLL.push(depotLL)

        const depotIcon = L.divIcon({
            className: '',
            html: `<svg width="38" height="46" viewBox="0 0 38 46" xmlns="http://www.w3.org/2000/svg">
                <ellipse cx="19" cy="43" rx="9" ry="3.5" fill="rgba(0,0,0,0.25)"/>
                <path d="M19 1 C8 1 1 9 1 19 C1 32 19 45 19 45 C19 45 37 32 37 19 C37 9 30 1 19 1Z"
                      fill="#EF4444" stroke="white" stroke-width="2"/>
                <text x="19" y="24" text-anchor="middle" font-size="8" font-family="monospace"
                      font-weight="800" fill="white">DEPOT</text>
            </svg>`,
            iconSize:[38,46], iconAnchor:[19,46], popupAnchor:[0,-48],
        })
        const depotMarker = L.marker(depotLL, { icon: depotIcon, zIndexOffset: 2000 }).addTo(map)
        depotMarker.bindPopup(`
            <div style="font-family:Inter,sans-serif;min-width:180px">
                <strong style="color:#EF4444;font-size:14px">🏭 ${(depot.name||'Depot').replace(/_/g,' ')}</strong><br>
                🌐 ${depot.lat.toFixed(4)}°N, ${depot.lon.toFixed(4)}°E<br>
                🚛 ${results.routes.length} vehicles dispatched
            </div>`)
        layersRef.current.push(depotMarker)

        // Routes
        results.routes.forEach((route, idx) => {
            const color   = ROUTE_COLORS[idx % ROUTE_COLORS.length]
            const isActive = activeRoute === null || activeRoute === idx
            const opacity  = isActive ? 0.92 : 0.12
            const weight   = isActive ? 5 : 2

            const routeLLs = [depotLL,
                ...route.customers.map(c => [c.lat, c.lon]),
                depotLL]
            routeLLs.forEach(ll => allLL.push(ll))

            const poly = L.polyline(routeLLs, { color, weight, opacity, lineJoin:'round' }).addTo(map)
            poly.bindPopup(`
                <div style="font-family:Inter,sans-serif;min-width:160px">
                    <strong style="color:${color};font-size:14px">Route ${route.route_id}</strong><br>
                    🛑 ${route.num_customers} stops &nbsp;|&nbsp; 📦 Load: ${route.load}<br>
                    💰 Cost: <strong>$${route.cost.toFixed(2)}</strong>
                </div>`)
            poly.on('click', () => setActiveRoute(activeRoute === idx ? null : idx))
            layersRef.current.push(poly)

            route.customers.forEach((c, ci) => {
                const ll = [c.lat, c.lon]
                const icon = L.divIcon({
                    className:'',
                    html:`<svg width="22" height="22" viewBox="0 0 22 22" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="11" cy="11" r="8" fill="${color}" stroke="#0f172a" stroke-width="2"
                            opacity="${isActive ? 1 : 0.2}"/>
                        <text x="11" y="15" text-anchor="middle" font-size="7" font-family="Inter,sans-serif"
                              font-weight="bold" fill="#fff">${c.id}</text>
                    </svg>`,
                    iconSize:[22,22], iconAnchor:[11,11], popupAnchor:[0,-13],
                })
                const marker = L.marker(ll, { icon }).addTo(map)
                marker.bindPopup(`
                    <div style="font-family:Inter,sans-serif;min-width:195px">
                        <strong style="color:${color}">Customer #${c.id}</strong><br>
                        📌 ${(c.zone||'').replace(/_/g,' ')} · ${c.location_type||''}<br>
                        📦 Demand: ${c.demand}<br>
                        ⏰ ${minutesToTime(c.earliest)} – ${minutesToTime(c.latest)}<br>
                        🔧 Service: ${c.service_time} min<br>
                        🌐 ${c.lat.toFixed(4)}°N, ${c.lon.toFixed(4)}°E<br>
                        🛣️ Route ${route.route_id} · Stop ${ci+1}
                    </div>`)
                layersRef.current.push(marker)
            })
        })

        // Fit bounds
        if (allLL.length > 1) {
            map.fitBounds(L.latLngBounds(allLL), { padding:[40,40] })
        }
    }, [results, activeRoute])

    // Resize fix
    useEffect(() => {
        const timer = setTimeout(() => leafletRef.current?.invalidateSize(), 300)
        return () => clearTimeout(timer)
    }, [results])

    return (
        <div style={{ position:'relative', width:'100%', height:'100%' }}>
            <div ref={mapRef} style={{ width:'100%', height:'100%', borderRadius:'0.75rem' }} />
            {results && (
                <div style={{
                    position:'absolute', bottom:12, left:12, zIndex:800,
                    background:'rgba(15,23,42,0.88)', border:'1px solid rgba(99,102,241,0.3)',
                    borderRadius:10, padding:'10px 14px', maxHeight:180, overflowY:'auto'
                }}>
                    {results.routes.map((r,i) => (
                        <div key={i}
                            onClick={() => setActiveRoute(activeRoute === i ? null : i)}
                            style={{ display:'flex', alignItems:'center', gap:7, cursor:'pointer',
                                     marginBottom:5, opacity: activeRoute===null||activeRoute===i ? 1 : 0.4 }}>
                            <div style={{ width:10, height:10, borderRadius:'50%',
                                          background: ROUTE_COLORS[i % ROUTE_COLORS.length] }}/>
                            <span style={{ color:'#e2e8f0', fontSize:11, fontFamily:'Inter,sans-serif',
                                           fontWeight:'bold' }}>
                                Route {r.route_id} ({r.num_customers} stops)
                            </span>
                        </div>
                    ))}
                </div>
            )}
            <div style={{
                position:'absolute', bottom:12, right:12, zIndex:800,
                background:'rgba(15,23,42,0.82)', color:'#94a3b8',
                fontSize:10, padding:'4px 9px', borderRadius:6,
                fontFamily:'Inter,sans-serif', border:'1px solid rgba(99,102,241,0.2)'
            }}>
                📍 OpenStreetMap · Mumbai, India
            </div>
        </div>
    )
}

// ─── Canvas renderer (Solomon) ────────────────────────────────────────────────
function drawCanvas(canvas, data, activeRoute, progress) {
    if (!canvas || !data?.depot || !data?.customers || !data?.routes) return
    const ctx = canvas.getContext('2d')
    const dpr = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    if (!rect.width || !rect.height) return
    canvas.width  = rect.width  * dpr
    canvas.height = rect.height * dpr
    ctx.scale(dpr, dpr)
    const width = rect.width, height = rect.height

    const allPoints = [data.depot, ...data.customers]
    const xs = allPoints.map(p => p.x), ys = allPoints.map(p => p.y)
    const minX = Math.min(...xs), maxX = Math.max(...xs)
    const minY = Math.min(...ys), maxY = Math.max(...ys)
    const padding = 60
    const scale = Math.min(
        (width  - 2*padding) / (maxX - minX || 1),
        (height - 2*padding) / (maxY - minY || 1)
    )
    const transform = (x, y) => ({
        x: padding + (x - minX) * scale,
        y: height - (padding + (y - minY) * scale),
    })

    ctx.clearRect(0, 0, width, height)

    const drawRoute = (route, index, dimmed) => {
        if (!route?.customers) return
        const color = ROUTE_COLORS[index % ROUTE_COLORS.length]
        ctx.globalAlpha = dimmed ? 0.1 : 1.0
        const depotPos = transform(data.depot.x, data.depot.y)
        const stops = [{ x:data.depot.x, y:data.depot.y }, ...route.customers, { x:data.depot.x, y:data.depot.y }]
        const totalSeg = stops.length - 1
        const drawUpTo = Math.floor(progress * totalSeg)
        const partFrac = progress * totalSeg - drawUpTo

        ctx.strokeStyle = color
        ctx.lineWidth   = !dimmed && activeRoute === index ? 3.5 : 2
        ctx.lineCap = 'round'; ctx.lineJoin = 'round'
        if (!dimmed) { ctx.shadowBlur = 6; ctx.shadowColor = color }

        ctx.beginPath(); ctx.moveTo(depotPos.x, depotPos.y)
        for (let i = 0; i < drawUpTo && i < totalSeg; i++) {
            const pos = transform(stops[i+1].x, stops[i+1].y)
            ctx.lineTo(pos.x, pos.y)
        }
        if (drawUpTo < totalSeg && partFrac > 0) {
            const from = transform(stops[drawUpTo].x, stops[drawUpTo].y)
            const to   = transform(stops[drawUpTo+1].x, stops[drawUpTo+1].y)
            ctx.lineTo(from.x + (to.x-from.x)*partFrac, from.y + (to.y-from.y)*partFrac)
        }
        ctx.stroke(); ctx.shadowBlur = 0

        route.customers.forEach((c, ci) => {
            if ((ci+1)/route.customers.length > progress && !dimmed) return
            const pos = transform(c.x, c.y)
            ctx.fillStyle = color
            ctx.beginPath(); ctx.arc(pos.x, pos.y, dimmed ? 3.5 : 5.5, 0, 2*Math.PI); ctx.fill()
            if (!dimmed) {
                ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 1.5; ctx.stroke()
                if (activeRoute === index) {
                    ctx.fillStyle = '#F1F5F9'; ctx.font = 'bold 10px Inter'
                    ctx.textAlign = 'center'; ctx.fillText(c.id, pos.x, pos.y - 12)
                }
            }
        })
        ctx.globalAlpha = 1.0
    }

    data.routes.forEach((r, i) => { if (activeRoute !== null && activeRoute !== i) drawRoute(r, i, true) })
    data.routes.forEach((r, i) => { if (activeRoute === null || activeRoute === i)  drawRoute(r, i, false) })

    const dp = transform(data.depot.x, data.depot.y)
    ctx.shadowBlur = 18; ctx.shadowColor = 'rgba(239,68,68,0.6)'
    ctx.fillStyle  = '#EF4444'; ctx.beginPath(); ctx.arc(dp.x, dp.y, 12, 0, 2*Math.PI); ctx.fill()
    ctx.shadowBlur = 0; ctx.strokeStyle = '#FFF'; ctx.lineWidth = 3; ctx.stroke()
    ctx.fillStyle  = '#F1F5F9'; ctx.font = 'bold 12px monospace'
    ctx.textAlign  = 'left'; ctx.fillText('DEPOT', dp.x + 18, dp.y + 4)
}

// ─── Main component ───────────────────────────────────────────────────────────
const VisualizationPanel = ({ results, loading, activeRoute, setActiveRoute }) => {
    const mavrosCanvasRef  = useRef(null)
    const ortoolsCanvasRef = useRef(null)
    const animFrameRef     = useRef(null)
    const [tooltip, setTooltip]           = useState({ visible:false, x:0, y:0, content:null })
    const [viewMode, setViewMode]         = useState('single')
    const [loadingPhase, setLoadingPhase] = useState(0)
    const [animProgress, setAnimProgress] = useState(0)

    const isMumbai = results?.is_mumbai ?? false

    useEffect(() => {
        if (!loading) { setLoadingPhase(0); return }
        setLoadingPhase(0)
        const iv = setInterval(() => setLoadingPhase(p => p < LOADING_PHASES.length-1 ? p+1 : p), 7000)
        return () => clearInterval(iv)
    }, [loading])

    useEffect(() => {
        if (!results || isMumbai) return
        setAnimProgress(0)
        let start = null
        const step = (ts) => {
            if (!start) start = ts
            const p = Math.min((ts - start) / 1200, 1)
            setAnimProgress(p)
            if (p < 1) animFrameRef.current = requestAnimationFrame(step)
        }
        animFrameRef.current = requestAnimationFrame(step)
        return () => cancelAnimationFrame(animFrameRef.current)
    }, [results, isMumbai])

    // Canvas redraws (Solomon only)
    useEffect(() => {
        if (!results || isMumbai) return
        drawCanvas(mavrosCanvasRef.current, results, activeRoute, animProgress)
        if (viewMode === 'split' && results.ortools_baseline?.routes?.length) {
            drawCanvas(ortoolsCanvasRef.current, {
                depot:results.depot, customers:results.customers,
                routes:results.ortools_baseline.routes,
            }, activeRoute, animProgress)
        }
        const onResize = () => {
            drawCanvas(mavrosCanvasRef.current, results, activeRoute, animProgress)
        }
        window.addEventListener('resize', onResize)
        return () => window.removeEventListener('resize', onResize)
    }, [results, activeRoute, viewMode, animProgress, isMumbai])

    const handleMouseMove = useCallback((e) => {
        if (!results?.customers || isMumbai) return
        const rect = e.currentTarget.getBoundingClientRect()
        const mx = e.clientX - rect.left, my = e.clientY - rect.top
        const allPoints = [results.depot, ...results.customers]
        const xs = allPoints.map(p=>p.x), ys = allPoints.map(p=>p.y)
        const minX=Math.min(...xs), maxX=Math.max(...xs), minY=Math.min(...ys), maxY=Math.max(...ys)
        const padding=60, scale=Math.min((rect.width-2*padding)/(maxX-minX||1),(rect.height-2*padding)/(maxY-minY||1))
        const transform=(px,py)=>({ x:padding+(px-minX)*scale, y:rect.height-(padding+(py-minY)*scale) })
        let closest=null, minD=18
        results.customers.forEach(c => {
            const pos=transform(c.x,c.y), d=Math.hypot(pos.x-mx, pos.y-my)
            if (d<minD) { minD=d; closest=c }
        })
        if (closest) {
            setTooltip({ visible:true, x:e.pageX, y:e.pageY,
                content:(
                    <div className="bg-dark-card border border-border p-3 rounded-xl shadow-2xl backdrop-blur-md min-w-[140px]">
                        <div className="text-xs font-bold text-primary-light uppercase tracking-widest mb-2">Customer {closest.id}</div>
                        <div className="text-[11px] text-text-muted">Demand: <span className="text-text-primary font-bold">{closest.demand}</span></div>
                        <div className="text-[11px] text-text-muted">Ready: <span className="text-text-primary font-bold">{closest.ready_time}</span></div>
                        <div className="text-[11px] text-text-muted">Due: <span className="text-text-primary font-bold">{closest.due_date}</span></div>
                    </div>
                )
            })
        } else {
            setTooltip(t => ({ ...t, visible:false }))
        }
    }, [results, isMumbai])

    const currentPhase = LOADING_PHASES[loadingPhase]
    const hasOrtoolsRoutes = results?.ortools_baseline?.routes?.length > 0

    return (
        <div className="flex flex-col gap-6">
            <div className="glass-card p-6 min-h-[720px] relative flex flex-col">
                {/* Header */}
                <div className="flex justify-between items-center border-b border-border pb-4 mb-4">
                    <h2 className="font-outfit text-xl font-bold flex items-center gap-2">
                        {isMumbai ? <><Map size={20} className="text-secondary-light"/>Mumbai Live Route Map</> : <>Route Visualization {viewMode==='split' && '— Side by Side'}</>}
                    </h2>
                    <div className="flex gap-2">
                        {!isMumbai && hasOrtoolsRoutes && (
                            <button
                                onClick={() => setViewMode(viewMode==='split' ? 'single' : 'split')}
                                className={`px-3 py-2 border rounded-lg transition-all flex items-center gap-2 text-sm font-bold ${viewMode==='split' ? 'bg-secondary/20 border-secondary text-secondary-light' : 'bg-primary/20 border-primary text-primary-light'}`}
                            >
                                <SplitSquareHorizontal size={16}/>
                                {viewMode==='split' ? 'Single View' : 'Split View'}
                            </button>
                        )}
                        {!isMumbai && !hasOrtoolsRoutes && results && (
                            <div className="px-3 py-2 bg-warning/10 border border-warning/30 rounded-lg text-xs text-warning flex items-center gap-2">
                                ⚠️ Enable comparison &amp; re-solve for split view
                            </div>
                        )}
                        {!isMumbai && (
                            <button onClick={() => { if(results) setAnimProgress(0.001) }}
                                className="p-2 bg-dark-bg/60 border border-border rounded-lg hover:text-primary-light transition-colors" title="Replay animation">
                                <RotateCcw size={16}/>
                            </button>
                        )}
                        <button className="p-2 bg-dark-bg/60 border border-border rounded-lg hover:text-primary-light transition-colors" title="Download">
                            <Download size={16}/>
                        </button>
                    </div>
                </div>

                {/* Visualization area */}
                <div className={`relative flex-1 ${viewMode==='split' && !isMumbai ? 'grid grid-cols-2 gap-4' : ''}`}>

                    {/* ── MUMBAI: real Leaflet map ── */}
                    {isMumbai ? (
                        <div className="relative bg-dark-bg/40 rounded-2xl border border-border overflow-hidden" style={{height:'100%', minHeight:580}}>
                            {loading && <LoadingOverlay currentPhase={currentPhase} loadingPhase={loadingPhase}/>}
                            {!loading && results && (
                                <MumbaiMap results={results} activeRoute={activeRoute} setActiveRoute={setActiveRoute}/>
                            )}
                            {!loading && !results && <EmptyState/>}
                        </div>
                    ) : (
                        /* ── SOLOMON: canvas rendering ── */
                        <>
                            <div className="relative bg-dark-bg/40 rounded-2xl border border-border overflow-hidden h-full">
                                {loading && <LoadingOverlay currentPhase={currentPhase} loadingPhase={loadingPhase}/>}
                                {viewMode==='split' && (
                                    <div className="absolute top-4 left-4 bg-primary/20 border border-primary/50 rounded-lg px-3 py-1 z-10">
                                        <span className="text-xs font-bold text-primary-light uppercase">MAVROS</span>
                                    </div>
                                )}
                                <canvas ref={mavrosCanvasRef} className="w-full h-full cursor-crosshair"
                                    onMouseMove={handleMouseMove}
                                    onMouseLeave={() => setTooltip(t => ({ ...t, visible:false }))}/>
                                {!loading && results && (
                                    <div className="absolute bottom-4 left-4 bg-dark-card/70 backdrop-blur-md border border-border rounded-xl p-3 flex flex-wrap gap-3 z-10">
                                        {results.routes.map((r,i) => (
                                            <button key={i} onClick={() => setActiveRoute(activeRoute===i ? null : i)}
                                                className="flex items-center gap-1.5 hover:opacity-80 transition-opacity">
                                                <div className="w-2.5 h-2.5 rounded-full" style={{backgroundColor:ROUTE_COLORS[i%ROUTE_COLORS.length]}}/>
                                                <span className={`text-[10px] font-bold ${activeRoute===i ? 'text-text-primary' : 'text-text-secondary'}`}>R{r.route_id}</span>
                                            </button>
                                        ))}
                                    </div>
                                )}
                                {!loading && !results && <EmptyState/>}
                            </div>

                            {viewMode==='split' && hasOrtoolsRoutes && (
                                <div className="relative bg-dark-bg/40 rounded-2xl border border-border overflow-hidden h-full">
                                    <div className="absolute top-4 left-4 bg-secondary/20 border border-secondary/50 rounded-lg px-3 py-1 z-10">
                                        <span className="text-xs font-bold text-secondary-light uppercase">OR-Tools</span>
                                    </div>
                                    <canvas ref={ortoolsCanvasRef} className="w-full h-full cursor-crosshair"
                                        onMouseMove={handleMouseMove}
                                        onMouseLeave={() => setTooltip(t => ({ ...t, visible:false }))}/>
                                    <div className="absolute bottom-4 left-4 bg-dark-card/70 backdrop-blur-md border border-border rounded-xl p-3 flex flex-wrap gap-3 z-10">
                                        {results.ortools_baseline.routes.map((r,i) => (
                                            <div key={i} className="flex items-center gap-1.5">
                                                <div className="w-2.5 h-2.5 rounded-full" style={{backgroundColor:ROUTE_COLORS[i%ROUTE_COLORS.length]}}/>
                                                <span className="text-[10px] font-bold text-text-secondary">R{r.route_id}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </>
                    )}
                </div>

                {/* Tooltip */}
                {tooltip.visible && (
                    <div className="fixed pointer-events-none z-50 transition-all duration-75" style={{left:tooltip.x+15, top:tooltip.y+15}}>
                        {tooltip.content}
                    </div>
                )}
            </div>
        </div>
    )
}

function LoadingOverlay({ currentPhase, loadingPhase }) {
    return (
        <div className="absolute inset-0 bg-dark-bg/95 z-20 flex flex-col items-center justify-center gap-6 px-8">
            <div className="relative w-20 h-20">
                <div className="absolute inset-0 border-4 border-primary/20 rounded-full"/>
                <div className="absolute inset-0 border-4 border-t-primary rounded-full animate-spin"/>
                <div className="absolute inset-3 border-4 border-t-secondary rounded-full animate-spin" style={{animationDuration:'0.7s',animationDirection:'reverse'}}/>
                <div className="absolute inset-0 flex items-center justify-center"><span className="text-xl">🚛</span></div>
            </div>
            <div className="text-center">
                <div className="font-outfit font-bold text-lg text-text-primary tracking-wide">{currentPhase.label}</div>
                <div className="text-[11px] text-text-muted font-bold uppercase tracking-widest mt-1 animate-pulse">{currentPhase.sub}</div>
            </div>
            <div className="flex items-center gap-2 mt-2">
                {LOADING_PHASES.map((phase, i) => (
                    <React.Fragment key={i}>
                        <div className="flex flex-col items-center gap-1.5">
                            <div className={`w-7 h-7 rounded-full border-2 flex items-center justify-center text-xs font-black transition-all duration-500 ${i<loadingPhase ? 'bg-success border-success text-white' : i===loadingPhase ? 'bg-primary border-primary-light text-white animate-pulse' : 'bg-transparent border-border text-text-muted'}`}>
                                {i<loadingPhase ? '✓' : i+1}
                            </div>
                            <div className={`text-[9px] font-bold uppercase tracking-widest max-w-[60px] text-center leading-tight ${i===loadingPhase ? 'text-primary-light' : 'text-text-muted'}`}>
                                {phase.shortLabel}
                            </div>
                        </div>
                        {i < LOADING_PHASES.length-1 && <div className={`flex-1 h-0.5 w-8 transition-all duration-500 ${i<loadingPhase ? 'bg-success' : 'bg-border'}`}/>}
                    </React.Fragment>
                ))}
            </div>
            <div className="w-full max-w-xs bg-dark-hover rounded-full h-1.5 overflow-hidden">
                <div className="h-full bg-gradient-to-r from-primary to-secondary rounded-full transition-all duration-1000" style={{width:`${currentPhase.pct}%`}}/>
            </div>
            <div className="text-[10px] text-text-muted font-mono">{currentPhase.pct}% complete</div>
        </div>
    )
}

function EmptyState() {
    return (
        <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 text-text-muted">
            <div className="text-6xl opacity-20">🗺️</div>
            <div className="text-center">
                <p className="font-outfit font-bold text-lg text-text-primary opacity-40">No Routes Yet</p>
                <p className="text-xs opacity-30 mt-1">Configure and solve to see route visualization</p>
            </div>
        </div>
    )
}

export default VisualizationPanel
