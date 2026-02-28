"""Quick sanity test on C101 to verify baseline behavior restored"""
import time
from algorithms.multi_start import multi_start_solve
from core.solomon_loader import load_solomon_instance

print("Quick C101 test to verify baseline restored...")
depot, customers, capacity, _ = load_solomon_instance("data/c101.txt")
instance = {'name': 'c101', 'depot': depot, 'customers': customers, 'vehicle_capacity': capacity}

start = time.time()
solution, stats = multi_start_solve(instance, n_starts=5)
elapsed = time.time() - start

print(f"\nC101 Result:")
print(f"  Vehicles: {len(solution.routes)} (BKS: 10, Baseline: 10)")
print(f"  Cost: {solution.total_base_cost:.2f} (BKS: 828.94, Baseline: 828.94)")
print(f"  Time: {elapsed:.1f}s")

if len(solution.routes) == 10 and abs(solution.total_base_cost - 828.94) < 1.0:
    print("\n✅ BASELINE BEHAVIOR RESTORED")
else:
    print(f"\n⚠️ Still different from baseline")
