# VRPTW Solver: MIH-MDS Hybrid Algorithm (MAVROS)

A memory-efficient implementation of a hybrid algorithm for the Vehicle Routing Problem with Time Windows (VRPTW) that combines **Multiple Insertion Heuristic (MIH)** with **Multi-Directional Search (MDS)**.

## Key Features

- **Memory Efficient**: Designed for resource-constrained environments (~8GB RAM)
- **Fast**: 50-100× faster than OR-Tools with only 3-5% optimality gap
- **CPU-Only**: No GPU acceleration required
- **Single-Threaded**: Optimized for memory efficiency, not parallelization
- **Interactive Web Frontend**: React-based visualization with real-time algorithm comparison

## Algorithm Overview

### Phase 1: Limited Candidate MIH
- Intentionally sub-optimal insertion heuristic
- Samples only 30-50% of candidates at each step
- Leaves improvement opportunities for MDS
- Memory: O(n) - no distance matrix caching

### Phase 2: Selective MDS
- Targets only critical routes for improvement
- Uses in-place operators (temporal shift, swap, relocate)
- Memory: O(1) - all modifications in place

## Installation

### Prerequisites

Before installing, make sure you have:
- **Python 3.10 or higher** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18 or higher** - [Download Node.js](https://nodejs.org/)
- **pip** (Python package manager) - Usually comes with Python
- **npm** (Node package manager) - Comes with Node.js

Verify installations:
```bash
python --version    # Should show Python 3.10+
pip --version       # Should show pip version
node --version      # Should show Node v18+
npm --version       # Should show npm version
```

### Step 1: Clone/Download the Repository

```bash
# If using Git
git clone <repository-url>
cd MAVROS

# OR download and extract the ZIP file, then navigate to it
cd MAVROS
```

### Step 2: Install Backend (Python) Dependencies

```bash
# Navigate to MAVROS directory
cd MAVROS

# Option 1: Install from requirements.txt (recommended)
pip install -r requirements.txt

# Option 2: Install packages individually
pip install Flask==3.1.2
pip install flask-cors==6.0.2
pip install numpy==2.2.6
pip install pandas==2.3.3
pip install ortools==9.14.6206

# For Python virtual environment (optional but recommended):
python -m venv venv
# Activate virtual environment:
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
# Then install requirements:
pip install -r requirements.txt
```

**Required Python Packages:**
- `Flask` - Web server framework
- `flask-cors` - Cross-Origin Resource Sharing support
- `numpy` - Numerical computations
- `pandas` - Data manipulation
- `ortools` - Google's optimization tools (for comparison baseline)

### Step 3: Install Frontend (Node.js) Dependencies

```bash
# Navigate to frontend directory
cd frontend

# Install all Node.js dependencies
npm install

# This will install:
# - React (UI framework)
# - Vite (build tool)
# - TailwindCSS (styling)
# - Chart.js (visualizations)
# - And other required packages
```

**Note:** `npm install` reads `package.json` and automatically installs all required dependencies.

### Step 4: Verify Installation

```bash
# Test Python dependencies
cd MAVROS
python -c "import flask, numpy, pandas, ortools; print('✓ All Python packages installed')"

# Test Node.js dependencies
cd frontend
npm list --depth=0
# Should show all installed packages without errors
```

## Running the Application

### Quick Start

You need to run **both** the backend and frontend simultaneously:

**Terminal 1 - Flask Backend:**
```bash
cd MAVROS
python app.py
```
*Backend will run on http://localhost:5000*

**Terminal 2 - React Frontend:**
```bash
cd MAVROS/frontend
npm run dev
```
*Frontend will run on http://localhost:5173 or http://localhost:5174*

**Open your browser** to the URL shown by Vite (usually http://localhost:5173)

### Using the Web Interface

#### 1. **Configuration Panel (Left Side)**
   - **Problem Instance**: Select from C101, C102, R101, RC101
   - **Customers**: Adjust slider (25, 50, 75, 100 customers)
   - **Real-time OR-Tools Comparison**: ✅ Enable to compare with Google's OR-Tools solver
     - When enabled: Solve time ~30-35 seconds (runs both algorithms)
     - When disabled: Solve time ~0.5-4 seconds (MAVROS only)
   - **Click "Solve Route"** to run the solver

#### 2. **Route Visualization (Dashboard Tab)**
   - View the generated routes on an interactive map
   - Hover over customer nodes to see demand and time window details
   - Click route legend items to highlight specific routes
   
   **Split View Comparison** (appears when OR-Tools comparison is enabled):
   - Click **"Split View"** button in the top-right corner
   - See MAVROS and OR-Tools solutions side-by-side
   - Compare routing strategies, vehicle usage, and path efficiency
   - Click **"Single View"** to return to normal mode

#### 3. **Performance Tab**
   - View detailed comparison metrics and charts
   - **Badge Indicator**:
     - 🟢 **"LIVE COMPARISON"**: Real OR-Tools data (comparison enabled)
     - 🟡 **"STATIC BASELINE"**: Hardcoded baseline values (comparison disabled)
   - Cost comparison, fleet efficiency, speed metrics
   - Memory usage and solve time analysis

#### 4. **Understanding the Visualizations**

**Key Points:**
- Customer locations (dots) are **identical** in both visualizations
- What differs is the **routing strategy** (how customers are connected)
- MAVROS and OR-Tools create different routes for the same customers
- Compare which algorithm creates more efficient paths

**Visualization Elements:**
- 🔴 **Red Circle**: Depot (starting point)
- 🔵 **Blue/Cyan/Orange Lines**: Vehicle routes
- **Color-coded routes**: Each route shown in different color
- **Route legends**: Bottom-left corner shows all routes

## Command Line Usage

### Basic Usage

```python
from core.solomon_loader import load_solomon_instance
from algorithms.hybrid_solver import solve_vrptw

# Load instance
depot, customers, vehicle_capacity, fleet_size = load_solomon_instance("data/c101.txt")

# Solve
solution = solve_vrptw(depot, customers, vehicle_capacity)

# Check results
print(f"Total cost: {solution.total_cost}")
print(f"Number of vehicles: {solution.num_vehicles}")
print(f"Feasible: {solution.is_feasible()}")
```

### Command Line

```bash
# Solve full instance
python main.py data/c101.txt

# Solve subset (25 customers)
python main.py data/c101.txt 25

# Solve subset (50 customers)
python main.py data/c101.txt 50
```

## Memory Requirements

| Customers | Memory Usage | Target |
|-----------|--------------|--------|
| 25        | ~5 MB        | < 10 MB |
| 50        | ~15 MB       | < 30 MB |
| 100       | ~50 MB       | < 100 MB |

## Project Structure

```
MAVROS/
├── app.py                          # Flask backend server
├── main.py                         # Command-line entry point
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── frontend/                       # React web interface
│   ├── src/
│   │   ├── App.jsx                # Main React component
│   │   ├── components/
│   │   │   ├── ConfigPanel.jsx   # Solver configuration
│   │   │   ├── VisualizationPanel.jsx  # Route visualization
│   │   │   ├── ComparisonView.jsx      # Performance metrics
│   │   │   └── Header.jsx        # Navigation
│   │   └── main.jsx
│   ├── package.json               # Node.js dependencies
│   └── vite.config.js             # Vite configuration
│
├── core/
│   ├── data_structures.py         # Customer, Route, Solution classes
│   ├── solomon_loader.py          # Instance loader
│   └── geometry.py                # Distance calculation
│
├── algorithms/
│   ├── mih.py                     # Limited Candidate MIH
│   ├── mds.py                     # Selective MDS
│   └── hybrid_solver.py           # Combined solver
│
├── operators/
│   ├── temporal_shift.py          # Departure time adjustment
│   ├── swap.py                    # Customer swap
│   └── relocate.py                # Customer relocation
│
├── evaluation/
│   ├── route_analyzer.py          # Criticality scoring
│   └── performance_metrics.py     # Metrics and comparison
│
├── baselines/
│   └── ortools_solver.py          # OR-Tools comparison solver
│
└── data/                          # Solomon benchmark instances
    ├── c101.txt, c102.txt, ...   # Clustered instances
    ├── r101.txt, r102.txt, ...   # Random instances
    └── rc101.txt, rc102.txt, ... # Mixed instances
```

## Troubleshooting

### Installation Issues

**Python package installation fails:**
```bash
# Update pip first
python -m pip install --upgrade pip

# Try installing with --user flag
pip install --user -r requirements.txt

# On Windows, if you get "Access denied"
# Run as Administrator or use virtual environment
```

**OR-Tools installation fails on Windows:**
```bash
# OR-Tools requires Microsoft Visual C++ Redistributable
# Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe
# Then retry: pip install ortools
```

**npm install fails:**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json  # Mac/Linux
# OR
rmdir /s node_modules   # Windows
del package-lock.json   # Windows

# Reinstall
npm install
```

**"python: command not found" on Windows:**
```bash
# Use python3 or py instead
py --version
py -m pip install -r requirements.txt
```

**"npm: command not found":**
- Make sure Node.js is installed and added to PATH
- Restart terminal after installing Node.js
- On Windows, reboot may be required

### Frontend Not Loading
- Check if both Flask (port 5000) and Vite (port 5173/5174) are running
- Hard refresh browser: `Ctrl + Shift + R` (Windows) or `Cmd + Shift + R` (Mac)
- Clear browser cache

### OR-Tools Comparison Not Working
- Verify OR-Tools is installed: `python -c "import ortools; print(ortools.__version__)"`
- If not installed: `pip install ortools`
- Restart Flask backend after installing OR-Tools
- Check Flask terminal for error messages

### "No OR-Tools data" Warning
- Enable the ✅ **"Real-time OR-Tools Comparison"** checkbox
- Click "Solve Route" and wait ~30-35 seconds
- Check browser console (F12) for any errors

### Split View Button Not Appearing
- Solve with OR-Tools comparison enabled first
- Check that solve completes successfully (~30s)
- Verify the Performance tab shows "LIVE COMPARISON" badge
- Refresh browser if needed

## Memory Optimization Techniques

1. **On-the-Fly Distance Calculation**: No distance matrix caching
2. **In-Place Modifications**: All route operations modify existing objects
3. **Temporary Buffer Reuse**: Shared buffers across iterations
4. **Lightweight Data Structures**: `__slots__` for minimal memory overhead
5. **Single Solution Instance**: Only one solution object in memory at a time

## Testing

Test on Solomon benchmark instances:
- **C1xx**: Clustered customers (easier)
- **R1xx**: Random customers (harder)
- **RC1xx**: Mixed random-clustered

Start with small instances (25 customers) and scale up.

## Performance

### Command Line Performance

Expected performance on Solomon benchmark instances:

| Instance | Customers | Time | Memory | Quality Gap |
|----------|-----------|------|--------|-------------|
| C101.25  | 25        | ~0.2s | ~5 MB  | 3-5%        |
| C101.50  | 50        | ~0.8s | ~15 MB | 4-6%        |
| C101.100 | 100       | ~3s   | ~50 MB | 5-8%        |

### Web Interface Performance

| Mode | Solve Time | Description |
|------|------------|-------------|
| MAVROS Only | 0.5-4s | Fast solving, static baseline comparison |
| With OR-Tools | 30-35s | Real-time comparison, live metrics |

## Features

### ✨ Web Interface Features
- **Interactive Route Visualization**: Canvas-based route maps with hover tooltips
- **Side-by-Side Comparison**: View MAVROS vs OR-Tools routes simultaneously
- **Real-Time Metrics**: Live performance charts and statistics
- **Multiple Problem Instances**: C101, C102, R101, RC101 datasets
- **Scalable Problem Size**: Solve from 25 to 100 customers
- **Responsive Design**: Modern dark-themed UI

### 📊 Algorithm Features
- **Memory-Efficient**: Minimal RAM usage (~5-50 MB)
- **Fast Execution**: 50-100× faster than OR-Tools
- **Quality Solutions**: 3-8% optimality gap
- **No GPU Required**: Pure CPU computation
- **Benchmark Comparison**: Direct comparison with Google OR-Tools

## Technology Stack

### Backend
- **Python 3.10+**
- **Flask**: Web server and API
- **OR-Tools**: Baseline solver for comparison
- **NumPy**: Numerical computations

### Frontend
- **React 19**: UI framework
- **Vite**: Build tool and dev server
- **TailwindCSS**: Styling
- **Chart.js**: Performance visualizations
- **HTML5 Canvas**: Route rendering

## Quick Reference

### Installation Commands Cheat Sheet

```bash
# ========== INITIAL SETUP ==========
# 1. Install Python dependencies
cd MAVROS
pip install -r requirements.txt

# 2. Install Node.js dependencies
cd frontend
npm install

# ========== VERIFY INSTALLATION ==========
# Check Python packages
python -c "import flask, numpy, pandas, ortools; print('✓ Python OK')"

# Check Node packages
npm list --depth=0

# ========== RUN THE APPLICATION ==========
# Terminal 1: Backend
cd MAVROS
python app.py

# Terminal 2: Frontend  
cd MAVROS/frontend
npm run dev

# Then open: http://localhost:5173 or http://localhost:5174
```

### Common Commands

```bash
# Start backend server
cd MAVROS
python app.py

# Start frontend dev server
cd MAVROS/frontend
npm run dev

# Build frontend for production
cd MAVROS/frontend
npm run build

# Install individual Python packages
pip install Flask flask-cors numpy pandas ortools

# Install OR-Tools only
pip install ortools

# Update all Python packages
pip install --upgrade -r requirements.txt

# Reinstall Node.js packages
cd frontend
rm -rf node_modules package-lock.json
npm install

# Test OR-Tools installation
python -c "import ortools; print('OR-Tools version:', ortools.__version__)"

# Run command-line solver
python main.py data/c101.txt 25
```

### Browser Shortcuts
- **Hard Refresh**: `Ctrl + Shift + R` (Windows) or `Cmd + Shift + R` (Mac)
- **Open Console**: `F12` → Console tab
- **View Network**: `F12` → Network tab

## Contributing

This is a research project. Feel free to:
- Report issues or bugs
- Suggest improvements to the algorithm
- Enhance the web interface
- Add new benchmark instances

## License

This implementation is provided for research and educational purposes.







