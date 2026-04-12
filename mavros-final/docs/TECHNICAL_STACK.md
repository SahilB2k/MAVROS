# MAVROS Project - Technical Stack & Methods

## 1. Core Languages & Frameworks
- **Language**: Python 3.9+ (Core Solver Logic)
- **Backend Framework**: Flask (REST API for solver interaction)
- **Frontend Framework**: React.js + Vite (Visualization UI)
- **Styling**: TailwindCSS (Modern UI components)

## 2. Core Algorithmic Framework
**Hybrid MIH-MDS (Modified Insertion Heuristic + Multi-Directional Search)**
A custom-engineered metaheuristic designed to outperform standard industrial solvers.

### A. Construction Phase (Initial Solution)
- **Parallel Modified Insertion Heuristic (MIH)**: Constructs routes in parallel to maximize utilization.
- **Regret-Based Insertion**: Selects customers based on the "regret" of not inserting them in their best position.
- **Time-Window Sorting**: Pre-sorts customers by urgency (deadline) to ensure feasibility.

### B. Meta-Heuristic Search Strategy
- **Multi-Directional Search (MDS)**: Alternates between feasible and infeasible search spaces (though currently strictly feasible).
- **Simulated Annealing (SA)**:
  - *Adaptive Cooling*: Reduces temperature dynamically.
  - *Reheating*: Resets temperature when stuck in local optima.
- **Large Neighborhood Search (LNS)**:
  - *Destroy*: Randomly removes 20-40% of customers.
  - *Repair*: Re-inserts using greedy/regret heuristics.

## 3. Advanced Optimization Techniques
- **Aggressive Fleet Reduction**: 
  - Dynamic penalty function adds massive cost (+5000) per vehicle.
  - *Interleaved Route Merging*: Attempts to merge small routes after *every* iteration.
- **Ejection Chains**: 
  - Adaptive depth (3-5 levels) recursion to forcefully unseat customers from target routes.
- **Zero-Copy Performance**: 
  - **In-Place Modifications**: All operators modify a single solution object.
  - **Delta Cost Evaluation**: Calculates $O(1)$ cost change instead of $O(N)$ full Recalculation.
- **Spatial Pruning**: 
  - Uses K-Nearest Neighbors (K=15-40) to limit search moves to nearby candidates.

## 4. Local Search Operators
*Implemented from scratch in pure Python for maximum learning and control:*

| Operator | Type | Description |
| :--- | :--- | :--- |
| **Intra-Route 2-Opt** | Internal | Untangles crossing paths within a route. |
| **Or-Opt** | Internal | Moves segments (len 1-4) within a route. |
| **Relocate** | Internal | Moves a single customer to a better position. |
| **Inter-Route 2-Opt*** | Exchange | Swaps tails of two routes to combine them. |
| **Cross-Exchange** | Exchange | Swaps segments between two different routes. |
| **Inter-Route Relocate** | Transfer | Moves a customer from Route A to Route B. |

## 5. External Libraries & Tools
- **OR-Tools (Google)**: Used as the baseline for performance benchmarking.
- **Matplotlib/Seaborn**: Static metric plotting and analysis.
- **Plotly.js** (Frontend): Interactive route visualization on maps.
- **Pytest**: Backend unit testing.
