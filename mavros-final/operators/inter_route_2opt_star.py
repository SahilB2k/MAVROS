"""
Fast Inter-Route 2-Opt* with Smart Sampling

Key Improvements:
- Adaptive cut point selection based on route size
- Better geometric pruning
- More strategic sampling
"""

from core.data_structures import Solution
import random
from typing import List


def inter_route_2opt_star(solution: Solution, max_attempts: int = 200) -> bool:
    """
    ENHANCED Fast 2-Opt* with strategic cut sampling
    """
    if len(solution.routes) < 2:
        return False
    
    best_improvement = 0.0
    best_move = None
    global_attempts = 0
    
    # Prioritize overlapping routes
    route_priorities = []
    for i in range(len(solution.routes)):
        for j in range(i + 1, len(solution.routes)):
            route_a = solution.routes[i]
            route_b = solution.routes[j]
            
            if len(route_a.customer_ids) < 1 or len(route_b.customer_ids) < 1:
                continue
            
            # Relaxed geometric pruning
            if not route_a.overlaps_with(route_b, buffer=40.0):
                continue
            
            avg_cost = (route_a.total_cost / max(1, len(route_a.customer_ids)) +
                       route_b.total_cost / max(1, len(route_b.customer_ids)))
            route_priorities.append((avg_cost + random.random() * 0.1, i, j))
    
    route_priorities.sort(reverse=True)
    
    # Try route pairs
    for _, i, j in route_priorities:
        if global_attempts > max_attempts:
            break
            
        route_a = solution.routes[i]
        route_b = solution.routes[j]
        
        old_cost = route_a.total_cost + route_b.total_cost
        
        len_a = len(route_a.customer_ids)
        len_b = len(route_b.customer_ids)
        
        # ENHANCED: Adaptive cut sampling based on route size
        def get_adaptive_cuts(route_length: int) -> List[int]:
            """Generate smart cut points based on route size"""
            if route_length <= 4:
                return list(range(1, route_length + 1))
            elif route_length <= 8:
                # For small routes: try more positions
                return [1, route_length // 3, route_length // 2, 
                       2 * route_length // 3, route_length]
            elif route_length <= 15:
                # For medium routes: balanced sampling
                cuts = [1, route_length // 4, route_length // 2, 
                       3 * route_length // 4, route_length]
                # Add some random cuts for diversity
                if route_length > 10:
                    extra = random.sample(range(2, route_length), min(2, route_length - 2))
                    cuts.extend(extra)
                return sorted(set(cuts))
            else:
                # For large routes: strategic + random sampling
                cuts = [1, route_length // 5, route_length // 3, route_length // 2,
                       2 * route_length // 3, 4 * route_length // 5, route_length]
                # Add random cuts for exploration
                extra = random.sample(range(2, route_length), min(4, route_length - 2))
                cuts.extend(extra)
                return sorted(set(cuts))
        
        cuts_a = get_adaptive_cuts(len_a)
        cuts_b = get_adaptive_cuts(len_b)
        
        pair_attempts = 0
        max_pair_attempts = min(50, len(cuts_a) * len(cuts_b))  # Increased from 40
        
        for cut_a in cuts_a:
            for cut_b in cuts_b:
                global_attempts += 1
                pair_attempts += 1
                
                if global_attempts > max_attempts or pair_attempts > max_pair_attempts:
                    break
                
                tail_a = route_a.customer_ids[cut_a:]
                tail_b = route_b.customer_ids[cut_b:]
                
                # Fast capacity check
                tail_a_demand = sum(route_a.customers_lookup[cid].demand for cid in tail_a)
                tail_b_demand = sum(route_b.customers_lookup[cid].demand for cid in tail_b)
                
                new_load_a = route_a.current_load - tail_a_demand + tail_b_demand
                new_load_b = route_b.current_load - tail_b_demand + tail_a_demand
                
                if (new_load_a > route_a.vehicle_capacity or
                    new_load_b > route_b.vehicle_capacity):
                    continue
                
                # Quick time window pre-check (NEW)
                # If swapping tails would create obvious time window violations, skip
                if tail_b and cut_a > 0:
                    last_in_head_a = route_a.customer_ids[cut_a - 1]
                    first_in_tail_b = tail_b[0]
                    
                    last_customer_a = route_a.customers_lookup[last_in_head_a]
                    first_customer_b = route_b.customers_lookup[first_in_tail_b]
                    
                    # Check if time windows are compatible
                    if first_customer_b.ready_time > last_customer_a.due_date + 100:
                        continue  # Likely infeasible
                
                if tail_a and cut_b > 0:
                    last_in_head_b = route_b.customer_ids[cut_b - 1]
                    first_in_tail_a = tail_a[0]
                    
                    last_customer_b = route_b.customers_lookup[last_in_head_b]
                    first_customer_a = route_a.customers_lookup[first_in_tail_a]
                    
                    if first_customer_a.ready_time > last_customer_b.due_date + 100:
                        continue
                
                # Save state
                orig_ids_a = route_a.customer_ids[:]
                orig_ids_b = route_b.customer_ids[:]
                orig_load_a = route_a.current_load
                orig_load_b = route_b.current_load
                
                # Apply swap
                route_a.customer_ids = route_a.customer_ids[:cut_a] + tail_b
                route_b.customer_ids = route_b.customer_ids[:cut_b] + tail_a
                route_a.current_load = new_load_a
                route_b.current_load = new_load_b
                
                # Evaluate
                new_cost_a = route_a.calculate_cost_inplace()
                new_cost_b = route_b.calculate_cost_inplace()
                
                feasible = route_a.is_feasible() and route_b.is_feasible()
                
                if feasible:
                    new_cost = new_cost_a + new_cost_b
                    improvement = old_cost - new_cost
                    
                    if improvement > best_improvement + 1e-6:
                        best_improvement = improvement
                        best_move = (i, j, route_a.customer_ids[:], route_b.customer_ids[:],
                                   new_load_a, new_load_b)
                
                # Rollback
                route_a.customer_ids = orig_ids_a
                route_b.customer_ids = orig_ids_b
                route_a.current_load = orig_load_a
                route_b.current_load = orig_load_b
                route_a.calculate_cost_inplace()
                route_b.calculate_cost_inplace()
            
            if global_attempts > max_attempts or pair_attempts > max_pair_attempts:
                break
    
    # Apply best move
    if best_move is not None:
        i, j, new_ids_a, new_ids_b, new_load_a, new_load_b = best_move
        solution.routes[i].customer_ids = new_ids_a
        solution.routes[j].customer_ids = new_ids_b
        solution.routes[i].current_load = new_load_a
        solution.routes[j].current_load = new_load_b
        solution.routes[i].calculate_cost_inplace()
        solution.routes[j].calculate_cost_inplace()
        solution.update_cost()
        return True
    
    return False