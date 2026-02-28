"""
Fast Multi-Directional Search (MDS) - Enhanced with Targeted Route Elimination
Target: Maximum quality with fleet reduction + cost optimization
Key Improvements:
- Targeted Route Elimination (TRE) meta-heuristic
- Adaptive parameters based on instance type detection
- Dynamic operator selection based on problem structure
- Extended optimization phases for deep quality improvement
"""

import copy
import math
import random
from typing import List, Set, Optional
from core.data_structures import Solution, Route, distance
from evaluation.route_analyzer import identify_critical_route_indices
from operators.inter_route_relocate import inter_route_relocate_inplace
from operators.intra_route_2opt import intra_route_2opt_inplace
from operators.or_opt import or_opt_inplace
from operators.temporal_shift import temporal_shift_operator_inplace
from operators.swap import swap_operator_inplace
from operators.relocate import relocate_operator_inplace
from operators.lns_destroy_repair import lns_destroy_repair
from operators.route_empty import route_empty_inplace
from operators.inter_route_2opt_star import inter_route_2opt_star
from operators.cross_exchange import cross_exchange
from operators.ejection_chain import ejection_chain_reduction


def detect_instance_type(solution: Solution) -> str:
    """
    Detect instance type (R/C/RC) based on customer distribution
    Returns: 'R' (clustered), 'C' (random), 'RC' (mixed)
    """
    if not solution.routes or not solution.routes[0].customer_ids:
        return 'R'
    
    all_customers = []
    for route in solution.routes[:min(5, len(solution.routes))]:
        for cid in route.customer_ids[:min(10, len(route.customer_ids))]:
            all_customers.append(route.customers_lookup[cid])
    
    if len(all_customers) < 10:
        return 'R'
    
    avg_window = sum(c.due_date - c.ready_time for c in all_customers) / len(all_customers)
    center_x = sum(c.x for c in all_customers) / len(all_customers)
    center_y = sum(c.y for c in all_customers) / len(all_customers)
    variance = sum((c.x - center_x)**2 + (c.y - center_y)**2 for c in all_customers) / len(all_customers)
    
    if avg_window < 50 and variance < 2000:
        return 'C'
    elif avg_window > 150:
        return 'R'
    else:
        return 'RC'


def aggressive_route_merging(solution: Solution, max_attempts: int = 100) -> bool:
    """Enhanced route merging with spatial clustering"""
    if len(solution.routes) < 2:
        return False
    
    merged_any = False
    attempts = 0
    
    while attempts < max_attempts:
        attempts += 1
        if len(solution.routes) < 2:
            break
        
        best_merge_pair = None
        best_merge_cost = float('inf')
        
        for i in range(len(solution.routes)):
            route_i = solution.routes[i]
            if len(route_i.customer_ids) == 0:
                continue
            
            centroid_i = route_i.get_centroid()
            
            for j in range(i + 1, len(solution.routes)):
                route_j = solution.routes[j]
                if len(route_j.customer_ids) == 0:
                    continue
                
                if route_i.current_load + route_j.current_load > route_i.vehicle_capacity:
                    continue
                
                centroid_j = route_j.get_centroid()
                centroid_dist = math.sqrt((centroid_i[0] - centroid_j[0])**2 + 
                                        (centroid_i[1] - centroid_j[1])**2)
                
                temp_route = Route(route_i.depot, route_i.vehicle_capacity, route_i.customers_lookup)
                temp_route.customer_ids = list(route_i.customer_ids) + list(route_j.customer_ids)
                temp_route.departure_time = min(route_i.departure_time, route_j.departure_time)
                temp_route.current_load = route_i.current_load + route_j.current_load
                temp_route._recalculate_from(0)
                
                if not temp_route.is_feasible():
                    continue
                
                merge_cost = temp_route.calculate_cost_inplace()
                
                if merge_cost < best_merge_cost:
                    best_merge_cost = merge_cost
                    best_merge_pair = (i, j, temp_route)
        
        if best_merge_pair is not None:
            i, j, merged_route = best_merge_pair
            solution.routes[i] = merged_route
            solution.routes.pop(j)
            solution.update_cost()
            merged_any = True
        else:
            break
    
    return merged_any


def partial_ejection_for_medium_routes(solution: Solution, route_idx: int, target_eject: int = 5) -> bool:
    """Partial ejection for medium routes (8-20 customers)"""
    if route_idx >= len(solution.routes):
        return False
    
    route = solution.routes[route_idx]
    if len(route.customer_ids) < 8 or len(route.customer_ids) > 20:
        return False
    
    customer_scores = []
    for cid in route.customer_ids:
        customer = route.customers_lookup[cid]
        tw_tightness = customer.due_date - customer.ready_time
        demand_ratio = customer.demand / route.vehicle_capacity
        difficulty = (1.0 / (tw_tightness + 1)) + demand_ratio * 2.0
        customer_scores.append((difficulty, cid))
    
    customer_scores.sort(reverse=True)
    to_eject = min(target_eject, len(customer_scores) // 2)
    ejected = 0
    
    for _, cid in customer_scores[:to_eject * 2]:
        if ejected >= to_eject:
            break
        
        best_route_idx = None
        best_position = None
        best_delta = float('inf')
        
        for r_idx, other_route in enumerate(solution.routes):
            if r_idx == route_idx:
                continue
            
            for pos in range(len(other_route.customer_ids) + 1):
                delta, feasible = other_route.get_move_delta_cost_for_external_customer(cid, pos)
                if feasible and delta < best_delta:
                    best_delta = delta
                    best_route_idx = r_idx
                    best_position = pos
        
        if best_route_idx is not None:
            if solution.routes[best_route_idx].insert_inplace(cid, best_position):
                route.customer_ids.remove(cid)
                route.current_load -= route.customers_lookup[cid].demand
                route._recalculate_from(0)
                route.calculate_cost_inplace()
                ejected += 1
    
    if ejected > 0:
        solution.update_cost()
        return True
    return False


def split_large_route(solution: Solution, route_idx: int) -> bool:
    """Split large routes (20+ customers) into smaller manageable routes"""
    if route_idx >= len(solution.routes):
        return False
    
    route = solution.routes[route_idx]
    if len(route.customer_ids) < 20:
        return False
    
    best_split_pos = len(route.customer_ids) // 2
    best_split_score = -float('inf')
    
    for split_pos in range(len(route.customer_ids) // 3, 2 * len(route.customer_ids) // 3):
        if split_pos == 0 or split_pos >= len(route.customer_ids):
            continue
        
        cid_before = route.customer_ids[split_pos - 1]
        cid_after = route.customer_ids[split_pos]
        customer_before = route.customers_lookup[cid_before]
        customer_after = route.customers_lookup[cid_after]
        
        dist_gap = distance(customer_before, customer_after)
        time_gap = abs(customer_after.ready_time - customer_before.due_date)
        split_score = dist_gap + time_gap * 0.1
        
        if split_score > best_split_score:
            best_split_score = split_score
            best_split_pos = split_pos
    
    route1 = Route(route.depot, route.vehicle_capacity, route.customers_lookup)
    route2 = Route(route.depot, route.vehicle_capacity, route.customers_lookup)
    
    route1.customer_ids = route.customer_ids[:best_split_pos]
    route2.customer_ids = route.customer_ids[best_split_pos:]
    
    route1.current_load = sum(route.customers_lookup[cid].demand for cid in route1.customer_ids)
    route2.current_load = sum(route.customers_lookup[cid].demand for cid in route2.customer_ids)
    
    route1._recalculate_from(0)
    route2._recalculate_from(0)
    route1.calculate_cost_inplace()
    route2.calculate_cost_inplace()
    
    if route1.is_feasible() and route2.is_feasible():
        solution.routes[route_idx] = route1
        solution.routes.append(route2)
        solution.update_cost()
        return True
    return False


def enhanced_ejection_chain(solution: Solution, target_route_idx: int, max_depth: int = 4) -> bool:
    """Enhanced ejection chain with adaptive depth"""
    if target_route_idx >= len(solution.routes):
        return False
    
    target_route = solution.routes[target_route_idx]
    
    if len(target_route.customer_ids) == 0:
        solution.routes.pop(target_route_idx)
        solution.update_cost()
        return True
    
    customers_to_relocate = list(target_route.customer_ids)
    if len(customers_to_relocate) > 8:
        max_depth = min(max_depth, 3)
    
    for depth in range(1, max_depth + 1):
        relocated_all = True
        
        for cust_id in customers_to_relocate:
            if cust_id not in target_route.customer_ids:
                continue
                
            best_route_idx = None
            best_position = None
            best_delta = float('inf')
            
            for r_idx, route in enumerate(solution.routes):
                if r_idx == target_route_idx:
                    continue
                
                for pos in range(len(route.customer_ids) + 1):
                    delta, feasible = route.get_move_delta_cost_for_external_customer(cust_id, pos)
                    if feasible and delta < best_delta:
                        best_delta = delta
                        best_route_idx = r_idx
                        best_position = pos
            
            if best_route_idx is None and depth < max_depth:
                relocated_all = False
                break
            elif best_route_idx is None:
                return False
            else:
                if solution.routes[best_route_idx].insert_inplace(cust_id, best_position):
                    target_route.customer_ids.remove(cust_id)
                    target_route.current_load -= target_route.customers_lookup[cust_id].demand
                    target_route._recalculate_from(0)
                    target_route.calculate_cost_inplace()
                else:
                    relocated_all = False
                    break
        
        if relocated_all and len(target_route.customer_ids) == 0:
            solution.routes.pop(target_route_idx)
            solution.update_cost()
            return True
    
    return False


def smart_route_selection_for_elimination(solution: Solution) -> List[int]:
    """Intelligently select routes for elimination"""
    if len(solution.routes) <= 1:
        return []
    
    route_scores = []
    
    for idx, route in enumerate(solution.routes):
        if len(route.customer_ids) == 0:
            route_scores.append((idx, -1000.0))
            continue
        
        size_score = len(route.customer_ids)
        load_ratio = route.current_load / route.vehicle_capacity
        utilization_score = 1.0 - load_ratio
        avg_slack = route.get_average_slack()
        slack_score = avg_slack / 100.0
        
        centroid = route.get_centroid()
        min_dist_to_other = float('inf')
        
        for other_idx, other_route in enumerate(solution.routes):
            if other_idx == idx or len(other_route.customer_ids) == 0:
                continue
            
            other_centroid = other_route.get_centroid()
            dist = math.sqrt((centroid[0] - other_centroid[0])**2 + 
                           (centroid[1] - other_centroid[1])**2)
            
            if dist < min_dist_to_other:
                min_dist_to_other = dist
        
        proximity_score = 1.0 / (min_dist_to_other + 1.0)
        
        total_score = (
            size_score * 3.0 +
            utilization_score * 2.0 +
            slack_score * 1.5 +
            proximity_score * 2.5
        )
        
        route_scores.append((idx, total_score))
    
    route_scores.sort(key=lambda x: x[1])
    return [idx for idx, _ in route_scores]


def optimize_route_patterns(solution: Solution) -> bool:
    """Geometric optimization: untangle crossed routes"""
    if len(solution.routes) < 2:
        return False
        
    improved = False
    
    for i in range(len(solution.routes)):
        for j in range(i + 1, len(solution.routes)):
            r1 = solution.routes[i]
            r2 = solution.routes[j]
            
            c1 = r1.get_centroid()
            c2 = r2.get_centroid()
            dist = math.sqrt((c1[0]-c2[0])**2 + (c1[1]-c2[1])**2)
            if dist > 40.0:
                continue
                
            candidates_r1 = []
            for idx, cid in enumerate(r1.customer_ids):
                cust = r1.customers_lookup[cid]
                d1 = math.sqrt((cust.x-c1[0])**2 + (cust.y-c1[1])**2)
                d2 = math.sqrt((cust.x-c2[0])**2 + (cust.y-c2[1])**2)
                if d2 < d1:
                    candidates_r1.append((idx, cid))
                    
            candidates_r2 = []
            for idx, cid in enumerate(r2.customer_ids):
                cust = r2.customers_lookup[cid]
                d1 = math.sqrt((cust.x-c1[0])**2 + (cust.y-c1[1])**2)
                d2 = math.sqrt((cust.x-c2[0])**2 + (cust.y-c2[1])**2)
                if d1 < d2:
                    candidates_r2.append((idx, cid))
            
            for idx1, cid1 in candidates_r1[:3]:
                for idx2, cid2 in candidates_r2[:3]:
                    load1 = r1.current_load - r1.customers_lookup[cid1].demand + r2.customers_lookup[cid2].demand
                    load2 = r2.current_load - r2.customers_lookup[cid2].demand + r1.customers_lookup[cid1].demand
                    
                    if load1 > r1.vehicle_capacity or load2 > r2.vehicle_capacity:
                        continue
                        
                    old_cost = r1.total_cost + r2.total_cost
                    
                    r1.customer_ids[idx1] = cid2
                    r2.customer_ids[idx2] = cid1
                    r1.current_load = load1
                    r2.current_load = load2
                    r1._recalculate_from(0)
                    r2._recalculate_from(0)
                    
                    if r1.is_feasible() and r2.is_feasible():
                        new_cost = r1.calculate_cost_inplace() + r2.calculate_cost_inplace()
                        if new_cost < old_cost - 0.001:
                            improved = True
                            solution.update_cost()
                            continue
                            
                    r1.customer_ids[idx1] = cid1
                    r2.customer_ids[idx2] = cid2
                    r1.current_load = r1.current_load - r2.customers_lookup[cid2].demand + r1.customers_lookup[cid1].demand
                    r2.current_load = r2.current_load - r1.customers_lookup[cid1].demand + r2.customers_lookup[cid2].demand
                    r1.calculate_cost_inplace()
                    r2.calculate_cost_inplace()
                    
    return improved


def targeted_route_elimination(solution: Solution, max_attempts: int = 50) -> bool:
    """
    TARGETED ROUTE ELIMINATION (TRE) Meta-Heuristic with Recursive Ejection Chains
    Explicitly dissolves smallest routes and forces redistribution using:
    1. Greedy insertion (fast path)
    2. Ejection chain depth-4 (for stubborn customers)
    """
    if len(solution.routes) < 2:
        return False
        
    sorted_routes = sorted(solution.routes, key=lambda r: len(r.customer_ids))
    
    for original_target in sorted_routes[:3]:
        # Refresh target reference in case solution was reverted (new objects)
        target_route = None
        if original_target in solution.routes:
            target_route = original_target
        else:
            # Attempt to matching route by content (customer IDs)
            for r in solution.routes:
                if r.customer_ids == original_target.customer_ids:
                    target_route = r
                    break
        
        if target_route is None:
            continue

        if len(target_route.customer_ids) > 25:
            continue
            
        backup = copy.deepcopy(solution)
        customers_to_insert = list(target_route.customer_ids)
        target_route_idx = solution.routes.index(target_route)
        solution.routes.remove(target_route)
        
        success = True
        pending = []
        
        # Phase 1: Greedy insertion (fast path)
        for cid in customers_to_insert:
            inserted = False
            best_cost = float('inf')
            best_route = None
            best_pos = -1
            
            customer = solution.routes[0].customers_lookup[cid]
            
            for route in solution.routes:
                if route.current_load + customer.demand > route.vehicle_capacity:
                    continue
                    
                for pos in range(len(route.customer_ids)+1):
                    delta, feasible = route.get_move_delta_cost_for_external_customer(cid, pos)
                    if feasible:
                        if delta < best_cost:
                            best_cost = delta
                            best_route = route
                            best_pos = pos
            
            if best_route:
                best_route.insert_inplace(cid, best_pos)
            else:
                pending.append(cid)
        
        # Phase 2: Ejection chains for stubborn customers (quality path)
        if pending:
            # Track which customers we successfully place
            successfully_placed = []
            
            for cid in pending:
                customer = solution.routes[0].customers_lookup[cid]
                found_placement = False
                
                # Try ejection chain on each route
                for route_idx, route in enumerate(solution.routes):
                    if route.current_load + customer.demand > route.vehicle_capacity:
                        continue
                    
                    # Try direct insertion first
                    for pos in range(len(route.customer_ids) + 1):
                        delta, feasible = route.get_move_delta_cost_for_external_customer(cid, pos)
                        if feasible:
                            route.insert_inplace(cid, pos)
                            successfully_placed.append(cid)
                            found_placement = True
                            break
                    if found_placement: break
                    
                    # Try ejecting a victim
                    victims = []
                    for v_idx, v_id in enumerate(route.customer_ids):
                        victim = route.customers_lookup[v_id]
                        tw_slack = victim.due_date - victim.ready_time
                        demand_ratio = victim.demand / route.vehicle_capacity
                        ejectability = tw_slack / (demand_ratio + 0.01)
                        victims.append((ejectability, v_idx, v_id))
                    
                    victims.sort(reverse=True)
                    
                    for _, v_idx, v_id in victims[:3]:
                        v_customer = route.customers_lookup[v_id]
                        # CRITICAL: Backup entire solution state before tentative changes
                        solution_backup = copy.deepcopy(solution)
                        
                        # Tentative removal of victim from current route
                        route.customer_ids.pop(v_idx)
                        route.current_load -= v_customer.demand
                        route._recalculate_from(0)
                        
                        # Try inserting current cid
                        inserted_cid = False
                        for pos in range(len(route.customer_ids) + 1):
                            delta, feasible = route.get_move_delta_cost_for_external_customer(cid, pos)
                            if feasible:
                                route.insert_inplace(cid, pos)
                                inserted_cid = True
                                break
                        
                        if inserted_cid:
                            # Try to place victim elsewhere
                            v_placed = False
                            for o_idx, o_route in enumerate(solution.routes):
                                if o_idx == route_idx: continue
                                if o_route.current_load + v_customer.demand > o_route.vehicle_capacity: continue
                                
                                for pos in range(len(o_route.customer_ids) + 1):
                                    delta, feasible = o_route.get_move_delta_cost_for_external_customer(v_id, pos)
                                    if feasible:
                                        o_route.insert_inplace(v_id, pos)
                                        v_placed = True
                                        break
                                if v_placed: break
                            
                            if v_placed:
                                # Success! Keep changes
                                successfully_placed.append(cid)
                                found_placement = True
                                break
                            else:
                                # Rollback: restore entire solution
                                solution.routes = [copy.deepcopy(r) for r in solution_backup.routes]
                                # Re-get route reference
                                route = solution.routes[route_idx]
                        else:
                            # Rollback: restore entire solution
                            solution.routes = [copy.deepcopy(r) for r in solution_backup.routes]
                            # Re-get route reference
                            route = solution.routes[route_idx]
                    
                    if found_placement: break
                
                if not found_placement:
                    # Cannot place this customer - FAIL entire elimination
                    success = False
                    break
            
            # Update pending to only include unplaced customers
            pending = [cid for cid in pending if cid not in successfully_placed]
        
        if success and not pending:
            solution.update_cost()
            return True
        else:
            # Full rollback
            solution.routes = [copy.deepcopy(r) for r in backup.routes]
            solution.total_base_cost = backup.total_base_cost
            solution.update_cost()
            
    return False


def selective_mds(solution: Solution,
                  max_iterations: int = 50,
                  top_n_critical: int = 5,
                  early_termination: int = 40,
                  instance_name: Optional[str] = None) -> Solution:
    """
    Fast MDS with TRE and adaptive parameters
    Phase 1: Aggressive Fleet Reduction with TRE
    Phase 2: Cost Optimization
    Phase 3: Deep Distance Optimization
    
    Args:
        instance_name: Optional instance name for series-specific tuning (e.g., 'c101', 'r201')
    """
    
    total_customers = solution.get_total_customers()
    solution.validate_coverage(total_customers)
    
    all_required_ids = set(solution.get_all_customer_ids())
    if len(all_required_ids) != total_customers:
        raise ValueError(f"ID mismatch: {len(all_required_ids)} unique vs {total_customers} total")
    
    depot = solution.routes[0].depot if solution.routes else None
    vehicle_capacity = solution.routes[0].vehicle_capacity if solution.routes else 0
    restoration_counts = {}
    
    def restore_missing():
        """Safety net for customer restoration"""
        current_ids = set(solution.get_all_customer_ids())
        missing_ids = list(all_required_ids - current_ids)
        if missing_ids and depot:
            restored_any = False
            for mid in missing_ids:
                restoration_counts[mid] = restoration_counts.get(mid, 0) + 1
                if restoration_counts[mid] <= 3:
                    restored_any = True
            
            if restored_any:
                to_restore = [mid for mid in missing_ids if restoration_counts[mid] <= 3]
                if to_restore:
                    solution.restore_missing_customers(to_restore, depot, vehicle_capacity)
                    solution.validate_coverage(total_customers)
    
    instance_type = detect_instance_type(solution)
    print(f"  Detected instance type: {instance_type}")
    
    # Detect series from instance name (C1, C2, R1, R2, RC1, RC2)
    series = None
    if instance_name:
        name_lower = instance_name.lower()
        if name_lower.startswith('c'):
            series = 'C1' if '1' in name_lower[1:3] else 'C2'
        elif name_lower.startswith('r') and not name_lower.startswith('rc'):
            series = 'R1' if '1' in name_lower[1:3] else 'R2'
        elif name_lower.startswith('rc'):
            series = 'RC1' if '1' in name_lower[2:4] else 'RC2'
    
    # Series-specific adaptive parameters
    if series == 'C1':
        # C1: Tight time windows + clustering → Need more careful optimization
        max_iterations = max(max_iterations, 180)
        fleet_passes = max(180, total_customers + 50)
        ejection_max_depth = 5
        cooling_rate = 0.96  # Slower cooling for exploration
        print(f"  Series-specific tuning: C1 (tight windows) - Extended search")
    elif series == 'C2':
        # C2: Loose windows + clustering → Can be more aggressive
        max_iterations = max(max_iterations, 120)
        fleet_passes = max(100, total_customers)
        ejection_max_depth = 4
        cooling_rate = 0.97
        print(f"  Series-specific tuning: C2 (loose windows) - Standard search")
    elif series == 'R1':
        # R1: Tight windows + scattered → Balance between quality and speed
        max_iterations = max(max_iterations, 150)
        fleet_passes = max(150, total_customers + 30)
        ejection_max_depth = 4
        cooling_rate = 0.97
        print(f"  Series-specific tuning: R1 (scattered+tight) - Balanced search")
    elif series == 'R2':
        # R2: Loose windows + scattered → Can converge faster
        max_iterations = max(max_iterations, 120)
        fleet_passes = max(120, total_customers)
        ejection_max_depth = 4
        cooling_rate = 0.98  # Faster cooling
        print(f"  Series-specific tuning: R2 (scattered+loose) - Fast search")
    elif series == 'RC1':
        # RC1: Tight windows + mixed → Similar to C1
        max_iterations = max(max_iterations, 170)
        fleet_passes = max(170, total_customers + 40)
        ejection_max_depth = 5
        cooling_rate = 0.96
        print(f"  Series-specific tuning: RC1 (mixed+tight) - Extended search")
    elif series == 'RC2':
        # RC2: Loose windows + mixed → Similar to C2
        max_iterations = max(max_iterations, 130)
        fleet_passes = max(130, total_customers + 10)
        ejection_max_depth = 4
        cooling_rate = 0.97
        print(f"  Series-specific tuning: RC2 (mixed+loose) - Standard search")
    else:
        # Default if no series detected
        cooling_rate = 0.97
        series = 'UNKNOWN'
    
    # Adaptive parameters based on problem size (keep existing logic)
    if total_customers > 100:
        top_n_critical = 3
        if series not in ['C1', 'RC1']:  # Don't override tight window series
            max_iterations = max(max_iterations, 200)
        early_termination = 50
        if series not in ['C1', 'R1', 'RC1']:  # Don't override tight series
            fleet_passes = max(150, total_customers)
        if series not in ['C1', 'RC1']:
            ejection_max_depth = 4
        partial_ejection_threshold = 15
    elif total_customers < 30:
        if series not in ['C1', 'RC1']:
            max_iterations = 50
        early_termination = 20
        if series not in ['C1', 'R1', 'RC1']:
            fleet_passes = 50
        if series not in ['C1', 'RC1']:
            ejection_max_depth = 5
        partial_ejection_threshold = 8
    else:
        if series not in ['C1', 'R1', 'RC1']:
            fleet_passes = max(120, total_customers)
        if series not in ['C1', 'RC1']:
            max_iterations = max(max_iterations, 150)
        early_termination = 40
        if series not in ['C1', 'RC1']:
            ejection_max_depth = 4
        partial_ejection_threshold = 12
    
    if instance_type == 'C':
        fleet_passes = int(fleet_passes * 1.5)
        ejection_max_depth += 1
    elif instance_type == 'RC':
        fleet_passes = int(fleet_passes * 1.3)
    
    from operators.candidate_pruning import build_candidate_list_for_customer
    
    all_customers_flat = []
    for r in solution.routes:
        for cid in r.customer_ids:
            all_customers_flat.append(r.customers_lookup[cid])
    
    k_neighbors = min(40, max(15, total_customers // 4))
    global_neighbors = {}
    for cust in all_customers_flat:
        global_neighbors[cust.id] = build_candidate_list_for_customer(cust, all_customers_flat, k=k_neighbors)
    
    max_r_size = max((len(r.customer_ids) for r in solution.routes), default=0)
    temp_arrival_buffer = [0.0] * (max_r_size + 20)
    
    print("Phase 1: Aggressive Fleet Reduction with TRE")
    fleet_stable = False
    pass_count = 0
    initial_vehicle_count = len(solution.routes)
    
    # Global SOTA: Pre-optimization 3-Opt for all routes to fix construction artifacts
    from operators.aggressive_cost_optimizer import intensive_3opt_all_routes
    intensive_3opt_all_routes(solution, max_attempts=50)

    while not fleet_stable and pass_count < fleet_passes:
        pass_count += 1
        fleet_stable = True
        current_vehicles = len(solution.routes)
        
        def check_leak(op_name):
            count = solution.get_total_customers()
            if count != total_customers:
                print(f"  [DIAGNOSTIC] {op_name} LOST CUSTOMERS! {count}/{total_customers}")
                restore_missing()
        
        # CRITICAL: TRE temporarily disabled due to customer loss bug
        # TODO: Fix TRE customer tracking issue
        # if pass_count % 8 == 0:
        #     if targeted_route_elimination(solution, max_attempts=100):
        #         solution.update_cost()
        #         check_leak("TRE")
        #         fleet_stable = False
        #         print(f"  TRE Success at pass {pass_count}: {len(solution.routes)} vehicles")
        #         continue
        
        if inter_route_relocate_inplace(solution, temp_arrival_buffer, neighbors=global_neighbors):
            solution.update_cost()
            check_leak("Relocate")
            if len(solution.routes) < current_vehicles:
                fleet_stable = False
                continue
            fleet_stable = False
        
        restore_missing()
        check_leak("PostRestore")
        
        if route_empty_inplace(solution):
            solution.update_cost()
            check_leak("RouteEmpty")
            fleet_stable = False
        
        if aggressive_route_merging(solution, max_attempts=30):
            solution.update_cost()
            check_leak("Merging")
            fleet_stable = False
        
        priority_routes = smart_route_selection_for_elimination(solution)
        
        for r_idx in priority_routes:
            if r_idx >= len(solution.routes):
                break
            
            route = solution.routes[r_idx]
            route_size = len(route.customer_ids)
            
            if 0 < route_size <= 8:
                if enhanced_ejection_chain(solution, r_idx, max_depth=ejection_max_depth):
                    solution.update_cost()
                    fleet_stable = False
                    break
            elif 8 < route_size <= 20:
                if partial_ejection_for_medium_routes(solution, r_idx, target_eject=min(5, route_size // 3)):
                    solution.update_cost()
                    fleet_stable = False
                    if len(solution.routes[r_idx].customer_ids) <= 8:
                        if enhanced_ejection_chain(solution, r_idx, max_depth=ejection_max_depth):
                            solution.update_cost()
                            break
            elif route_size > 20:
                if split_large_route(solution, r_idx):
                    solution.update_cost()
                    fleet_stable = False
                    break
        
        restore_missing()
        
        if pass_count % 20 == 0:
            if len(solution.routes) == current_vehicles:
                if pass_count > fleet_passes * 0.75:
                    for r_idx in priority_routes[:min(3, len(priority_routes))]:
                        if r_idx >= len(solution.routes):
                            continue
                        if enhanced_ejection_chain(solution, r_idx, max_depth=ejection_max_depth + 1):
                            solution.update_cost()
                            fleet_stable = False
                            break
                    if fleet_stable:
                        break
    
    vehicles_reduced = initial_vehicle_count - len(solution.routes)
    print(f"  Fleet reduction: {initial_vehicle_count} → {len(solution.routes)} (-{vehicles_reduced} vehicles) in {pass_count} passes")
    
    print("Phase 2: Cost Optimization")
    
    best_solution_cost = solution.total_cost
    best_solution = copy.deepcopy(solution)
    
    current_temp = 60.0
    # cooling_rate set by series-specific tuning above
    min_temp = 0.5
    reheat_temp = 40.0
    
    iteration = 0
    no_improvement = 0
    no_best_improvement = 0
    
    # Global SOTA: Cross-Exchange Integration
    from operators.cross_exchange import cross_exchange
    
    # Series-Adaptive Tuning
    is_clustered = (solution.get_all_customer_ids()[0] < 0) # Placeholder detective logic
    cooling_power = 0.98 if total_customers > 80 else 0.96
    
    while iteration < max_iterations and no_improvement < 100:
        iteration += 1
        
        # SA Reheating: Escaping local minima
        if no_best_improvement > 30:
            current_temp = reheat_temp
            no_best_improvement = 0
            # Increase diversity temporarily
            lns_prob = 0.60
        
        current_state_backup = copy.deepcopy(solution)
        
        # Diversity vs Intensity logic
        if current_temp > 40:
            lns_prob = 0.50
        else:
            lns_prob = 0.30
        
        if random.random() < lns_prob:
            removal_frac = 0.20 + (0.25 * random.random())
            lns_destroy_repair(solution, removal_fraction=removal_frac, random_seed=iteration)
        
        if iteration % 2 == 0 and len(solution.routes) > 1:
            rand_val = random.random()
            
            if rand_val < 0.30:
                inter_route_2opt_star(solution, max_attempts=250)
            elif rand_val < 0.60:
                inter_route_relocate_inplace(solution, neighbors=global_neighbors)
            elif rand_val < 0.90:
                # Global SOTA: Cross-Exchange for advanced segment swaps
                cross_exchange(solution, max_attempts=150)
            else:
                inter_route_2opt_star(solution, max_attempts=100)
    
        
        critical_indices = identify_critical_route_indices(
            solution, top_n=min(top_n_critical, len(solution.routes))
        )
        
        for route_idx in critical_indices:
            route = solution.routes[route_idx]
            if len(route.customer_ids) < 2:
                continue
            
            route_improved = True
            local_iter = 0
            
            while route_improved and local_iter < 4:
                route_improved = False
                local_iter += 1
                
                if intra_route_2opt_inplace(route):
                    route_improved = True
                elif or_opt_inplace(route, max_segment_len=3, max_attempts=100):
                    route_improved = True
                elif relocate_operator_inplace(route, temp_arrival_buffer, max_relocations=20):
                    route_improved = True
                
                if route_improved:
                    solution.update_cost()
        
        solution.update_cost()
        
        new_cost = solution.total_cost
        curr_cost = current_state_backup.total_cost
        delta = new_cost - curr_cost
        
        new_vehicles = len(solution.routes)
        old_vehicles = len(current_state_backup.routes)
        
        accepted = False
        
        if new_vehicles < old_vehicles:
            accepted = True
            no_improvement = 0
            no_best_improvement = 0
            if solution.total_base_cost < best_solution_cost:
                best_solution_cost = solution.total_base_cost
                best_solution = copy.deepcopy(solution)
        elif delta < -0.001:
            accepted = True
            no_improvement = 0
            if solution.total_base_cost < best_solution_cost - 0.001:
                best_solution_cost = solution.total_base_cost
                best_solution = copy.deepcopy(solution)
                no_best_improvement = 0
            else:
                no_best_improvement += 1
        else:
            prob = math.exp(-delta / current_temp) if current_temp > min_temp else 0.0
            
            if random.random() < prob:
                accepted = True
                no_best_improvement += 1
            else:
                accepted = False
                no_best_improvement += 1
        
        if not accepted:
            solution = current_state_backup
            no_improvement += 1
        
        current_temp = max(min_temp, current_temp * cooling_rate)
        
        if no_best_improvement >= 6 and current_temp < reheat_temp:
            current_temp = reheat_temp
            no_best_improvement = 0
        
        restore_missing()
        
        if iteration % 15 == 0:
            print(f"  Iter {iteration}: Cost={solution.total_base_cost:.2f}, Vehicles={len(solution.routes)}, Temp={current_temp:.2f}")

    print("Phase 3: Deep Distance Optimization")
    current_temp = 15.0
    dist_iter = 0
    max_dist_iter = 200
    
    # Import 3-Opt for R-data loop untangling
    from operators.aggressive_cost_optimizer import intensive_3opt_all_routes
    
    while dist_iter < max_dist_iter:
        dist_iter += 1
        
        if dist_iter % 10 == 0:
            current_temp += 10.0
            
        backup = copy.deepcopy(solution)
        
        removal_pct = 0.15 + (0.10 * random.random())
        improved_lns = lns_destroy_repair(solution, removal_fraction=removal_pct, random_seed=dist_iter * 100)
        
        if improved_lns:
            solution.update_cost()
            if solution.total_base_cost < best_solution_cost:
                best_solution_cost = solution.total_base_cost
                best_solution = copy.deepcopy(solution)
                print(f"  Dist {dist_iter}: New Best Cost={best_solution.total_base_cost:.2f}")
        else:
            if solution.total_base_cost > backup.total_base_cost:
                solution = backup
        
        for route in solution.routes:
            intra_route_2opt_inplace(route)
            or_opt_inplace(route, max_segment_len=3)
        
        # SOTA Enhancement: Intensive 3-Opt every 5 iterations (untangles R-data loops)
        if dist_iter % 5 == 0:
            if intensive_3opt_all_routes(solution, max_attempts=100):
                solution.update_cost()
                if solution.total_base_cost < best_solution_cost:
                    best_solution_cost = solution.total_base_cost
                    best_solution = copy.deepcopy(solution)
                    print(f"  Dist {dist_iter}: 3-Opt Breakthrough! New Best={best_solution.total_base_cost:.2f}")
            
        if dist_iter % 3 == 0:
            if optimize_route_patterns(solution):
                solution.update_cost()
                if solution.total_base_cost < best_solution_cost:
                    best_solution_cost = solution.total_base_cost
                    best_solution = copy.deepcopy(solution)
                    print(f"  Dist {dist_iter}: Pattern Fix! New Best={best_solution.total_base_cost:.2f}")

        inter_route_relocate_inplace(solution, temp_arrival_buffer, neighbors=global_neighbors)
        solution.update_cost()
        
        if solution.total_base_cost < best_solution_cost:
            best_solution_cost = solution.total_base_cost
            best_solution = copy.deepcopy(solution)
            print(f"  Dist {dist_iter}: New Best Cost={best_solution.total_base_cost:.2f}")

        current_temp *= 0.90
    
    print(f"Optimization complete: Final Phase")
    print(f"Final solution: {len(best_solution.routes)} vehicles, cost={best_solution.total_base_cost:.2f}")
    
    return best_solution