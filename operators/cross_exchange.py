"""
Cross-Exchange Operator: Swaps customer segments between two routes
Advanced inter-route optimizer for VRPTW
"""

import random
from typing import List
from core.data_structures import Solution, Route, distance

def cross_exchange(solution: Solution, max_attempts: int = 150) -> bool:
    """
    Swaps segments of size 1-3 between two randomly selected routes.
    Returns True if an improvement was found.
    """
    if len(solution.routes) < 2:
        return False
        
    improved = False
    attempts = 0
    
    while attempts < max_attempts:
        attempts += 1
        
        # Pick two different routes
        r1_idx = random.randrange(len(solution.routes))
        r2_idx = random.randrange(len(solution.routes))
        if r1_idx == r2_idx:
            continue
            
        route1 = solution.routes[r1_idx]
        route2 = solution.routes[r2_idx]
        
        n1 = len(route1.customer_ids)
        n2 = len(route2.customer_ids)
        
        if n1 < 2 or n2 < 2:
            continue
            
        # Select segments
        # max_seg = 3 to keep it fast but powerful
        len1 = random.randint(1, min(3, n1 - 1))
        len2 = random.randint(1, min(3, n2 - 1))
        
        start1 = random.randint(0, n1 - len1)
        start2 = random.randint(0, n2 - len2)
        
        seg1 = route1.customer_ids[start1 : start1 + len1]
        seg2 = route2.customer_ids[start2 : start2 + len2]
        
        # Calculate segments demand
        demand1 = sum(route1.customers_lookup[cid].demand for cid in seg1)
        demand2 = sum(route2.customers_lookup[cid].demand for cid in seg2)
        
        # Capacity check
        if route1.current_load - demand1 + demand2 > route1.vehicle_capacity:
            continue
        if route2.current_load - demand2 + demand1 > route2.vehicle_capacity:
            continue
            
        # Try exchange
        old_cost1 = route1.total_cost
        old_cost2 = route2.total_cost
        
        # Backup IDs
        orig_ids1 = list(route1.customer_ids)
        orig_ids2 = list(route2.customer_ids)
        
        # Swap
        route1.customer_ids[start1 : start1 + len1] = seg2
        route2.customer_ids[start2 : start2 + len2] = seg1
        
        route1.current_load = route1.current_load - demand1 + demand2
        route2.current_load = route2.current_load - demand2 + demand1
        
        route1._recalculate_from(max(0, start1 - 1))
        route2._recalculate_from(max(0, start2 - 1))
        
        if route1.is_feasible() and route2.is_feasible():
            new_cost1 = route1.calculate_cost_inplace()
            new_cost2 = route2.calculate_cost_inplace()
            
            if (new_cost1 + new_cost2) < (old_cost1 + old_cost2) - 1e-6:
                solution.update_cost()
                improved = True
                # Success! Keep changes
                continue
        
        # Rollback
        route1.customer_ids = orig_ids1
        route2.customer_ids = orig_ids2
        route1.current_load = route1.current_load + demand1 - demand2
        route2.current_load = route2.current_load + demand2 - demand1
        route1._recalculate_from(max(0, start1 - 1))
        route2._recalculate_from(max(0, start2 - 1))
        route1.calculate_cost_inplace()
        route2.calculate_cost_inplace()
        
    return improved