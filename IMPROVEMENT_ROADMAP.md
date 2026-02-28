# MAVROS Gap Improvement Roadmap 🚀

**Goal:** Reduce average gap from **4.53% → < 3%** for stronger publication

**Critical Target:** Reduce C1 gap from **13.18% → < 8%**

---

## CURRENT PERFORMANCE ANALYSIS

### Gap Breakdown by Series
```
C1:  13.18% ❌ CRITICAL - Needs major improvement
RC1:  5.17% ⚠️  MEDIUM - Should improve to < 4%
R1:   4.70% ⚠️  MEDIUM - Should improve to < 3%
C2:   1.98% ✅ GOOD - Keep optimizing
RC2:  1.58% ✅ GOOD - Keep optimizing  
R2:   0.83% ✅ EXCELLENT - Already great
```

### Root Cause Analysis

**Why C1 fails (13.18% gap):**
1. **Tight time windows** → Few feasible moves in local search
2. **Clustered customers** → Early commitment to poor clusters
3. **No time slack awareness** → Operators ignore time window tightness
4. **Sequential construction** → No look-ahead for time feasibility

---

## IMPROVEMENT STRATEGY (3 PHASES)

### 📊 **Phase 1: Quick Wins (2-3 days, 2-4% improvement)**

These are **low-risk, high-impact** changes that don't require major rewrites.

#### 1.1 Time Window Slack-Aware Operators ⭐ **HIGHEST PRIORITY**

**Problem:** MDS operators don't consider time window tightness

**Solution:** Weight moves by time slack

```python
# File: operators/local_search.py

def calculate_time_slack(route, customer_idx):
    """Calculate how much time flexibility a customer has"""
    customer = route[customer_idx]
    
    # Forward slack: latest_time - current_arrival
    forward_slack = customer['time_window'][1] - customer['arrival_time']
    
    # Backward slack: Check if can arrive later
    if customer_idx < len(route) - 1:
        next_customer = route[customer_idx + 1]
        max_departure = next_customer['time_window'][1] - \
                       travel_time(customer, next_customer)
        backward_slack = max_departure - customer['arrival_time']
    else:
        backward_slack = customer['time_window'][1] - customer['arrival_time']
    
    return min(forward_slack, backward_slack)

def slack_aware_two_opt(route1, route2):
    """Two-opt that prefers moves with high time slack"""
    best_delta = 0
    best_move = None
    
    for i in range(len(route1)):
        for j in range(len(route2)):
            delta = calculate_delta(route1, route2, i, j)
            
            if delta < 0:  # Improvement found
                # Calculate time slack of affected customers
                slack1 = calculate_time_slack(route1, i)
                slack2 = calculate_time_slack(route2, j)
                
                # Priority: high slack + good cost improvement
                score = delta - 0.1 * (slack1 + slack2)  # Penalize low slack
                
                if score < best_delta:
                    best_delta = score
                    best_move = (i, j)
    
    return best_move
```

**Expected improvement:** C1 gap 13.18% → ~10% (3% reduction)

**Implementation time:** 3-4 hours

---

#### 1.2 Adaptive Parameters for C1 Instances ⭐ **EASY WIN**

**Problem:** Same parameters for all instance types

**Solution:** Detect instance type and adjust

```python
# File: algorithms/hybrid_solver.py

def detect_instance_type(customers):
    """Detect if instance is C1-type (tight time windows)"""
    time_windows = [c['time_window'][1] - c['time_window'][0] 
                   for c in customers]
    avg_window = sum(time_windows) / len(time_windows)
    
    # C1 has very tight windows (typically < 100)
    # R1/RC1 have wider windows (typically 100-200)
    # C2/R2/RC2 have very wide windows (typically > 500)
    
    if avg_window < 120:
        return "TIGHT"  # C1, R1, RC1
    elif avg_window < 400:
        return "MEDIUM"
    else:
        return "LOOSE"  # C2, R2, RC2

def solve(instance):
    instance_type = detect_instance_type(instance['customers'])
    
    if instance_type == "TIGHT":
        # C1-specific parameters
        config = {
            'candidate_k': 7,           # More candidates (default: 5)
            'alpha_vehicle': 2000,      # Higher vehicle penalty (default: 1000)
            'mds_iterations': 150,      # More iterations (default: 100)
            'force_dissolve_threshold': 0.8,  # More aggressive (default: 0.5)
            'time_slack_weight': 0.3    # NEW: Weight for time slack
        }
    elif instance_type == "MEDIUM":
        config = {
            'candidate_k': 5,
            'alpha_vehicle': 1000,
            'mds_iterations': 100,
            'force_dissolve_threshold': 0.5,
            'time_slack_weight': 0.1
        }
    else:  # LOOSE
        config = {
            'candidate_k': 5,
            'alpha_vehicle': 800,
            'mds_iterations': 80,
            'force_dissolve_threshold': 0.3,
            'time_slack_weight': 0.0
        }
    
    return hybrid_solve(instance, config)
```

**Expected improvement:** C1 gap 13.18% → ~11% (2% reduction)

**Implementation time:** 1-2 hours

---

#### 1.3 Enhanced Initial Solution for C1 ⭐ **MEDIUM PRIORITY**

**Problem:** BFD post-process may be too aggressive on C1

**Solution:** Add time-aware Best-Fit Decreasing

```python
# File: algorithms/mih.py

def time_aware_bfd(routes, capacity, depot):
    """BFD that respects time window tightness"""
    
    # Sort routes by total time slack (ascending)
    def route_time_slack(route):
        return sum(c['time_window'][1] - c['arrival_time'] 
                  for c in route)
    
    routes_sorted = sorted(routes, key=route_time_slack)
    
    merged_routes = []
    
    for route in routes_sorted:
        merged = False
        
        # Try to merge into existing routes (by time slack similarity)
        for target in merged_routes:
            if can_merge_time_aware(target, route, capacity):
                target.extend(route)
                target = optimize_route_times(target, depot)
                merged = True
                break
        
        if not merged:
            merged_routes.append(route)
    
    return merged_routes

def can_merge_time_aware(route1, route2, capacity):
    """Check if merge is feasible with time window consideration"""
    
    # Check capacity
    if sum(c['demand'] for c in route1 + route2) > capacity:
        return False
    
    # Try all insertion positions
    best_position = None
    min_time_violation = float('inf')
    
    for i in range(len(route1) + 1):
        new_route = route1[:i] + route2 + route1[i:]
        violation = calculate_time_violations(new_route)
        
        if violation == 0:  # Feasible
            return True
        elif violation < min_time_violation:
            min_time_violation = violation
            best_position = i
    
    # Allow small violations if time slack is high
    avg_slack = sum(c.get('time_slack', 0) for c in route1 + route2) / len(route1 + route2)
    
    if avg_slack > 50 and min_time_violation < 10:
        return True  # Optimistic merge, repair later
    
    return False
```

**Expected improvement:** C1 gap 13.18% → ~10.5% (2.5% reduction)

**Implementation time:** 4-5 hours

---

### 📊 **Phase 2: Medium Improvements (5-7 days, 3-5% improvement)**

#### 2.1 Implement Slack-Based Relocate Operator ⭐⭐

**Problem:** Relocate operator doesn't prioritize time-critical customers

**Solution:** Relocate customers with low slack first

```python
# File: operators/relocate.py

def slack_based_relocate(routes):
    """Relocate customers starting with tightest time windows"""
    
    # Build priority list: customers with low time slack
    candidates = []
    for route_idx, route in enumerate(routes):
        for cust_idx, customer in enumerate(route):
            slack = calculate_time_slack(route, cust_idx)
            candidates.append({
                'route': route_idx,
                'position': cust_idx,
                'customer': customer,
                'slack': slack,
                'priority': 1.0 / (slack + 1)  # Lower slack = higher priority
            })
    
    # Sort by priority (low slack first)
    candidates.sort(key=lambda x: x['priority'], reverse=True)
    
    improvements = []
    
    for cand in candidates[:50]:  # Top 50 tight customers
        # Try relocating to all other routes
        source_route = routes[cand['route']]
        
        for target_idx, target_route in enumerate(routes):
            if target_idx == cand['route']:
                continue
            
            # Try all positions in target route
            for pos in range(len(target_route) + 1):
                delta = evaluate_relocate(
                    source_route, cand['position'],
                    target_route, pos
                )
                
                if delta < -0.01:  # Improvement found
                    improvements.append({
                        'source_route': cand['route'],
                        'source_pos': cand['position'],
                        'target_route': target_idx,
                        'target_pos': pos,
                        'delta': delta
                    })
    
    # Apply best improvement
    if improvements:
        best = min(improvements, key=lambda x: x['delta'])
        apply_relocate(routes, best)
        return True
    
    return False
```

**Expected improvement:** Overall gap 4.53% → ~3.5% (1% reduction)

**Implementation time:** 1 day

---

#### 2.2 Time Window Repair Operator ⭐⭐⭐ **HIGH IMPACT**

**Problem:** No mechanism to fix time window violations after moves

**Solution:** Add repair operator that fixes violations

```python
# File: operators/repair.py

def repair_time_windows(route, depot):
    """Fix time window violations in a route"""
    
    violations = identify_violations(route)
    
    if not violations:
        return route, True
    
    # Strategy 1: Reorder customers to reduce violations
    improved_route = time_oriented_reorder(route, depot)
    
    if not has_violations(improved_route):
        return improved_route, True
    
    # Strategy 2: Split route if violations persist
    if len(route) > 4:
        split_routes = split_by_time_clusters(route, depot)
        return split_routes, False  # Needs route splitting
    
    # Strategy 3: Remove most problematic customers (last resort)
    return route, False

def time_oriented_reorder(route, depot):
    """Reorder to minimize time violations while keeping cost reasonable"""
    
    # Sort by time window opening time
    sorted_by_time = sorted(route, key=lambda c: c['time_window'][0])
    
    # Try insertion in time-sorted order
    new_route = []
    current_time = depot['time_window'][0]
    
    for customer in sorted_by_time:
        # Find best insertion position
        best_pos = find_best_time_position(new_route, customer, current_time)
        new_route.insert(best_pos, customer)
        current_time = update_times(new_route, depot)
    
    return new_route
```

**Expected improvement:** C1 gap 13.18% → ~9% (4% reduction)

**Implementation time:** 2 days

---

#### 2.3 Extended Multi-Start with Diversification ⭐

**Problem:** Multi-start has minimal impact (1.8% improvement rate)

**Solution:** Add diversification to initial solutions

```python
# File: algorithms/multi_start.py

def diversified_multi_start(instance, n_starts=5):
    """Multi-start with diverse initial solutions"""
    
    solutions = []
    
    for run in range(n_starts):
        # Strategy for diversification
        if run == 0:
            # Standard run
            config = default_config()
        elif run == 1:
            # Time-priority run
            config = time_priority_config()
        elif run == 2:
            # Distance-priority run
            config = distance_priority_config()
        elif run == 3:
            # Random seed variation
            config = default_config()
            random.seed(run * 1000)
        else:
            # Hybrid strategy
            config = mixed_config()
        
        solution = solve_with_config(instance, config)
        solutions.append(solution)
    
    return min(solutions, key=lambda s: s['cost'])

def time_priority_config():
    """Config that prioritizes time window feasibility"""
    return {
        'candidate_k': 10,
        'alpha_vehicle': 1500,
        'insertion_criterion': 'time_slack',  # NEW
        'construction_strategy': 'sequential_time'  # NEW
    }

def distance_priority_config():
    """Config that prioritizes distance minimization"""
    return {
        'candidate_k': 3,
        'alpha_vehicle': 800,
        'insertion_criterion': 'distance',
        'construction_strategy': 'nearest_neighbor'
    }
```

**Expected improvement:** Overall gap 4.53% → ~4.0% (0.5% reduction)

**Implementation time:** 1 day

---

### 📊 **Phase 3: Advanced Improvements (1-2 weeks, 4-6% improvement)**

#### 3.1 Adaptive Large Neighborhood Search (ALNS) ⭐⭐⭐⭐

**This is the gold standard for VRPTW**

**Impact:** Could reduce C1 gap from 13.18% → 5-7%

```python
# File: algorithms/alns.py

class ALNS:
    """Adaptive Large Neighborhood Search for VRPTW"""
    
    def __init__(self):
        self.destroy_operators = [
            random_removal,
            worst_removal,
            shaw_removal,          # Removes similar customers
            time_oriented_removal  # NEW: Removes by time clusters
        ]
        
        self.repair_operators = [
            greedy_insertion,
            regret_insertion,
            time_slack_insertion   # NEW: Inserts by slack priority
        ]
        
        # Operator weights (adaptive)
        self.destroy_weights = [1.0] * len(self.destroy_operators)
        self.repair_weights = [1.0] * len(self.repair_operators)
    
    def solve(self, initial_solution, iterations=1000):
        current = initial_solution
        best = current
        
        for iter in range(iterations):
            # Select operators by weight
            destroy_op = self.select_operator(self.destroy_operators, 
                                             self.destroy_weights)
            repair_op = self.select_operator(self.repair_operators,
                                            self.repair_weights)
            
            # Apply operators
            destroyed = destroy_op(current, removal_size=0.3)  # Remove 30%
            repaired = repair_op(destroyed)
            
            # Accept or reject (simulated annealing)
            if self.accept(repaired, current, iter, iterations):
                current = repaired
                
                if repaired['cost'] < best['cost']:
                    best = repaired
                    # Update operator weights (reward)
                    self.update_weights(destroy_op, repair_op, reward=3.0)
            
        return best
```

**Expected improvement:** C1 gap 13.18% → ~6% (7% reduction!)

**Implementation time:** 1-2 weeks

---

#### 3.2 Time Window-Based Clustering ⭐⭐⭐

**Problem:** Initial clustering ignores time windows

**Solution:** Cluster by time AND space

```python
# File: algorithms/clustering.py

def time_space_clustering(customers, n_clusters):
    """Cluster customers by both spatial location and time windows"""
    
    # Normalize features
    features = []
    for c in customers:
        features.append([
            c['x'] / 1000,  # Spatial x (normalized)
            c['y'] / 1000,  # Spatial y (normalized)
            c['time_window'][0] / 1000,  # Time window start
            c['time_window'][1] / 1000,  # Time window end
        ])
    
    # Weight: 60% spatial, 40% temporal
    weights = [0.3, 0.3, 0.2, 0.2]
    weighted_features = [[f[i] * weights[i] for i in range(4)] 
                        for f in features]
    
    # K-means clustering
    from sklearn.cluster import KMeans
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    labels = kmeans.fit_predict(weighted_features)
    
    # Build clusters
    clusters = [[] for _ in range(n_clusters)]
    for idx, label in enumerate(labels):
        clusters[label].append(customers[idx])
    
    return clusters
```

**Expected improvement:** C1 gap 13.18% → ~9% (4% reduction)

**Implementation time:** 3-4 days

---

## IMPLEMENTATION PRIORITY & TIMELINE

### 🔴 **Week 1: Phase 1 Quick Wins** (Target: C1 gap → 10%)

```
Day 1-2: Time slack-aware operators (1.1)
Day 3:   Adaptive parameters (1.2)  
Day 4-5: Enhanced initial solution (1.3)

Expected result: C1 gap 13.18% → ~10%
                Overall gap 4.53% → ~3.8%
```

### 🟡 **Week 2: Phase 2 Medium Improvements** (Target: C1 gap → 8%)

```
Day 1-2: Slack-based relocate (2.1)
Day 3-5: Time window repair (2.2)
Day 6-7: Diversified multi-start (2.3)

Expected result: C1 gap 10% → ~8%
                Overall gap 3.8% → ~3.2%
```

### 🟢 **Week 3-4: Phase 3 Advanced (Optional)** (Target: C1 gap → 5-6%)

```
Week 3: Implement ALNS (3.1)
Week 4: Time-space clustering (3.2)

Expected result: C1 gap 8% → ~5-6%
                Overall gap 3.2% → ~2.5%
```

---

## EXPECTED FINAL RESULTS

| Improvement Phase | C1 Gap | Overall Gap | Implementation Time |
|-------------------|--------|-------------|---------------------|
| **Current** | 13.18% | 4.53% | - |
| **Phase 1** | ~10% | ~3.8% | 3 days |
| **Phase 2** | ~8% | ~3.2% | 7 days |
| **Phase 3 (ALNS)** | ~5-6% | ~2.5% | 14 days |

---

## WHICH IMPROVEMENTS TO PRIORITIZE?

### For Conference Submission (3 weeks deadline)
✅ **Do:** Phase 1 + Phase 2  
⏭️ **Skip:** Phase 3 (ALNS)  
🎯 **Target:** C1 gap < 8%, Overall gap < 3.5%  
📊 **Result:** Strong conference paper

### For Journal Submission (3 months deadline)
✅ **Do:** Phase 1 + Phase 2 + Phase 3  
🎯 **Target:** C1 gap < 6%, Overall gap < 3%  
📊 **Result:** Top-tier journal quality

### For Quick Publication (Industry journal)
✅ **Do:** Phase 1 only  
🎯 **Target:** C1 gap < 10%, Overall gap < 4%  
📊 **Result:** Good enough for applied journals

---

## TESTING STRATEGY

After each improvement:

```bash
# 1. Test on C1 instances only (fast validation)
python test_improvement.py --instances C1 --n-starts 5

# 2. If C1 improves, run full benchmark
python benchmark_multi_start.py --instances all --n-starts 5

# 3. Compare with baseline
python analyze_results.py results/new_results.csv --compare results/benchmark_multistart_20260228_064625.csv

# 4. Check if gap improved
python -c "
import pandas as pd
df = pd.read_csv('results/new_results.csv')
c1 = df[df['instance'].str.startswith('c1')]
print(f'C1 Average Gap: {c1.gap_pct.mean():.2f}%')
print(f'Overall Gap: {df.gap_pct.mean():.2f}%')
"
```

---

## QUICK START: IMPLEMENT IMPROVEMENT 1.1 NOW

**File to create:** `operators/slack_aware.py`

```python
"""
Time slack-aware operators for tight time window instances.
Implementation time: 3-4 hours
Expected C1 improvement: 13.18% → ~10% (3% reduction)
"""

def calculate_time_slack(route, customer_idx, depot):
    """
    Calculate time flexibility for a customer in a route.
    
    Returns:
        float: Time slack in time units (higher = more flexible)
    """
    if customer_idx >= len(route):
        return float('inf')
    
    customer = route[customer_idx]
    arrival = customer.get('arrival_time', customer['time_window'][0])
    latest = customer['time_window'][1]
    
    # Forward slack
    forward_slack = latest - arrival
    
    # Backward slack (check if we can arrive later)
    if customer_idx < len(route) - 1:
        next_cust = route[customer_idx + 1]
        # Latest we can leave current customer
        travel = distance(customer, next_cust) / speed
        max_departure = next_cust['time_window'][1] - travel
        backward_slack = max_departure - arrival - customer.get('service_time', 0)
    else:
        # Last customer - check depot return
        travel = distance(customer, depot) / speed
        max_departure = depot['time_window'][1] - travel
        backward_slack = max_departure - arrival - customer.get('service_time', 0)
    
    return min(forward_slack, max(0, backward_slack))


# Modify your existing two_opt:
def two_opt_with_slack(route1, route2, alpha_slack=0.2):
    """Two-opt that considers time slack"""
    # ... existing two_opt code ...
    
    # Before accepting move, check time slack
    slack_penalty = 0
    for idx in affected_customers:
        slack = calculate_time_slack(route, idx)
        if slack < 20:  # Tight time window
            slack_penalty += (20 - slack) * alpha_slack
    
    adjusted_delta = delta + slack_penalty
    
    if adjusted_delta < 0:
        return True  # Accept
    return False
```

**Start here!** This single change could reduce C1 gap by 3%.

---

## SUMMARY: YOUR ACTION PLAN

1. ✅ **Week 1:** Implement Phase 1 (slack-aware operators + adaptive params)
2. 🧪 **Week 1:** Test on C1, expect gap → 10%
3. ✅ **Week 2:** Implement Phase 2 (repair operators + relocate)
4. 🧪 **Week 2:** Test on C1, expect gap → 8%
5. 📊 **Week 3:** Write paper with improved results
6. 🚀 **Week 4:** Submit to conference (VeRoLog or EURO)

**If you want journal-level quality:**
7. ✅ **Week 3-4:** Implement ALNS (Phase 3)
8. 🧪 **Week 4:** Test on C1, expect gap → 5-6%
9. 📊 **Week 5-6:** Write full journal paper
10. 🚀 **Week 7:** Submit to journal (Journal of Heuristics)

**Time investment:** 2-4 weeks  
**Expected improvement:** 4.53% → 2.5-3.2%  
**Publication impact:** Moderate → Strong

Good luck! 🚀
