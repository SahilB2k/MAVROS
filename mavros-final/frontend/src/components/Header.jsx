import React, { useState, useEffect } from 'react'
import { ShieldCheck, BarChart3, LayoutDashboard, FileText, Activity } from 'lucide-react'

const Header = ({ view, setView }) => {
    const [apiStatus, setApiStatus] = useState(null) // null = unchecked, true = online, false = offline

    // Ping the backend when API Status view is opened
    useEffect(() => {
        if (view === 'api') {
            setApiStatus(null)
            fetch('/api/instances')
                .then(r => r.ok ? r.json() : Promise.reject())
                .then(data => setApiStatus({ online: true, instances: data.instances || [] }))
                .catch(() => setApiStatus({ online: false, instances: [] }))
        }
    }, [view])

    return (
        <header className="sticky top-0 z-50 bg-dark-bg/70 backdrop-blur-xl border-b border-border py-4">
            <div className="container flex justify-between items-center">
                {/* Logo */}
                <div className="flex items-center gap-4 cursor-pointer" onClick={() => setView('dashboard')}>
                    <div className="w-12 h-12 bg-gradient-to-br from-primary to-secondary rounded-xl flex items-center justify-center shadow-lg shadow-primary/20 hover:-translate-y-0.5 transition-transform">
                        <ShieldCheck className="text-white" size={26} />
                    </div>
                    <div>
                        <h1 className="font-outfit text-2xl font-extrabold bg-gradient-to-r from-primary-light to-secondary-light bg-clip-text text-transparent tracking-tight">
                            MAVROS
                        </h1>
                        <p className="text-[10px] text-text-muted font-semibold uppercase tracking-wider">
                            Intelligent Route Optimization
                        </p>
                    </div>
                </div>

                {/* Nav — 4 items, no duplicates, no dead links */}
                <nav className="flex items-center gap-6">
                    <NavBtn
                        active={view === 'dashboard'}
                        onClick={() => setView('dashboard')}
                        icon={<LayoutDashboard size={16} />}
                        label="Dashboard"
                    />
                    <NavBtn
                        active={view === 'comparison'}
                        onClick={() => setView('comparison')}
                        icon={<BarChart3 size={16} />}
                        label="Comparison"
                    />
                    <NavBtn
                        active={view === 'paper'}
                        onClick={() => setView('paper')}
                        icon={<FileText size={16} />}
                        label="Paper Mode"
                    />
                    <NavBtn
                        active={view === 'api'}
                        onClick={() => setView('api')}
                        icon={<Activity size={16} />}
                        label="API Status"
                    />
                </nav>
            </div>

            {/* API Status inline panel (shown when view === 'api') */}
            {view === 'api' && (
                <div className="container mt-4">
                    <ApiStatusPanel status={apiStatus} />
                </div>
            )}
        </header>
    )
}

const NavBtn = ({ active, onClick, icon, label }) => (
    <button
        onClick={onClick}
        className={`flex items-center gap-2 text-sm font-medium transition-colors ${
            active ? 'text-primary-light' : 'text-text-secondary hover:text-primary-light'
        }`}
    >
        {icon} {label}
    </button>
)

const ApiStatusPanel = ({ status }) => {
    if (status === null) {
        return (
            <div className="flex items-center gap-3 p-4 bg-dark-card border border-border rounded-xl text-sm text-text-muted animate-pulse">
                <span className="w-2 h-2 rounded-full bg-warning"></span>
                Checking backend connection…
            </div>
        )
    }

    return (
        <div className={`flex flex-wrap items-start gap-6 p-4 bg-dark-card border rounded-xl text-sm ${status.online ? 'border-success/30' : 'border-danger/30'}`}>
            <div className="flex items-center gap-2">
                <span className={`w-2.5 h-2.5 rounded-full ${status.online ? 'bg-success animate-pulse' : 'bg-danger'}`}></span>
                <span className={`font-bold ${status.online ? 'text-success' : 'text-danger'}`}>
                    Backend {status.online ? 'Online' : 'Offline'}
                </span>
            </div>

            {status.online && (
                <>
                    <div className="text-text-muted">
                        <span className="text-[10px] uppercase tracking-wider block font-bold text-text-muted mb-1">Endpoint</span>
                        <code className="text-primary-light text-xs font-mono">POST /api/solve</code>
                    </div>
                    <div className="text-text-muted">
                        <span className="text-[10px] uppercase tracking-wider block font-bold text-text-muted mb-1">Instances Available</span>
                        <span className="text-text-primary font-bold">{status.instances.length}</span>
                    </div>
                    <div className="text-text-muted">
                        <span className="text-[10px] uppercase tracking-wider block font-bold text-text-muted mb-1">Response Shape</span>
                        <code className="text-[10px] font-mono text-secondary-light">
                            {`{ depot, customers, routes, ortools_baseline }`}
                        </code>
                    </div>
                </>
            )}

            {!status.online && (
                <p className="text-text-muted text-xs">
                    Cannot reach <code className="text-danger font-mono">/api/instances</code>. Make sure the Flask server is running on port 5000.
                </p>
            )}
        </div>
    )
}

export default Header
