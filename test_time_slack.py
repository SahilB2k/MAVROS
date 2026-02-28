"""
Quick test of time-slack-aware operators on 6 representative instances.

Compares performance against baseline results to validate improvements.
Target: C1 improves, others maintain or improve.

Test instances:
- C101 (tight, clustered)
- C201 (loose, clustered)
- R101 (tight, random)
- R201 (loose, random)
- RC101 (tight, mixed)
- RC201 (loose, mixed)
"""

import time
import pandas as pd
from algorithms.multi_start import multi_start_solve
from core.solomon_loader import load_solomon_instance

# Best Known Solutions (BKS) for comparison
BEST_KNOWN_SOLUTIONS = {
    'c101': (10, 828.94),
    'c201': (3, 591.56),
    'r101': (19, 1650.80),
    'r201': (4, 1252.37),
    'rc101': (14, 1696.95),
    'rc201': (4, 1406.94),
}

TEST_INSTANCES = ['c101', 'c201', 'r101', 'r201', 'rc101', 'rc201']

# Baseline results from benchmark_multistart_20260228_064625.csv
BASELINE_RESULTS = {
    'c101': {'vehicles': 10, 'cost': 828.94, 'gap_pct': 0.00},
    'c201': {'vehicles': 3, 'cost': 591.56, 'gap_pct': 0.00},
    'r101': {'vehicles': 20, 'cost': 1698.06, 'gap_pct': 2.86},
    'r201': {'vehicles': 4, 'cost': 1175.89, 'gap_pct': -6.11},
    'rc101': {'vehicles': 15, 'cost': 1742.78, 'gap_pct': 2.70},
    'rc201': {'vehicles': 4, 'cost': 1298.31, 'gap_pct': -7.74},
}


def calculate_gap(vehicles, cost, bks_vehicles, bks_cost):
    """Calculate gap percentage relative to BKS"""
    if vehicles != bks_vehicles:
        vehicle_penalty = (vehicles - bks_vehicles) * 1000
        return ((cost + vehicle_penalty - bks_cost) / bks_cost) * 100
    return ((cost - bks_cost) / bks_cost) * 100


def run_test():
    """Run test on 6 representative instances"""
    
    print("=" * 80)
    print("TIME SLACK-AWARE OPERATORS TEST")
    print("=" * 80)
    print(f"\nTesting on 6 representative instances with n_starts=5")
    print(f"Purpose: Validate improvements without degrading other series\n")
    
    results = []
    
    for instance_name in TEST_INSTANCES:
        print(f"\n{'='*60}")
        print(f"Instance: {instance_name.upper()}")
        print('='*60)
        
        # Load instance - construct file path
        file_path = f"data/{instance_name}.txt"
        depot, customers, capacity, fleet_size = load_solomon_instance(file_path)
        
        instance = {
            'name': instance_name,
            'depot': depot,
            'customers': customers,
            'vehicle_capacity': capacity,
        }
        
        bks_vehicles, bks_cost = BEST_KNOWN_SOLUTIONS[instance_name]
        baseline = BASELINE_RESULTS[instance_name]
        
        # Run multi-start
        start_time = time.time()
        best_solution, run_stats = multi_start_solve(instance, n_starts=5)
        elapsed = time.time() - start_time
        
        # Calculate metrics
        vehicles = len(best_solution.routes)
        cost = best_solution.total_base_cost
        gap_pct = calculate_gap(vehicles, cost, bks_vehicles, bks_cost)
        
        # Compare with baseline
        baseline_gap = baseline['gap_pct']
        gap_change = gap_pct - baseline_gap
        
        print(f"\nResults:")
        print(f"  Vehicles: {vehicles} (BKS: {bks_vehicles}, Baseline: {baseline['vehicles']})")
        print(f"  Cost: {cost:.2f} (BKS: {bks_cost:.2f}, Baseline: {baseline['cost']:.2f})")
        print(f"  Gap: {gap_pct:.2f}% (Baseline: {baseline_gap:.2f}%)")
        print(f"  Change: {gap_change:+.2f}% {'✅ IMPROVED' if gap_change < -0.01 else '⚠️ WORSE' if gap_change > 0.01 else '✓ MAINTAINED'}")
        print(f"  Time: {elapsed:.1f}s")
        
        results.append({
            'instance': instance_name,
            'series': instance_name[0].upper() + instance_name[1],
            'vehicles': vehicles,
            'cost': cost,
            'bks_vehicles': bks_vehicles,
            'bks_cost': bks_cost,
            'gap_pct': gap_pct,
            'baseline_gap': baseline_gap,
            'gap_change': gap_change,
            'improved': gap_change < -0.01,
            'time_sec': elapsed,
        })
    
    # Summary analysis
    print("\n" + "=" * 80)
    print("SUMMARY ANALYSIS")
    print("=" * 80)
    
    df = pd.DataFrame(results)
    
    # Group by series
    for series in ['C1', 'C2', 'R1', 'R2', 'RC1', 'RC2']:
        series_data = df[df['series'] == series]
        if not series_data.empty:
            avg_gap = series_data['gap_pct'].mean()
            avg_baseline = series_data['baseline_gap'].mean()
            avg_change = series_data['gap_change'].mean()
            
            status = "✅ IMPROVED" if avg_change < -0.01 else "⚠️ WORSE" if avg_change > 0.01 else "✓ MAINTAINED"
            print(f"\n{series}:")
            print(f"  Current Gap: {avg_gap:.2f}%")
            print(f"  Baseline Gap: {avg_baseline:.2f}%")
            print(f"  Change: {avg_change:+.2f}% {status}")
    
    # Overall metrics
    improved_count = df['improved'].sum()
    worse_count = (df['gap_change'] > 0.01).sum()
    maintained_count = len(df) - improved_count - worse_count
    
    print(f"\n{'='*60}")
    print(f"Overall: {improved_count}/6 improved, {maintained_count}/6 maintained, {worse_count}/6 worse")
    
    # Decision
    c1_improved = df[df['series'] == 'C1']['improved'].any()
    others_ok = (df[df['series'] != 'C1']['gap_change'] <= 0.5).all()  # Allow 0.5% regression
    
    print(f"\n{'='*60}")
    print("DECISION:")
    if c1_improved and others_ok:
        print("✅ PROCEED TO FULL BENCHMARK")
        print("   - C1 shows improvement")
        print("   - Other series maintained/improved")
    elif c1_improved and not others_ok:
        print("⚠️ ADJUST PARAMETERS BEFORE FULL RUN")
        print("   - C1 improved but other series degraded > 0.5%")
        print("   - Consider reducing penalties or slack thresholds")
    else:
        print("❌ DO NOT PROCEED")
        print("   - C1 did not improve")
        print("   - Review time slack implementation")
    print('='*60)
    
    # Save results
    df.to_csv('results/test_time_slack_operators.csv', index=False)
    print(f"\nResults saved to: results/test_time_slack_operators.csv")


if __name__ == '__main__':
    run_test()
