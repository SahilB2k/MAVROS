"""
Quick Test Script for Benchmark System
=======================================
Tests the benchmark system on a few instances before running full 56.
"""

import sys
from pathlib import Path

# Test 1: Check if all required files exist
print("="*70)
print("BENCHMARK SYSTEM TEST")
print("="*70)
print("\nTest 1: Checking required files...")

required_files = [
    'benchmark_multi_start.py',
    'analyze_results.py',
    'algorithms/multi_start.py',
    'core/solomon_loader.py',
]

all_exist = True
for file in required_files:
    exists = Path(file).exists()
    status = "✓" if exists else "✗"
    print(f"  {status} {file}")
    if not exists:
        all_exist = False

if not all_exist:
    print("\n✗ Some required files are missing!")
    sys.exit(1)

print("\n✓ All required files found!")

# Test 2: Check data directory
print("\nTest 2: Checking data directory...")

data_dir = Path("data")
if not data_dir.exists():
    print("✗ data/ directory not found!")
    sys.exit(1)

instance_files = list(data_dir.glob("*.txt"))
print(f"  Found {len(instance_files)} instance files")

# Count by type
c_files = len(list(data_dir.glob("c*.txt")))
r_files = len(list(data_dir.glob("r*.txt")))
rc_files = len(list(data_dir.glob("rc*.txt")))

print(f"  C-type: {c_files}, R-type: {r_files}, RC-type: {rc_files}")

if len(instance_files) == 0:
    print("✗ No instance files found in data/")
    sys.exit(1)

print("✓ Instance files ready!")

# Test 3: Import check
print("\nTest 3: Checking module imports...")

try:
    from core.solomon_loader import load_solomon_instance
    print("  ✓ solomon_loader")
except ImportError as e:
    print(f"  ✗ solomon_loader: {e}")
    sys.exit(1)

try:
    from algorithms.multi_start import multi_start_solve
    print("  ✓ multi_start")
except ImportError as e:
    print(f"  ✗ multi_start: {e}")
    sys.exit(1)

try:
    from algorithms.hybrid_solver import solve_vrptw_with_stats
    print("  ✓ hybrid_solver")
except ImportError as e:
    print(f"  ✗ hybrid_solver: {e}")
    sys.exit(1)

print("✓ All modules imported successfully!")

# Test 4: Quick run test
print("\nTest 4: Running quick test (C101 with 2 multi-start runs)...")

try:
    # Load a small instance
    depot, customers, capacity, fleet_size = load_solomon_instance("data/c101.txt")
    
    # Use subset for quick test
    instance_dict = {
        'depot': depot,
        'customers': customers[:25],
        'vehicle_capacity': capacity,
        'file': 'data/c101.txt'
    }
    
    print(f"  Testing with {len(instance_dict['customers'])} customers...")
    
    # Run multi-start
    solution, stats = multi_start_solve(
        instance=instance_dict,
        n_starts=2,
        verbose=False
    )
    
    print(f"  ✓ Solution: {stats['best_vehicles']} vehicles, cost={stats['best_cost']:.2f}")
    print(f"  ✓ Time: {stats['total_time']:.2f}s")
    
except Exception as e:
    print(f"  ✗ Test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("✓ Quick run test passed!")

# All tests passed
print("\n" + "="*70)
print("✓ ALL TESTS PASSED!")
print("="*70)
print("\nBenchmark system is ready. You can now run:")
print("  python benchmark_multi_start.py --instances C1 --n-starts 3")
print("  python benchmark_multi_start.py --instances all --n-starts 5")
print("="*70)
