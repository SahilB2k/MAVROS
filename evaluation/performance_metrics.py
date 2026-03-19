"""
Performance metrics and comparison utilities
Minimal memory footprint
"""

from typing import Dict
from core.data_structures import Solution

# Solomon Best-Known Solutions (vehicles, cost)
# Source: Homberger & Gehring (1999) + published benchmark updates
SOLOMON_BKS = {
    "C101": (10, 828.94), "C102": (10, 828.94), "C103": (10, 828.06),
    "C104": (10, 824.78), "C105": (10, 828.94), "C106": (10, 828.94),
    "C107": (10, 828.94), "C108": (10, 828.94), "C109": (10, 828.94),
    "C201": (3,  591.56), "C202": (3,  591.56), "C203": (3,  591.17),
    "C204": (3,  590.60), "C205": (3,  588.88), "C206": (3,  588.49),
    "C207": (3,  588.29), "C208": (3,  588.32),
    "R101": (19, 1650.80), "R102": (17, 1486.12), "R103": (13, 1292.68),
    "R104": (9,  1007.24), "R105": (14, 1377.11), "R106": (12, 1251.98),
    "R107": (10, 1104.66), "R108": (9,   960.88), "R109": (11, 1194.73),
    "R110": (10, 1118.84), "R111": (10, 1096.72), "R112": (9,   982.14),
    "R201": (4,  1252.37), "R202": (3,  1191.70), "R203": (3,  939.50),
    "R204": (2,   825.52), "R205": (3,   994.42), "R206": (3,  906.14),
    "R207": (2,   890.61), "R208": (2,   726.82), "R209": (3,  909.16),
    "R210": (3,   939.34), "R211": (2,   885.71),
    "RC101": (14, 1696.94), "RC102": (12, 1554.75), "RC103": (11, 1261.67),
    "RC104": (10, 1135.48), "RC105": (13, 1629.44), "RC106": (11, 1424.73),
    "RC107": (11, 1230.48), "RC108": (10, 1139.82),
    "RC201": (4,  1406.91), "RC202": (3,  1365.65), "RC203": (3,  1049.62),
    "RC204": (3,   798.46), "RC205": (4,  1297.19), "RC206": (3,  1146.32),
    "RC207": (3,  1061.14), "RC208": (3,   828.14),
}


def _get_bks(instance_name: str):
    """Return (bks_vehicles, bks_cost) or (None, None) if unknown."""
    key = instance_name.upper().replace(".TXT", "").replace(".SOL", "")
    bks = SOLOMON_BKS.get(key)
    return (bks[0], bks[1]) if bks else (None, None)


def print_solution_stats(solution: Solution, stats: Dict = None):
    """
    Print solution statistics
    """
    # Display actual routing cost (base cost), not the penalized cost used internally
    print(f"Total Cost: {solution.total_base_cost:.2f}")
    print(f"Number of Vehicles: {solution.num_vehicles}")
    print(f"Feasible: {solution.is_feasible()}")
    
    if stats:
        print(f"\nAlgorithm Statistics:")
        # Use get() with defaults to handle missing keys gracefully
        initial_cost = stats.get('initial_cost', solution.total_cost)
        final_cost = stats.get('final_cost', solution.total_cost)
        improvement = stats.get('improvement', stats.get('improvement_pct', 0.0))
        mih_time = stats.get('mih_time', 0.0)
        mds_time = stats.get('mds_time', 0.0)
        total_time = stats.get('total_time', 0.0)
        
        print(f"  Initial Cost (after MIH): {initial_cost:.2f}")
        print(f"  Final Cost (after MDS): {final_cost:.2f}")
        print(f"  Improvement: {improvement:.2f}%")
        if mih_time > 0 or mds_time > 0 or total_time > 0:
            print(f"  MIH Time: {mih_time:.3f}s")
            print(f"  MDS Time: {mds_time:.3f}s")
            print(f"  Total Time: {total_time:.3f}s")

        # ── NEW METRICS ──────────────────────────────────────────────────
        instance_name = stats.get('instance_name', '')
        bks_veh, bks_cost = _get_bks(instance_name)
        solve_t = stats.get('solve_time', total_time)
        nc = stats.get('num_customers', 0)

        # 1. Optimality gap + vehicle gap vs BKS
        if bks_cost and final_cost > 0:
            gap = (final_cost - bks_cost) / bks_cost * 100.0
            print(f"\nBenchmark Comparison (vs Solomon BKS):")
            print(f"  BKS Cost:                {bks_cost:.2f}")
            print(f"  Optimality Gap:          {gap:+.2f}%")
        if bks_veh is not None:
            vgap = solution.num_vehicles - bks_veh
            print(f"  BKS Vehicles:            {bks_veh}  (gap: {vgap:+d})")

        # 2. Per-customer runtime
        if nc > 0 and solve_t > 0:
            print(f"\nEfficiency Metrics:")
            print(f"  Per-Customer Runtime:    {solve_t / nc * 1000:.2f} ms/customer")

        # 3. Improvement rate (cost saved per second of compute)
        if initial_cost > 0 and final_cost > 0 and solve_t > 0:
            print(f"  Improvement Rate:        {(initial_cost - final_cost) / solve_t:.2f} cost/s")

        # 4. Solution stability CV across multi-start runs
        all_costs = stats.get('all_run_costs')
        if all_costs and len(all_costs) > 1:
            import statistics as _st
            mean_c = _st.mean(all_costs)
            cv = (_st.stdev(all_costs) / mean_c * 100) if mean_c > 0 else 0.0
            print(f"  Stability (CV):          {cv:.4f}%")

        # 5. Feasibility rate across multi-start runs
        all_feas = stats.get('all_run_feasible')
        if all_feas:
            print(f"  Feasibility Rate:        {sum(all_feas) / len(all_feas) * 100:.1f}%")

        # 6. Vehicle utilisation
        vc = stats.get('vehicle_capacity', 0)
        if vc > 0:
            loads = [getattr(r, 'total_load', None) for r in solution.routes]
            loads = [l for l in loads if l is not None]
            if loads:
                print(f"  Vehicle Utilisation:     {sum(l/vc for l in loads)/len(loads)*100:.1f}%")

        # 7. Route compactness
        if nc > 0 and solution.num_vehicles > 0:
            print(f"  Route Compactness:       {nc / solution.num_vehicles:.2f} customers/route")

        # 8. Efficiency score  1/(gap_fraction * solve_time) — higher is better
        if bks_cost and final_cost > 0 and solve_t > 0:
            g = max(abs(final_cost - bks_cost) / bks_cost, 1e-4)
            print(f"  Efficiency Score:        {min(1.0 / (g * solve_t), 1e6):.4f}")
        # ── END NEW METRICS ──────────────────────────────────────────────

    print(f"\nRoute Details:")
    for i, route in enumerate(solution.routes):
        waiting_time = route.get_waiting_time()
        print(f"  Route {i+1}: {len(route.customer_ids)} customers, "
              f"cost={route.total_cost:.2f}, waiting={waiting_time:.2f}")


def compare_solutions(stats_custom: Dict, stats_ortools: Dict):
    """
    Compare custom solution with OR-Tools solution
    """
    print(f"{'Metric':<30} {'Custom':<15} {'OR-Tools':<15} {'Difference':<15}")
    print("-" * 75)
    
    cost_custom = stats_custom['final_cost']
    cost_ortools = stats_ortools.get('cost', 0)
    cost_diff = cost_custom - cost_ortools
    cost_pct = (cost_diff / cost_ortools * 100) if cost_ortools > 0 else 0
    
    print(f"{'Total Cost':<30} {cost_custom:<15.2f} {cost_ortools:<15.2f} {cost_diff:+.2f} ({cost_pct:+.2f}%)")
    
    time_custom = stats_custom['total_time']
    time_ortools = stats_ortools.get('time', 0)
    speedup = time_ortools / time_custom if time_custom > 0 else 0
    
    print(f"{'Solve Time (s)':<30} {time_custom:<15.3f} {time_ortools:<15.3f} {speedup:.1f}x speedup")
    
    vehicles_custom = stats_custom['num_routes']
    vehicles_ortools = stats_ortools.get('num_vehicles', 0)
    
    print(f"{'Number of Vehicles':<30} {vehicles_custom:<15} {vehicles_ortools:<15} {vehicles_custom - vehicles_ortools:+d}")

    # ── NEW COMPARISON METRICS ───────────────────────────────────────────
    instance_name = stats_custom.get('instance_name', '')
    bks_veh, bks_cost = _get_bks(instance_name)
    solve_t_c = stats_custom.get('solve_time', stats_custom.get('total_time', 0))
    solve_t_o = stats_ortools.get('time', 0)
    nc = stats_custom.get('num_customers', 0)

    # Optimality gap vs BKS for both solvers
    if bks_cost and bks_cost > 0:
        gap_c = (cost_custom  - bks_cost) / bks_cost * 100
        gap_o = (cost_ortools - bks_cost) / bks_cost * 100
        winner = "◀ Custom" if gap_c < gap_o else "◀ OR-Tools"
        print(f"{'Optimality Gap vs BKS':<30} {gap_c:<+15.2f} {gap_o:<+15.2f} {winner}")

    # Vehicle gap vs BKS
    if bks_veh is not None:
        vg_c = vehicles_custom  - bks_veh
        vg_o = vehicles_ortools - bks_veh
        winner = "◀ Custom" if vg_c < vg_o else "◀ OR-Tools"
        print(f"{'Vehicle Gap vs BKS':<30} {vg_c:<+15d} {vg_o:<+15d} {winner}")

    # Per-customer runtime
    if nc > 0 and solve_t_c > 0:
        pc_c = solve_t_c / nc * 1000
        pc_o = solve_t_o / nc * 1000 if solve_t_o > 0 else 0
        winner = "◀ Custom" if pc_c < pc_o else "◀ OR-Tools"
        print(f"{'Per-Customer Runtime(ms)':<30} {pc_c:<15.2f} {pc_o:<15.2f} {winner}")

    # Improvement rate
    init_c = stats_custom.get('initial_cost', cost_custom)
    if init_c > cost_custom and solve_t_c > 0:
        imp_c = (init_c - cost_custom) / solve_t_c
        imp_o = stats_ortools.get('improvement_rate', 0)
        winner = "◀ Custom" if imp_c > imp_o else "◀ OR-Tools"
        print(f"{'Improvement Rate(cost/s)':<30} {imp_c:<15.2f} {imp_o:<15.2f} {winner}")

    # Feasibility rate
    all_feas = stats_custom.get('all_run_feasible')
    if all_feas:
        fr_c = sum(all_feas) / len(all_feas) * 100
        fr_o = stats_ortools.get('feasibility_rate', 1.0) * 100  # stored as fraction 0-1
        winner = "◀ Custom" if fr_c > fr_o else "◀ OR-Tools"
        print(f"{'Feasibility Rate (%)':<30} {fr_c:<15.1f} {fr_o:<15.1f} {winner}")

    # Solution stability CV
    all_costs = stats_custom.get('all_run_costs')
    if all_costs and len(all_costs) > 1:
        import statistics as _st
        mean_c = _st.mean(all_costs)
        cv_c = (_st.stdev(all_costs) / mean_c * 100) if mean_c > 0 else 0.0
        cv_o = stats_ortools.get('cv_cost', 0) * 100
        winner = "◀ Custom" if cv_c < cv_o else "◀ OR-Tools"
        print(f"{'Stability CV (%)':<30} {cv_c:<15.4f} {cv_o:<15.4f} {winner}")

    # Efficiency score
    if bks_cost and bks_cost > 0 and solve_t_c > 0:
        g_c = max(abs(cost_custom  - bks_cost) / bks_cost, 1e-4)
        g_o = max(abs(cost_ortools - bks_cost) / bks_cost, 1e-4)
        eff_c = min(1.0 / (g_c * solve_t_c), 1e6)
        eff_o = min(1.0 / (g_o * solve_t_o), 1e6) if solve_t_o > 0 else 0
        winner = "◀ Custom" if eff_c > eff_o else "◀ OR-Tools"
        print(f"{'Efficiency Score':<30} {eff_c:<15.4f} {eff_o:<15.4f} {winner}")
    # ── END NEW COMPARISON METRICS ───────────────────────────────────────

    print(f"\nQuality Gap: {abs(cost_pct):.2f}%")
    print(f"Speedup: {speedup:.1f}x faster")


def calculate_optimality_gap(custom_cost: float, optimal_cost: float) -> float:
    """
    Calculate optimality gap percentage
    """
    if optimal_cost == 0:
        return 0.0
    return ((custom_cost - optimal_cost) / optimal_cost) * 100