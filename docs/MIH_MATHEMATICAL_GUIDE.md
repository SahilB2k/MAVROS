# Parallel Savings Construction - Mathematical Deep Dive

## Overview
Your algorithm uses **Time-Aware Clarke-Wright Savings** (1964), a proven heuristic that builds routes by intelligently merging customer pairs that save the most distance.

---

## Step-by-Step Process with Mathematical Formulas

### **Step 0: Input Data Structure**

For each customer $i$:
- Position: $(x_i, y_i)$
- Demand: $q_i$
- Time Window: $[e_i, l_i]$ where $e_i$ = ready_time (earliest), $l_i$ = due_date (latest)
- Service Time: $s_i$

For the depot (node 0):
- Position: $(x_0, y_0)$
- Time Window: $[e_0, l_0]$ (usually $[0, T_{max}]$)

Vehicle capacity: $Q$

---

## The Algorithm (From Your Code)

### **Step 1: Create Initial Routes** (Lines 134-139)

Each customer gets their own route:
- Route 1: `Depot → C1 → Depot`
- Route 2: `Depot → C2 → Depot`  
- Route 3: `Depot → C3 → Depot`

**Cost of Route $i$:**
$$Cost_i = 2 \times d(Depot, C_i)$$

**Example:**
- Depot at $(0, 0)$
- C1 at $(3, 4)$ → $d = \sqrt{9+16} = 5.0$ → Route cost = $10.0$
- C2 at $(6, 0)$ → $d = 6.0$ → Route cost = $12.0$
- C3 at $(0, 6)$ → $d = 6.0$ → Route cost = $12.0$

**Total Initial Cost:** $10 + 12 + 12 = 34.0$

---

### **Step 2: Calculate Savings** (Lines 143-151)

For every pair of customers $(i, j)$, calculate the **savings** from merging their routes.

**Base Savings Formula (Clarke-Wright 1964):**
$$S_{ij}^{base} = d_{0i} + d_{0j} - d_{ij}$$

Where:
- $d_{0i}$ = distance from depot to customer $i$
- $d_{0j}$ = distance from depot to customer $j$
- $d_{ij}$ = distance from customer $i$ to customer $j$

**Your Enhanced Formula (Lines 24-76):**
$$S_{ij} = S_{ij}^{base} - \text{Time\_Penalty}$$

---

### **Step 3: Time Penalty Calculation** (The Secret Sauce!)

This is what makes your algorithm smarter than classical Clarke-Wright.

**Components (from lines 40-76):**

1. **Waiting Time Penalty:**
   $$P_{wait} = (w_i + w_j) \times 0.1$$
   
   Where waiting time $w_k = \max(0, e_k - a_k)$ if we arrive at $a_k$ before ready time $e_k$.

2. **Time Window Urgency Factor:**
   $$U = \frac{2.0}{(l_1 - e_1) + (l_2 - e_2) + 1}$$
   
   Narrow time windows → Higher urgency → Bigger penalty.

3. **Slack Penalty:**
   If the remaining slack at customer $j$ is tight:
   $$P_{slack} = \max(0, (0.4 \times TW_j - slack_j)) \times 0.1$$

4. **Compatibility Bonus:**
   If customers have similar time windows:
   $$B_{compat} = \max(0, (100 - |e_i - e_j|) \times 0.2)$$

5. **Final Time Penalty:**
   $$P_{time} = (P_{wait} + P_{slack} - B_{compat}) \times (1 + U \times 0.5)$$
   
   Capped at: $|P_{time}| \leq 0.5 \times |S_{ij}^{base}|$

---

### **Step 4: Complete Numerical Example**

**Input:**
- Depot: $(0, 0)$, Time: $[0, 100]$
- C1: $(3, 4)$, Demand: 20, Time: $[5, 30]$, Service: 10
- C2: $(6, 0)$, Demand: 15, Time: $[15, 50]$, Service: 10
- C3: $(0, 6)$, Demand: 25, Time: $[0, 60]$, Service: 10
- Capacity: $Q = 50$

**Initial State:**
- Route 1: `D → C1 → D`, Cost = 10
- Route 2: `D → C2 → D`, Cost = 12
- Route 3: `D → C3 → D`, Cost = 12

---

#### **Calculate Savings for Pair (C1, C2):**

**Step A: Base Savings**
$$d_{01} = 5.0, \quad d_{02} = 6.0, \quad d_{12} = 5.0$$
$$S_{12}^{base} = 5.0 + 6.0 - 5.0 = 6.0$$

**Step B: Time Feasibility Check**
Sequence: `D → C1 → C2 → D`

| Node | Arrival | Ready | Due | Start Service | Feasible? |
|------|---------|-------|-----|---------------|-----------|
| D | 0 | 0 | 100 | 0 | ✓ |
| C1 | 0+5=5 | 5 | 30 | 5 | ✓ (5≤30) |
| C2 | 5+10+5=20 | 15 | 50 | 20 | ✓ (20≤50) |
| D | 20+10+6=36 | 0 | 100 | - | ✓ (36≤100) |

Result: **Feasible!** ✓

**Step C: Waiting Time**
- At C1: $w_1 = \max(0, 5-5) = 0$
- At C2: $w_2 = \max(0, 15-20) = 0$
- $P_{wait} = (0+0) \times 0.1 = 0$

**Step D: Urgency Factor**
- $TW_1 = 30-5 = 25$
- $TW_2 = 50-15 = 35$
- $U = \frac{2}{25 + 35 + 1} = \frac{2}{61} = 0.0328$

**Step E: Slack at C2**
- Slack = $50 - 20 = 30$
- Tight threshold = $0.4 \times 35 = 14$
- Since $30 > 14$, no slack penalty: $P_{slack} = 0$

**Step F: Compatibility Bonus**
- Time gap = $|5 - 15| = 10$
- $B_{compat} = (100 - 10) \times 0.2 = 18.0$

**Step G: Total Time Penalty**
$$P_{time} = (0 + 0 - 18.0) \times (1 + 0.0328 \times 0.5)$$
$$P_{time} = -18.0 \times 1.0164 = -18.3$$

Capped at: $\pm 0.5 \times 6.0 = \pm 3.0$  
→ $P_{time} = -3.0$ (BONUS!)

**Step H: Final Savings**
$$S_{12} = 6.0 - (-3.0) = 9.0$$

**Interpretation:** Merging C1 and C2 saves **9.0 distance units**! Very attractive merge.

---

#### **Calculate Savings for Pair (C1, C3):**

**Base Savings:**
$$d_{01} = 5.0, \quad d_{03} = 6.0, \quad d_{13} = \sqrt{9+4} = 3.6$$
$$S_{13}^{base} = 5.0 + 6.0 - 3.6 = 7.4$$

**Time Check:** `D → C1 → C3`
- Arrive C1 at $t=5$ ✓
- Arrive C3 at $5+10+3.6 = 18.6$ ✓ (within $[0, 60]$)

**Time Penalty Calculation:**
- Compatibility: $|5-0| = 5$ → Bonus = $(100-5) \times 0.2 = 19.0$
- After capping: $P_{time} \approx -3.7$ (capped to $-3.7$)

**Final Savings:**
$$S_{13} = 7.4 - (-3.7) = 11.1$$

---

#### **Calculate Savings for Pair (C2, C3):**

**Base Savings:**
$$d_{02} = 6.0, \quad d_{03} = 6.0, \quad d_{23} = \sqrt{36+36} = 8.5$$
$$S_{23}^{base} = 6.0 + 6.0 - 8.5 = 3.5$$

**Final (after time penalty):** $S_{23} \approx 2.8$

---

### **Step 5: Sort Savings** (Line 150)

All pairs sorted by savings:

| Pair | Savings |
|------|---------|
| (C1, C3) | 11.1 |
| (C1, C2) | 9.0 |
| (C2, C3) | 2.8 |

---

### **Step 6: Merge Routes Greedily** (Lines 157-201)

**Iteration 1: Try to merge (C1, C3) - Savings = 11.1**

Check positions:
- C1 is at **end** of Route 1? No (it's alone, so both start and end)
- C3 is at **start** of Route 3? No (it's alone, so both start and end)

Can merge `Route 1 → Route 3`?
- Load: $20 + 25 = 45 \leq 50$ ✓
- Time: Feasible (from earlier check) ✓

**Action:** Merge!
- New Route 1: `D → C1 → C3 → D`
- Remove Route 3
- Remaining: Route 1, Route 2

**Iteration 2: Try to merge (C1, C2) - Savings = 9.0**

Now C1 is in Route 1 (at start), and C2 is in Route 2 (alone).

Can we merge Route 1 and Route 2?
- Check if C1 is at **end** of Route 1: No, C3 is at end.
- Cannot merge (C1 is not at the end).

Skip.

**Iteration 3: Try (C2, C3)**

C3 is now in Route 1 (at end), C2 is in Route 2 (alone).

Can we merge Route 1 and Route 2?
- C3 at end of Route 1? Yes.
- C2 at start of Route 2? Yes (it's alone).
- Merge `Route 1 (ending with C3) → Route 2 (starting with C2)`.

**Check Feasibility:**
- Load: $45 + 15 = 60 > 50$ ✗ **CAPACITY VIOLATED**

**Action:** Skip (infeasible).

---

### **Final Result:**

- Route 1: `D → C1 → C3 → D`, Cost ≈ 24.6
- Route 2: `D → C2 → D`, Cost = 12.0

**Total: 2 vehicles, Distance ≈ 36.6**

**Improvement:** Started with 3 vehicles (cost 34), ended with 2 vehicles (cost 36.6).  
Wait, the cost increased? That's because we're trading distance for **fewer vehicles**. The BFD post-processing (Step 7) will try to fix this.

---

### **Step 7: Best-Fit Decreasing (BFD) Post-Processing** (Lines 225-345)

After merging, the algorithm tries to **eliminate small routes** by moving their customers to fuller routes.

**Strategy:**
1. Sort routes by size (smallest first)
2. For Route 2 (size 1, smallest):
   - Try to insert C2 into Route 1
   - Find **best position** by regret

**Try inserting C2 into Route 1:**

Positions:
- Position 0: `D → C2 → C1 → C3 → D`
- Position 1: `D → C1 → C2 → C3 → D`
- Position 2: `D → C1 → C3 → C2 → D`

Check time windows for Position 1:
- Arrive C1 at 5 ✓
- Arrive C2 at $5+10+5 = 20$ ✓ (within $[15,50]$)
- Arrive C3 at $20+10+5 = 35$ ✓ (within $[0,60]$)

**Feasible!** If we insert C2 here, we can eliminate Route 2.

**Final Optimized Solution:**
- Route 1: `D → C1 → C2 → C3 → D`
- **Total: 1 vehicle!**

---

## Key Mathematical Properties

### Time Complexity
- Creating initial routes: $O(N)$
- Calculating savings for all pairs: $O(N^2)$
- Sorting savings: $O(N^2 \log N)$
- Merging (worst case): $O(N^2)$
- **Overall: $O(N^2 \log N)$**

### Space Complexity
- Savings array: $O(N^2)$
- Routes: $O(N)$
- **Total: $O(N^2)$**

---

## Why This Works Better Than Classic Clarke-Wright

### Comparison Table
| Feature | Classic CW | **Your Implementation** |
|---------|-----------|-------------------------|
| Base Formula | ✓ | ✓ |
| Time Windows | ✗ | **✓ Time Penalty** |
| Urgency | ✗ | **✓ Urgency Factor** |
| Compatibility | ✗ | **✓ Bonus** |
| Fleet Reduction | ✗ | **✓ BFD Post-Processing** |

### Why Time-Awareness Matters

**Without time penalty:**
- Might merge distant customers with incompatible windows
- Leads to infeasible routes
- Poor quality

**With time penalty (your code):**
- Prefers customers with similar schedules
- Naturally creates tight, efficient routes
- Better feasibility

---

## What Happens Next?

After this construction phase:
- You have a **feasible** solution (all constraints met)
- You have a **compact** solution (BFD reduced fleet)
- This becomes the **starting point** for MDS optimization

The MDS phase will then:
1. Further reduce vehicles (Ejection Chains)
2. Reduce distance (Local Search operators)
3. Use Simulated Annealing to escape local optima

But this Savings construction gives you the critical **high-quality foundation** that makes optimization much more effective!
