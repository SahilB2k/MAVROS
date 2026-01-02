# How the MAVROS Algorithm Works: A Step-by-Step Guide

This document explains the inner workings of the **Hybrid MIH-MDS Algorithm** used in MAVROS to solve the Vehicle Routing Problem with Time Windows (VRPTW).

---

## 1. The Input
The algorithm receives a set of customers. Each has:
- **Coordinates**: $(x, y)$ location.
- **Demand**: Amount of goods to deliver (e.g., 20 units).
- **Time Window**: $[Start, End]$ (e.g., must arrive between 08:00 and 10:00).
- **Service Time**: Time spent unloading (e.g., 10 min).

**Example Dataset:**
| Node | Coords | Demand | Time Window |
| :--- | :--- | :--- | :--- |
| **Depot** | (0, 0) | 0 | [0, 100] |
| **C1** | (0, 10) | 10 | [0, 20] |
| **C2** | (10, 10)| 15 | [10, 30] |
| **C3** | (10, 0) | 10 | [20, 40] |

---

## 2. Phase 1: Construction (Building the First Solution)
We need to generate a valid set of routes quickly. We use a **Parallel Modified Insertion Heuristic (MIH)**.

### Step A: Sorting
Customers are sorted by "urgency" (earliest due date).
Order: `C1 (Due 20) -> C2 (Due 30) -> C3 (Due 40)`

### Step B: Insertion
We start with empty routes and insert customers one by one into the position that minimizes cost increase.

1.  **Insert C1**:
    - Route 1: Depot -> **C1** -> Depot.
    - Cost: Distance(0,0 to 0,10) + Distance(0,10 to 0,0) = $10 + 10 = 20$.
    - Arrive C1 at $t=10$ (Valid: $10 \le 20$).

2.  **Insert C2**:
    - Can we append to Route 1? Depot -> C1 -> **C2** -> Depot.
    - Distance: $10 (D \to C1) + 10 (C1 \to C2) + 14.1 (C2 \to D) = 34.1$.
    - Arrival at C2: Arrive C1 at 10, Service 10, Travel 10 $\to$ Arrive C2 at 30.
    - **Valid?** Yes, $30 \le 30$.

3.  **Insert C3**:
    - Can we append to Route 1? Depot -> C1 -> C2 -> **C3** -> Depot.
    - Arrival at C3: Arrive C2 at 30, Service 10, Travel 10 $\to$ Arrive C3 at 50.
    - **Valid?** No! C3 closes at 40.
    - **Action**: Start **Route 2** for C3.

**Initial Result:**
- Route 1: `D -> C1 -> C2 -> D`
- Route 2: `D -> C3 -> D`
- **Total Vehicles: 2**

---

## 3. Phase 2: Optimization (Multi-Directional Search)
Now we try to improve the solution (reduce distance and vehicles).

### The MDS Strategy
The search alternates between:
1.  **Local Moves**: Small tweaks (swaps) to improve cost.
2.  **Global Shakes (LNS)**: Destroying parts of the solution to escape traps.

### Example Operator: Inter-Route 2-Opt*
This operator tries to combine two routes by cutting them tails and swapping.

**Current State:**
- R1: `D -> A -> B -> D`
- R2: `D -> C -> D`

**Operation:**
Connect `A` (from R1) directly to `C` (from R2).
- New R1: `D -> A -> C -> D`
- New R2: `D -> B -> D` (Wait, B is orphaned? No, B becomes R2).

In our numeric example (C1, C2, C3):
- R1: `D -> C1 -> C2`
- R2: `D -> C3`

Try moving C3 to R1?
- Check insertion: `D -> C1 -> C3 -> C2`.
- Check Feasibility: Time windows, Capacity.
- If feasible and shorter distance, ACCEPT.

---

## 4. Phase 3: Aggressive Fleet Reduction
This is the "secret sauce" of MAVROS. We want 1 vehicle, not 2.

**The Penalty Mechanism:**
We add a fake cost to the objective function:
$$ \text{Total Cost} = \text{Distance} + (5000 \times \text{Vehicles}) $$

**Scenario:**
- **Option A (2 Routes)**: Distance 50, Vehicles 2.
    - Cost = $50 + (5000 \times 2) = 10,050$.
- **Option B (1 Route)**: Distance 80 (Longer detours!), Vehicles 1.
    - Cost = $80 + (5000 \times 1) = 5,080$.

**Decision:**
The algorithm chooses **Option B** despite the longer distance (80 vs 50) because the vehicle savings are massive. This forces the "Merge" operator to work overtime.

### The "Ejection Chain"
If R1 is full and we want to empty R2 (containing C3), we try:
1.  Move C3 to R1? (Fails, no capacity).
2.  **Eject** C1 from R1 to make space for C3.
    - R1 becomes `D -> C3 -> C2`.
    - C1 is now floating.
3.  Insert C1 into R1 at a different spot or another route?
    - If we can fit C1 back into R1 efficiently, we succeed.
    - Result: R1 `D -> C1 -> C3 -> C2`. **1 Vehicle!**

---

## 5. Output
The final output is a JSON-like structure:
```json
{
  "total_cost": 1583.50,
  "vehicles": 10,
  "routes": [
    {
      "vehicle_id": 1,
      "route": [0, 45, 2, 8, ... 0],
      "distance": 120.5,
      "load": 180
    },
    ...
  ]
}
```
Mavros ensures that every route in this output obeys all constraints (Time, Capacity) while having minimized the vehicle count first, and distance second.
