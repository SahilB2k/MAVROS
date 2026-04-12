import React, { useState } from 'react'
import { Settings, Users, Play, BarChart, TrendingUp } from 'lucide-react'

function normaliseResults(data) {
    const raw = data.mavros ?? data.results ?? data
    const routes = (raw.routes ?? []).map((r, idx) => ({
        route_id: r.route_id ?? idx + 1,
        customers: r.customers ?? r.customer_list ?? [],
        cost: r.cost ?? r.total_cost ?? 0,
        load: r.load ?? r.current_load ?? 0,
        num_customers: r.num_customers ?? (r.customers?.length ?? 0),
    }))
    const depot = raw.depot ?? { id: 0, x: 0, y: 0 }
    const customers = raw.customers ?? []
    let ortools_baseline = null
    if (raw.ortools_baseline) {
        const ob = raw.ortools_baseline
        const obRoutes = (ob.routes ?? []).map((r, idx) => ({
            route_id: r.route_id ?? idx + 1,
            customers: r.customers ?? [],
            cost: r.cost ?? 0,
            num_customers: r.num_customers ?? (r.customers?.length ?? 0),
        }))
        ortools_baseline = {
            total_cost: ob.total_cost ?? ob.cost ?? 0,
            num_vehicles: ob.num_vehicles ?? obRoutes.length,
            solve_time: ob.solve_time ?? ob.time ?? 0,
            routes: obRoutes,
        }
    }
    return {
        depot, customers, routes,
        total_cost: raw.total_cost ?? raw.cost ?? 0,
        num_vehicles: raw.num_vehicles ?? routes.length,
        solve_time: raw.solve_time ?? raw.time ?? 0,
        feasible: raw.feasible ?? true,
        instance_name: raw.instance_name ?? '',
        is_mumbai: raw.is_mumbai ?? false,
        mumbai_meta: raw.mumbai_meta ?? null,
        ortools_baseline,
    }
}

const INSTANCES = [
    { value: 'data/c102.txt',            label: 'C102 — Clustered Layout' },
    { value: 'data/c101.txt',            label: 'C101 — Clustered Layout' },
    { value: 'data/r101.txt',            label: 'R101 — Random Distribution' },
    { value: 'data/rc101.txt',           label: 'RC101 — Mixed Pattern' },
    { value: 'data/mumbai_delivery.txt', label: '🇮🇳 Mumbai — Real-World Benchmark' },
]

const ConfigPanel = ({ setResults, setLoading, results, activeRoute, setActiveRoute }) => {
    const [instance, setInstance] = useState('data/c102.txt')
    const [customers, setCustomers] = useState(100)
    const [runComparison, setRunComparison] = useState(true)
    const [error, setError] = useState(null)

    const isMumbai = instance === 'data/mumbai_delivery.txt'

    const handleSolve = async () => {
        setLoading(true)
        setResults(null)
        setActiveRoute(null)
        setError(null)
        try {
            const response = await fetch('/api/solve', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    instance_file: instance,
                    max_customers: Number(customers),
                    run_comparison: runComparison && !isMumbai,
                }),
            })
            if (!response.ok) {
                const text = await response.text()
                throw new Error(`Server error ${response.status}: ${text.slice(0, 200)}`)
            }
            const data = await response.json()
            if (!data.success) throw new Error(data.error ?? 'Unknown server error')
            setResults(normaliseResults(data))
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="flex flex-col gap-6">
            <div className="glass-card p-8 flex flex-col gap-6">
                <div className="flex justify-between items-center border-b border-border pb-4">
                    <h2 className="font-outfit text-xl font-bold flex items-center gap-2">
                        <Settings size={20} className="text-primary-light" /> Configuration
                    </h2>
                    <span className="text-[10px] font-bold bg-primary/20 text-primary-light px-2 py-1 rounded border border-primary/30 uppercase">v1.0</span>
                </div>

                {/* Instance selector */}
                <div className="flex flex-col gap-2">
                    <label className="text-[10px] font-bold text-text-muted uppercase tracking-wider flex items-center gap-2">
                        <BarChart size={14} /> Problem Instance
                    </label>
                    <div className="relative group">
                        <select
                            value={instance}
                            onChange={(e) => setInstance(e.target.value)}
                            className="w-full bg-dark-bg/60 border border-border rounded-xl px-4 py-3.5 text-sm font-medium focus:outline-none focus:border-primary-light hover:bg-dark-bg/80 transition-all cursor-pointer appearance-none"
                        >
                            {INSTANCES.map(opt => (
                                <option key={opt.value} value={opt.value}>{opt.label}</option>
                            ))}
                        </select>
                    </div>
                    {isMumbai && (
                        <div className="text-[10px] text-secondary-light bg-secondary/10 border border-secondary/20 rounded-lg px-3 py-2 mt-1">
                            📍 100 real stops · Bhiwandi depot · 09:00–21:00 · Leaflet map
                        </div>
                    )}
                </div>

                {/* Customer count — hide for Mumbai (always 100) */}
                {!isMumbai && (
                    <div className="flex flex-col gap-2">
                        <div className="flex justify-between items-center">
                            <label className="text-[10px] font-bold text-text-muted uppercase tracking-wider flex items-center gap-2">
                                <Users size={14} /> Customers
                            </label>
                            <span className="text-xs font-bold text-primary-light bg-primary/10 px-2.5 py-1 rounded-lg">{customers}</span>
                        </div>
                        <input
                            type="range" min="25" max="100" step="25" value={customers}
                            onChange={(e) => setCustomers(e.target.value)}
                            className="w-full h-1.5 bg-gradient-to-r from-primary to-secondary rounded-lg appearance-none cursor-pointer accent-primary-light"
                        />
                        <div className="flex justify-between text-[10px] text-text-muted font-bold px-1">
                            <span>25</span><span>50</span><span>75</span><span>100</span>
                        </div>
                    </div>
                )}

                {/* OR-Tools toggle — hide for Mumbai */}
                {!isMumbai && (
                    <div className="flex items-center justify-between p-4 bg-dark-bg/60 border border-border rounded-xl hover:bg-dark-bg/80 transition-all">
                        <div className="flex flex-col gap-1">
                            <label className="text-sm font-bold text-text-primary flex items-center gap-2 cursor-pointer">
                                <TrendingUp size={16} className="text-secondary-light" /> Real-time OR-Tools Comparison
                            </label>
                            <span className="text-[10px] text-text-muted">Adds ~30s to solve time</span>
                        </div>
                        <input
                            type="checkbox" checked={runComparison}
                            onChange={(e) => setRunComparison(e.target.checked)}
                            className="w-5 h-5 accent-primary-light cursor-pointer"
                        />
                    </div>
                )}

                {/* Solve button */}
                <button
                    onClick={handleSolve}
                    className="w-full py-4 bg-gradient-to-r from-primary to-primary-light rounded-xl font-outfit font-bold text-white flex items-center justify-center gap-3 shadow-xl shadow-primary/30 hover:-translate-y-1 hover:shadow-primary/50 transition-all active:translate-y-0"
                >
                    <Play size={20} fill="currentColor" /> Solve Route
                </button>

                {error && (
                    <div className="p-4 bg-danger/10 border border-danger/30 rounded-xl text-xs text-danger font-mono whitespace-pre-wrap animate-in fade-in">
                        ⚠️ {error}
                    </div>
                )}

                {results && (
                    <div className="mt-4 pt-6 border-t border-border flex flex-col gap-6 animate-in fade-in slide-in-from-top-4 duration-500">
                        <h3 className="font-outfit text-sm font-bold text-text-primary uppercase tracking-tight">Solution Results</h3>
                        <div className="grid grid-cols-2 gap-3">
                            <StatCard label="Total Cost" value={results.total_cost.toFixed(2)} color="primary" />
                            <StatCard label="Vehicles" value={results.num_vehicles} color="secondary" />
                            <StatCard label="Solve Time" value={`${results.solve_time}s`} color="success" />
                            <div className={`p-4 bg-dark-bg/80 border rounded-xl flex flex-col items-center justify-center gap-1 ${results.feasible ? 'border-success/30' : 'border-danger/30'}`}>
                                <span className={`text-[10px] font-bold uppercase rounded-md px-2 py-0.5 ${results.feasible ? 'bg-success/10 text-success' : 'bg-danger/10 text-danger'}`}>
                                    {results.feasible ? 'Feasible' : 'Infeasible'}
                                </span>
                                <span className="text-[10px] font-bold text-text-muted uppercase tracking-wider">Status</span>
                            </div>
                        </div>
                        <div className="flex flex-col gap-3">
                            <h4 className="text-[10px] font-bold text-text-muted uppercase tracking-wider">Route Details</h4>
                            <div className="flex flex-col gap-2 max-h-64 overflow-y-auto pr-1">
                                {results.routes.map((route, idx) => (
                                    <button
                                        key={route.route_id}
                                        onClick={() => setActiveRoute(activeRoute === idx ? null : idx)}
                                        className={`flex justify-between items-center p-3.5 bg-dark-bg/80 border rounded-xl text-left transition-all hover:translate-x-1 ${activeRoute === idx ? 'border-primary-light bg-primary/10' : 'border-border'}`}
                                    >
                                        <div>
                                            <div className="text-sm font-bold">Route {route.route_id}</div>
                                            <div className="text-[10px] text-text-muted font-medium">
                                                {route.num_customers} stops • Load: {route.load}
                                            </div>
                                        </div>
                                        <div className="text-sm font-black text-primary-light">${route.cost.toFixed(2)}</div>
                                    </button>
                                ))}
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}

const StatCard = ({ label, value, color }) => {
    const colorMap = {
        primary:   'border-primary/40 text-primary-light bg-primary/5',
        secondary: 'border-secondary/40 text-secondary-light bg-secondary/5',
        success:   'border-success/40 text-success bg-success/5',
    }
    return (
        <div className={`p-4 border rounded-xl flex flex-col items-center justify-center transition-transform hover:-translate-y-1 ${colorMap[color]}`}>
            <span className="font-outfit text-xl font-black text-text-primary">{value}</span>
            <span className="text-[10px] font-bold text-text-muted uppercase tracking-wider">{label}</span>
        </div>
    )
}

export default ConfigPanel
