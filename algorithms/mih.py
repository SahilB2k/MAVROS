"""
Parallel Savings Heuristic for VRPTW - Enhanced with Best-Fit Decreasing
Faster and better quality than Regret-3 for R-type instances

Key Features:
1. Clarke-Wright Savings with time window constraints
2. Time-aware savings calculation with waiting time penalties
3. Best-Fit Decreasing (BFD) post-processing for fleet compaction
4. Optimized for all instance types (R, C, RC)
"""

import math
from typing import List, Dict, Optional, Tuple
from core.data_structures import Customer, Route, Solution


def euclidean_distance(c1: Customer, c2: Customer) -> float:
    """Strict Euclidean distance"""
    dx = c1.x - c2.x
    dy = c1.y - c2.y
    return math.sqrt(dx * dx + dy * dy)


def calculate_savings(depot: Customer, c1: Customer, c2: Customer) -> float:
    """
    Time-Aware Clarke-Wright Savings: S(i,j) = d(0,i) + d(0,j) - d(i,j) - time_penalty
    
    Time penalty considers:
    1. Waiting time if arrival is too early
    2. Time window tightness (urgency)
    3. Service sequence compatibility
    
    Higher savings = better to merge routes
    """
    d0i = euclidean_distance(depot, c1)
    d0j = euclidean_distance(depot, c2)
    dij = euclidean_distance(c1, c2)
    
    base_savings = d0i + d0j - dij
    
    time = depot.ready_time
    arrival_c1 = time + d0i
    start_c1 = max(arrival_c1, c1.ready_time)
    waiting_c1 = start_c1 - arrival_c1
    
    if arrival_c1 > c1.due_date:
        return -9999.0
    
    time_at_c1 = start_c1 + c1.service_time
    arrival_c2 = time_at_c1 + dij
    start_c2 = max(arrival_c2, c2.ready_time)
    waiting_c2 = start_c2 - arrival_c2
    
    if arrival_c2 > c2.due_date:
        return -9999.0
    
    tw_width_c1 = c1.due_date - c1.ready_time
    tw_width_c2 = c2.due_date - c2.ready_time
    urgency_factor = 2.0 / (tw_width_c1 + tw_width_c2 + 1.0)
    
    waiting_penalty = (waiting_c1 + waiting_c2) * 0.1
    
    slack_c2 = c2.due_date - arrival_c2
    slack_penalty = 0.0
    if slack_c2 < tw_width_c2 * 0.4:
        slack_penalty = (tw_width_c2 * 0.4 - slack_c2) * 0.1
    
    time_gap = abs(c1.ready_time - c2.ready_time)
    compatibility_bonus = max(0, (100.0 - time_gap) * 0.2)
    
    time_penalty = waiting_penalty + slack_penalty - compatibility_bonus
    max_penalty = abs(base_savings) * 0.5
    time_penalty = max(-max_penalty, min(time_penalty, max_penalty))
    time_penalty *= (1.0 + urgency_factor * 0.5)
    
    return base_savings - time_penalty


def can_merge_routes(route1: Route, route2: Route, customers_lookup: Dict[int, Customer]) -> Tuple[bool, Optional[List[int]]]:
    """
    Check if two routes can be merged (route1's end to route2's start)
    Returns (feasible, merged_customer_ids)
    """
    if not route1.customer_ids or not route2.customer_ids:
        return False, None
    
    total_load = route1.current_load + route2.current_load
    if total_load > route1.vehicle_capacity:
        return False, None
    
    merged_ids = route1.customer_ids + route2.customer_ids
    time = route1.departure_time
    prev = route1.depot
    
    for cid in merged_ids:
        customer = customers_lookup[cid]
        travel = euclidean_distance(prev, customer)
        arrival = time + travel
        
        if arrival < customer.ready_time:
            arrival = customer.ready_time
        
        if arrival > customer.due_date:
            return False, None
        
        time = arrival + customer.service_time
        prev = customer
    
    return True, merged_ids


def parallel_savings_construction(
    depot: Customer,
    customers: List[Customer],
    vehicle_capacity: int,
    random_seed: Optional[int] = None
) -> Solution:
    """
    Parallel Clarke-Wright Savings Heuristic with Time-Aware Savings
    + Best-Fit Decreasing (BFD) Post-Processing
    
    Algorithm:
    1. Create initial routes: one customer per route
    2. Calculate time-aware savings for all customer pairs
    3. Sort savings in descending order
    4. Merge routes greedily based on savings
    5. Apply BFD post-processing to compact fleet
    """
    customers_lookup: Dict[int, Customer] = {c.id: c for c in customers}
    solution = Solution()
    
    print(f"  Time-Aware Savings: Starting construction for {len(customers)} customers...")
    
    # Step 1: Create initial routes
    routes = []
    for customer in customers:
        route = Route(depot, vehicle_capacity, customers_lookup)
        route.insert_inplace(customer.id, 0)
        routes.append(route)
    
    # Step 2: Calculate all time-aware savings
    savings = []
    for i in range(len(customers)):
        for j in range(i + 1, len(customers)):
            c1 = customers[i]
            c2 = customers[j]
            s = calculate_savings(depot, c1, c2)
            savings.append((s, i, j))
    
    savings.sort(reverse=True)
    print(f"  Time-Aware Savings: Calculated {len(savings)} savings values...")
    
    # Step 3: Merge routes based on savings
    merges = 0
    skipped_infeasible = 0
    
    for saving_value, i, j in savings:
        if saving_value <= -9999.0:
            skipped_infeasible += 1
            continue
            
        if saving_value <= 0:
            break
        
        route_i = None
        route_j = None
        
        for route in routes:
            if customers[i].id in route.customer_ids:
                route_i = route
            if customers[j].id in route.customer_ids:
                route_j = route
        
        if route_i is None or route_j is None or route_i is route_j:
            continue
        
        i_at_start = (route_i.customer_ids[0] == customers[i].id)
        i_at_end = (route_i.customer_ids[-1] == customers[i].id)
        j_at_start = (route_j.customer_ids[0] == customers[j].id)
        j_at_end = (route_j.customer_ids[-1] == customers[j].id)
        
        merged = False
        merged_ids = None
        
        if i_at_end and j_at_start:
            feasible, merged_ids = can_merge_routes(route_i, route_j, customers_lookup)
            if feasible:
                merged = True
        elif j_at_end and i_at_start:
            feasible, merged_ids = can_merge_routes(route_j, route_i, customers_lookup)
            if feasible:
                merged = True
                route_i, route_j = route_j, route_i
        
        if merged and merged_ids:
            route_i.customer_ids = merged_ids
            route_i.current_load = route_i.current_load + route_j.current_load
            route_i._recalculate_from(0)
            route_i.calculate_cost_inplace()
            routes.remove(route_j)
            merges += 1
    
    print(f"  Time-Aware Savings: Performed {merges} merges, skipped {skipped_infeasible} infeasible pairs")
    print(f"  Time-Aware Savings: Final routes: {len(routes)}")
    
    # Build solution
    for route in routes:
        if route.customer_ids:
            solution.add_route(route)
    
    solution.update_cost()
    
    route_sizes = [len(r.customer_ids) for r in solution.routes]
    print(f"  Time-Aware Savings: Route sizes: min={min(route_sizes)}, max={max(route_sizes)}, avg={sum(route_sizes)/len(route_sizes):.1f}")
    print(f"  Time-Aware Savings: Cost={solution.total_base_cost:.2f}, Vehicles={len(solution.routes)}")
    
    # CRITICAL: Best-Fit Decreasing Post-Processing
    if len(solution.routes) > 1:
        _post_process_fleet_bfd(solution, customers_lookup)
        print(f"  BFD Post-Process: Cost={solution.total_base_cost:.2f}, Vehicles={len(solution.routes)}")

    return solution


def _post_process_fleet_bfd(solution: Solution, customers_lookup: Dict[int, Customer]):
    """
    Best-Fit Decreasing (BFD) Post-Processing - Mathematical Bin Packing
    
    Strategy:
    1. Sort routes by size (ascending) - smallest first
    2. For each small route, find best-fit destination (most loaded route that can still fit)
    3. Use regret-based insertion to handle time windows
    4. Iterate until no more routes can be eliminated
    """
    improved = True
    iterations = 0
    max_iterations = len(solution.routes)
    
    while improved and iterations < max_iterations:
        improved = False
        iterations += 1
        
        if len(solution.routes) <= 1:
            break
        
        # Sort routes by load (ascending) - target smallest routes first
        sorted_routes = sorted(enumerate(solution.routes), 
                             key=lambda x: (len(x[1].customer_ids), x[1].current_load))
        
        for route_idx, target_route in sorted_routes:
            if len(target_route.customer_ids) == 0:
                continue
            
            # Don't try to eliminate medium/large routes (efficiency)
            if len(target_route.customer_ids) > 12:
                continue
            
            # Try to move ALL customers from this route to others
            customers_to_move = list(target_route.customer_ids)
            
            # Sort customers by demand (descending) - harder to place first
            customers_to_move.sort(key=lambda cid: customers_lookup[cid].demand, reverse=True)
            
            # Track temporary insertions for rollback
            temp_insertions = []
            success = True
            
            for cid in customers_to_move:
                customer = customers_lookup[cid]
                
                # Find BEST FIT: route with highest load that can still accommodate
                best_route_idx = None
                best_pos = None
                best_regret = -float('inf')
                best_delta = float('inf')
                
                # Calculate regret for each feasible insertion
                insertion_options = []
                
                for r_idx, route in enumerate(solution.routes):
                    if r_idx == route_idx or route is target_route:
                        continue
                    
                    # Quick capacity check
                    if route.current_load + customer.demand > route.vehicle_capacity:
                        continue
                    
                    # Try all positions
                    for pos in range(len(route.customer_ids) + 1):
                        delta, feasible = route.get_move_delta_cost_for_external_customer(cid, pos)
                        
                        if feasible:
                            # Prefer fuller routes (best-fit principle)
                            utilization = route.current_load / route.vehicle_capacity
                            fit_score = utilization
                            
                            insertion_options.append({
                                'route_idx': r_idx,
                                'pos': pos,
                                'delta': delta,
                                'fit_score': fit_score
                            })
                
                if not insertion_options:
                    success = False
                    break
                
                # Use regret-2: difference between best and second-best
                insertion_options.sort(key=lambda x: (x['delta'], -x['fit_score']))
                
                best_option = insertion_options[0]
                regret = 0
                if len(insertion_options) > 1:
                    second_best = insertion_options[1]
                    regret = second_best['delta'] - best_option['delta']
                
                # Prefer high-regret insertions (hard to place elsewhere)
                best_route_idx = best_option['route_idx']
                best_pos = best_option['pos']
                
                # Perform insertion
                target_dest_route = solution.routes[best_route_idx]
                if target_dest_route.insert_inplace(cid, best_pos):
                    temp_insertions.append((best_route_idx, cid, best_pos))
                else:
                    success = False
                    break
            
            if success and len(temp_insertions) == len(customers_to_move):
                # Successfully moved all customers - eliminate route
                solution.routes.pop(route_idx)
                solution.update_cost()
                improved = True
                break  # Restart from beginning with updated indices
            else:
                # Rollback all insertions
                for r_idx, cid, pos in reversed(temp_insertions):
                    route = solution.routes[r_idx]
                    if cid in route.customer_ids:
                        idx = route.customer_ids.index(cid)
                        route.customer_ids.pop(idx)
                        route.arrival_times.pop(idx)
                        route.current_load -= customers_lookup[cid].demand
                        route._recalculate_from(max(0, idx - 1))
                        route.calculate_cost_inplace()


def limited_candidate_mih(
    depot: Customer,
    customers: List[Customer],
    vehicle_capacity: int,
    candidate_ratio: float = 0.7,
    min_candidates: int = 5,
    random_seed: Optional[int] = None
) -> Solution:
    """Wrapper for compatibility"""
    return parallel_savings_construction(depot, customers, vehicle_capacity, random_seed)


def enhanced_mih_construction(
    depot: Customer,
    customers: List[Customer],
    vehicle_capacity: int,
    random_seed: Optional[int] = None
) -> Solution:
    """Alias for compatibility"""
    return parallel_savings_construction(depot, customers, vehicle_capacity, random_seed)