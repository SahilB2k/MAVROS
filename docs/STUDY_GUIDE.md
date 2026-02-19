# MAVROS Algorithm - Study Guide & Reading Sequence

## 📚 Recommended Study Flow

Follow this sequence to understand the algorithm from ground up:

---

## Phase 1: Foundation (Data Structures) ⏱️ 1-2 hours

### 1. `core/data_structures.py` 
**What to focus on:**
- **Customer class** (lines 1-50): Basic data holder
- **Route class** (lines 100-400):
  - `insert_inplace()`: How customers are added
  - `_recalculate_from()`: How time windows are updated
  - `calculate_cost_inplace()`: Cost calculation
  - `is_feasible()`: Constraint checking
  - `get_move_delta_cost()`: Delta cost evaluation (KEY optimization)
- **Solution class** (lines 650-750):
  - `update_cost()`: Total cost calculation
  - `_recalculate_penalized_cost()`: Vehicle penalty (lines 681-696)

**Why start here:** Everything else builds on these classes.

**Key takeaway:** Understand how a route stores customers, calculates arrival times, and checks feasibility.

---

## Phase 2: Construction Algorithm ⏱️ 2-3 hours

### 2. `algorithms/mih.py` (Now called Parallel Savings)
**What to focus on:**
- `calculate_savings()` (lines 24-76): The time-aware savings formula
- `parallel_savings_construction()` (lines 112-222): Main algorithm
  - Step 1: Initial routes (lines 134-139)
  - Step 2: Calculate savings (lines 141-151)
  - Step 3: Merge routes (lines 157-202)
- `_post_process_fleet_bfd()` (lines 225-345): Fleet reduction

**Study with:** Read `docs/MIH_MATHEMATICAL_GUIDE.md` in parallel

**Key takeaway:** How the initial solution is built using Clarke-Wright savings.

---

## Phase 3: Local Search Operators ⏱️ 3-4 hours

Study these in order (simple → complex):

### 3. `operators/intra_route_2opt.py`
**What to learn:** 
- How reversing a segment improves routes
- Best-improvement with lookahead (lines 35-106)

### 4. `operators/or_opt.py`
**What to learn:**
- Moving segments (1-4 customers) within a route
- Segment length selection (lines 31-115)

### 5. `operators/inter_route_2opt_star.py`
**What to learn:**
- Swapping route tails between two routes
- Delta cost calculation (no deepcopy!)
- Route pair prioritization

### 6. `operators/cross_exchange.py`
**What to learn:**
- Swapping segments between routes
- Best-improvement strategy
- Feasibility checking

### 7. `operators/route_merge.py`
**What to learn:**
- `merge_underfilled_routes()`: Spatial clustering
- Utilization-based merging

**Key takeaway:** Each operator makes a specific type of move. Together they form a powerful toolkit.

---

## Phase 4: Meta-Heuristic Framework ⏱️ 4-5 hours

### 8. `algorithms/mds.py` (THE BIG ONE)
**Study sections in this order:**

#### Part A: Helper Functions (lines 25-207)
- `aggressive_route_merging()`: Fleet reduction logic
- `enhanced_ejection_chain()`: Multi-depth customer redistribution
- `smart_route_selection_for_elimination()`: Which routes to target

#### Part B: Main Loop (lines 210-453)
- **Initialization** (lines 221-243): Parameters setup
- **Phase 1: Fleet Reduction** (lines 260-330):
  - How ejection chains work
  - When to stop reducing
- **Phase 2: Cost Optimization** (lines 332-430):
  - Simulated Annealing logic
  - LNS (Destroy/Repair)
  - Operator selection
  - Temperature cooling/reheating

**Study with:** Read `docs/flowchart_detailed.md` to visualize the flow

**Key takeaway:** How SA, LNS, and local search work together to escape local optima.

---

## Phase 5: Orchestration ⏱️ 1 hour

### 9. `algorithms/hybrid_solver.py`
**What to focus on:**
- `solve_vrptw_with_stats()` (lines 70-180): The main coordinator
  - Phase 1: Construction (MIH)
  - Phase 2: Consolidation (Merging)
  - Phase 3: MDS Optimization
  - Phase 4: Final polishing

**Key takeaway:** How all pieces fit together in a 4-phase pipeline.

---

## Phase 6: Entry Point & Comparison ⏱️ 30 min

### 10. `main.py`
**What to focus on:**
- `run_experiment()`: How instances are loaded
- Command-line arguments
- Performance metrics calculation

### 11. `baselines/ortools_solver.py`
**What to focus on:**
- How OR-Tools solves the same problem
- Why your algorithm is faster

---

## 📊 Quick Reference Card

| File | Purpose | Complexity | Time to Study |
|------|---------|------------|---------------|
| `data_structures.py` | Foundation | ⭐⭐ | 1-2h |
| `mih.py` | Construction | ⭐⭐⭐ | 2-3h |
| `intra_route_2opt.py` | Local Search | ⭐⭐ | 30m |
| `or_opt.py` | Local Search | ⭐⭐ | 30m |
| `inter_route_2opt_star.py` | Local Search | ⭐⭐⭐ | 1h |
| `cross_exchange.py` | Local Search | ⭐⭐⭐ | 1h |
| `route_merge.py` | Fleet Reduction | ⭐⭐⭐ | 1h |
| **`mds.py`** | **Meta-Heuristic** | **⭐⭐⭐⭐⭐** | **4-5h** |
| `hybrid_solver.py` | Orchestration | ⭐⭐ | 1h |
| `main.py` | Entry | ⭐ | 30m |

**Total Study Time:** ~15-20 hours for deep understanding

---

## 💡 Study Tips

### For Each File:

1. **First Pass (Skim):**
   - Read function names and docstrings
   - Identify main flow
   - Note what you don't understand

2. **Second Pass (Deep Dive):**
   - Read line-by-line
   - Trace through with a small example (3-5 customers)
   - Use debugger or print statements

3. **Third Pass (Connect):**
   - How does this fit into the bigger picture?
   - What would happen if I changed this parameter?
   - Why did the developer make this choice?

### Use Your Documentation:

- **`MIH_MATHEMATICAL_GUIDE.md`**: Study while reading `mih.py`
- **`flowchart_detailed.md`**: Open while reading `mds.py`
- **`ALGORITHM_EXPLAINED.md`**: For high-level understanding

### Active Learning:

1. **Modify and Test:**
   ```bash
   # Change a parameter in mds.py
   # Line 231: Change cooling rate from 0.93 to 0.90
   python main.py data/c101.txt 25
   # See how results change!
   ```

2. **Add Debug Prints:**
   ```python
   # In mds.py, line 320
   print(f"Ejection chain: Trying to eliminate route {r_idx}, size {len(route.customer_ids)}")
   ```

3. **Draw Diagrams:**
   - Sketch how 2-opt* works on paper
   - Draw the SA temperature curve
   - Visualize customer positions

---

## 🎯 Fast Track (If You're in a Hurry)

**Minimum path to understand the algorithm (6-8 hours):**

1. **`data_structures.py`** - Route class only (1h)
2. **`mih.py`** - Skim main function (1h)
3. **`intra_route_2opt.py`** - Understand one operator (30m)
4. **`mds.py`** - Focus on main loop only (3h)
5. **`hybrid_solver.py`** - Read solve_vrptw_with_stats (1h)
6. **Read all docs/** (1h)

---

## 🚀 Advanced Topics (Optional)

Once you've mastered the basics:

### Performance Deep Dive:
- `evaluation/performance_metrics.py`: Benchmarking
- Memory profiling techniques
- Time complexity analysis

### Visualization:
- `app.py`: Flask backend
- Frontend React components

### Alternative Approaches:
- `operators/ejection_chain.py`: Original ejection implementation
- Compare with your enhanced version in `mds.py`

---

## ❓ When You Get Stuck

1. **Use AI Tools** (see `AI_TOOLS_GUIDE.md`):
   - Paste the confusing function into Google AI Studio
   - Ask: "Explain this function with a concrete example"

2. **Run Small Examples:**
   ```bash
   # Test with tiny instance
   python main.py data/c101.txt 10
   ```

3. **Add Assertions:**
   ```python
   assert len(solution.routes) > 0, "No routes created!"
   assert all(route.is_feasible() for route in solution.routes), "Infeasible route!"
   ```

---

## 📈 Progress Tracker

Copy this checklist to track your progress:

```markdown
## Study Progress

### Phase 1: Foundation
- [ ] data_structures.py - Customer class
- [ ] data_structures.py - Route class
- [ ] data_structures.py - Solution class

### Phase 2: Construction
- [ ] mih.py - Savings calculation
- [ ] mih.py - Main algorithm
- [ ] MIH_MATHEMATICAL_GUIDE.md

### Phase 3: Operators
- [ ] intra_route_2opt.py
- [ ] or_opt.py
- [ ] inter_route_2opt_star.py
- [ ] cross_exchange.py
- [ ] route_merge.py

### Phase 4: Meta-Heuristic
- [ ] mds.py - Helper functions
- [ ] mds.py - Fleet reduction phase
- [ ] mds.py - Cost optimization phase
- [ ] flowchart_detailed.md

### Phase 5: Integration
- [ ] hybrid_solver.py
- [ ] main.py

### Phase 6: Understanding
- [ ] Can explain the algorithm to someone else
- [ ] Can modify parameters and predict impact
- [ ] Understand why it beats OR-Tools
```

Good luck! Start with `data_structures.py` and work your way up! 🚀
