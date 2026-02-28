"""
Test Script for Multi-Start Strategy
======================================
Demonstrates the multi-start enhancement with comparative analysis.

Run this to see multi-start in action and compare with single-run baseline.
"""

import time
import sys
from pathlib import Path

from core.solomon_loader import load_solomon_instance, load_solomon_subset
from algorithms.hybrid_solver import solve_vrptw_with_stats
from algorithms.multi_start import multi_start_solve, adaptive_multi_start


def test_single_vs_multi(instance_file: str, max_customers: int = None, n_starts: int = 5):
    """
    Compare single run vs multi-start on the same instance.
    
    Args:
        instance_file: Path to Solomon instance
        max_customers: Limit to N customers (None = all)
        n_starts: Number of multi-start runs
    """
    print(f"\n{'='*70}")
    print(f"MULTI-START TEST: Single Run vs {n_starts} Runs")
    print(f"{'='*70}")
    print(f"Instance: {instance_file}")
    print(f"{'='*70}\n")
    
    # Load instance
    print("Loading instance...")
    if max_customers:
        depot, customers, capacity, fleet_size = load_solomon_subset(instance_file, max_customers)
    else:
        depot, customers, capacity, fleet_size = load_solomon_instance(instance_file)
    
    print(f"Customers: {len(customers)}")
    print(f"Vehicle capacity: {capacity}\n")
    
    instance_dict = {
        'depot': depot,
        'customers': customers,
        'vehicle_capacity': capacity,
        'file': instance_file
    }
    
    # Test 1: Single run (baseline)
    print(f"\n{'─'*70}")
    print("TEST 1: Single Run (Baseline)")
    print(f"{'─'*70}")
    
    start_time = time.time()
    solution_single, stats_single = solve_vrptw_with_stats(instance=instance_dict)
    time_single = time.time() - start_time
    
    cost_single = solution_single.total_base_cost
    vehicles_single = len(solution_single.routes)
    
    print(f"\nSingle Run Result:")
    print(f"  Cost:     {cost_single:.2f}")
    print(f"  Vehicles: {vehicles_single}")
    print(f"  Time:     {time_single:.2f}s")
    
    # Test 2: Multi-start
    print(f"\n{'─'*70}")
    print(f"TEST 2: Multi-Start ({n_starts} runs)")
    print(f"{'─'*70}")
    
    solution_multi, stats_multi = multi_start_solve(
        instance=instance_dict,
        n_starts=n_starts,
        verbose=True
    )
    
    cost_multi = stats_multi['best_cost']
    vehicles_multi = stats_multi['best_vehicles']
    time_multi = stats_multi['total_time']
    
    # Comparison
    print(f"\n{'='*70}")
    print("COMPARISON SUMMARY")
    print(f"{'='*70}")
    
    cost_improvement = ((cost_single - cost_multi) / cost_single) * 100
    vehicle_improvement = vehicles_single - vehicles_multi
    time_ratio = time_multi / time_single
    
    print(f"\n{'Metric':<20} {'Single':>15} {'Multi-Start':>15} {'Improvement':>15}")
    print(f"{'-'*70}")
    print(f"{'Cost':<20} {cost_single:>15.2f} {cost_multi:>15.2f} {cost_improvement:>14.2f}%")
    print(f"{'Vehicles':<20} {vehicles_single:>15} {vehicles_multi:>15} {vehicle_improvement:>15}")
    print(f"{'Time':<20} {time_single:>15.2f}s {time_multi:>15.2f}s {time_ratio:>14.2f}x")
    
    print(f"\nMulti-Start Statistics:")
    print(f"  Runs completed:    {stats_multi['runs_completed']}/{n_starts}")
    print(f"  Best found in run: {stats_multi['costs_history'].index(cost_multi) + 1}")
    print(f"  Average cost:      {stats_multi['avg_cost']:.2f}")
    print(f"  Cost std dev:      {stats_multi['cost_std']:.2f}")
    print(f"  Time per run:      {stats_multi['avg_time_per_run']:.2f}s")
    
    # Verdict
    print(f"\n{'='*70}")
    if cost_improvement > 0:
        print(f"✓ Multi-start IMPROVED solution by {cost_improvement:.2f}%")
        print(f"  (Worth {time_ratio:.1f}x runtime for {cost_improvement:.2f}% better cost)")
    elif cost_improvement == 0:
        print(f"○ Multi-start found SAME solution (robust algorithm)")
    else:
        print(f"✗ Multi-start did not improve (rare case)")
    
    print(f"{'='*70}\n")
    
    return {
        'single': {'cost': cost_single, 'vehicles': vehicles_single, 'time': time_single},
        'multi': {'cost': cost_multi, 'vehicles': vehicles_multi, 'time': time_multi},
        'improvement_pct': cost_improvement
    }


def test_adaptive_strategy(instance_file: str):
    """Test adaptive multi-start (automatically chooses N based on problem size)"""
    print(f"\n{'='*70}")
    print("TEST: Adaptive Multi-Start Strategy")
    print(f"{'='*70}")
    
    depot, customers, capacity, fleet_size = load_solomon_instance(instance_file)
    
    instance_dict = {
        'depot': depot,
        'customers': customers,
        'vehicle_capacity': capacity,
        'file': instance_file
    }
    
    solution, stats = adaptive_multi_start(
        instance=instance_dict,
        max_n_starts=5,
        verbose=True
    )
    
    print(f"\nAdaptive strategy used {stats['n_starts']} runs for {len(customers)} customers")
    print(f"Best cost: {stats['best_cost']:.2f}")
    print(f"Improvement: {stats['improvement_pct']:.2f}%")


def main():
    """Run tests"""
    if len(sys.argv) < 2:
        print("Usage: python test_multi_start.py <instance_file> [max_customers] [n_starts]")
        print("\nExamples:")
        print("  python test_multi_start.py data/c101.txt 25 3")
        print("  python test_multi_start.py data/r101.txt 50 5")
        print("  python test_multi_start.py data/rc201.txt")
        sys.exit(1)
    
    instance_file = sys.argv[1]
    max_customers = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else None
    n_starts = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 3
    
    if not Path(instance_file).exists():
        print(f"Error: Instance file not found: {instance_file}")
        sys.exit(1)
    
    # Run comparison test
    results = test_single_vs_multi(instance_file, max_customers, n_starts)
    
    # Quick recommendation
    print("\nRECOMMENDATION:")
    if results['improvement_pct'] > 2.0:
        print(f"  Multi-start is HIGHLY RECOMMENDED for this instance")
        print(f"  ({results['improvement_pct']:.2f}% improvement justifies {results['multi']['time']/results['single']['time']:.1f}x runtime)")
    elif results['improvement_pct'] > 0.5:
        print(f"  Multi-start provides modest improvement ({results['improvement_pct']:.2f}%)")
        print(f"  Use when solution quality is critical")
    else:
        print(f"  Single run sufficient for this instance (algorithm already very stable)")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
