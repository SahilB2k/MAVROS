#!/usr/bin/env python3
"""
Continue benchmark from where it stopped, appending to existing CSV.
"""
import sys
import os
import csv
import time
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.solomon_loader import load_solomon_instance
from algorithms.multi_start import multi_start_solve

# Best known solutions
BEST_KNOWN_SOLUTIONS = {
    'c101': (10, 828.94), 'c102': (10, 828.94), 'c103': (10, 828.06),
    'c104': (10, 824.78), 'c105': (10, 828.94), 'c106': (10, 828.94),
    'c107': (10, 828.94), 'c108': (10, 828.94), 'c109': (10, 828.94),
    'c201': (3, 591.56), 'c202': (3, 591.56), 'c203': (3, 591.17),
    'c204': (3, 590.60), 'c205': (3, 588.88), 'c206': (3, 588.49),
    'c207': (3, 588.29), 'c208': (3, 588.32),
    'r101': (19, 1650.80), 'r102': (17, 1486.12), 'r103': (13, 1292.68),
    'r104': (9, 1007.31), 'r105': (14, 1377.11), 'r106': (12, 1252.03),
    'r107': (10, 1104.66), 'r108': (9, 960.88), 'r109': (11, 1194.73),
    'r110': (10, 1118.84), 'r111': (10, 1096.72), 'r112': (9, 982.14),
    'r201': (4, 1252.37), 'r202': (3, 1191.70), 'r203': (3, 939.50),
    'r204': (2, 825.52), 'r205': (3, 994.42), 'r206': (3, 906.14),
    'r207': (2, 890.61), 'r208': (2, 726.82), 'r209': (3, 909.16),
    'r210': (3, 939.37), 'r211': (2, 885.71),
    'rc101': (14, 1696.95), 'rc102': (12, 1554.75), 'rc103': (11, 1261.67),
    'rc104': (10, 1135.48), 'rc105': (13, 1629.44), 'rc106': (11, 1424.73),
    'rc107': (11, 1230.48), 'rc108': (10, 1139.82),
    'rc201': (4, 1406.94), 'rc202': (3, 1365.65), 'rc203': (3, 1049.62),
    'rc204': (3, 798.46), 'rc205': (4, 1297.65), 'rc206': (3, 1146.32),
    'rc207': (3, 1061.14), 'rc208': (3, 828.14)
}

def get_completed_instances(csv_file):
    """Read CSV and return set of completed instances."""
    completed = set()
    if os.path.exists(csv_file):
        with open(csv_file, 'r') as f:
            next(f)  # Skip header
            for line in f:
                if line.strip():
                    instance = line.strip().split(',')[0]
                    completed.add(instance)
    return completed

def run_instance(instance_name, n_starts=5):
    """Run multi-start on a single instance."""
    print(f"\nRunning {instance_name.upper()} with {n_starts} starts...")
    
    # Load instance
    data_file = Path('data') / f'{instance_name}.txt'
    depot, customers, capacity, fleet_size = load_solomon_instance(str(data_file))
    
    # Create instance dict
    instance_dict = {
        'depot': depot,
        'customers': customers,
        'vehicle_capacity': capacity,
        'file': str(data_file)
    }
    
    # Run multi-start
    solution, stats = multi_start_solve(
        instance=instance_dict,
        n_starts=n_starts,
        verbose=False
    )
    
    # Get best known solution
    bks_vehicles, bks_distance = BEST_KNOWN_SOLUTIONS.get(instance_name, (None, None))
    
    # Extract results from stats
    cost = stats['best_cost']
    vehicles = stats['best_vehicles']
    total_time = stats['total_time']
    improvement = stats['improvement_pct']
    converged = stats['converged_early']
    avg_cost = stats['avg_cost']
    cost_std = stats['cost_std']
    
    # Calculate gap
    gap = ((cost - bks_distance) / bks_distance * 100) if bks_distance else None
    vehicle_gap = (vehicles - bks_vehicles) if bks_vehicles else None
    
    result = {
        'instance': instance_name,
        'n_customers': len(customers),
        'capacity': capacity,
        'vehicles': vehicles,
        'cost': cost,
        'bks_vehicles': bks_vehicles,
        'bks_cost': bks_distance,
        'gap_pct': gap,
        'vehicle_gap': vehicle_gap,
        'total_time': total_time,
        'n_starts': n_starts,
        'runs_completed': stats['runs_completed'],
        'improvement_pct': improvement,
        'converged': converged,
        'avg_cost': avg_cost,
        'cost_std': cost_std,
        'timestamp': datetime.now().isoformat()
    }
    
    print(f"  ✓ Cost: {cost:.2f} (BKS: {bks_distance}, Gap: {gap:.2f}%)")
    print(f"  ✓ Vehicles: {vehicles} (BKS: {bks_vehicles})")
    print(f"  ✓ Runtime: {total_time:.1f}s")
    
    return result

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Continue benchmark from where it stopped')
    parser.add_argument('--existing-csv', type=str, required=True,
                        help='Path to existing CSV file to append to')
    parser.add_argument('--n-starts', type=int, default=5,
                        help='Number of multi-start runs')
    args = parser.parse_args()
    
    # Get completed instances
    completed = get_completed_instances(args.existing_csv)
    print(f"\n{'='*70}")
    print(f"CONTINUING BENCHMARK")
    print(f"{'='*70}")
    print(f"Found {len(completed)} completed instances: {sorted(completed)}")
    
    # All instances in order
    all_instances = []
    for i in range(101, 110):
        all_instances.append(f'c{i}')
    for i in range(201, 209):
        all_instances.append(f'c{i}')
    for i in range(101, 113):
        all_instances.append(f'r{i}')
    for i in range(201, 212):
        all_instances.append(f'r{i}')
    for i in range(101, 109):
        all_instances.append(f'rc{i}')
    for i in range(201, 209):
        all_instances.append(f'rc{i}')
    
    # Get remaining instances
    remaining = [inst for inst in all_instances if inst not in completed]
    
    print(f"\nRemaining instances: {len(remaining)}")
    print(f"Starting from: {remaining[0].upper() if remaining else 'None'}")
    print(f"Estimated time: {len(remaining) * 3 * args.n_starts / 60:.0f}-{len(remaining) * 5 * args.n_starts / 60:.0f} minutes")
    print(f"{'='*70}\n")
    
    # Run remaining instances and append to CSV
    for i, instance in enumerate(remaining, 1):
        print(f"\n[{i}/{len(remaining)}] Processing {instance.upper()}...")
        try:
            result = run_instance(instance, args.n_starts)
            
            # Append to CSV
            file_exists = Path(args.existing_csv).exists()
            with open(args.existing_csv, 'a', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=result.keys())
                if not file_exists:
                    writer.writeheader()
                writer.writerow(result)
            
            print(f"  ✓ Appended to {args.existing_csv}")
            
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            print(f"  Continuing with next instance...")
    
    print(f"\n{'='*70}")
    print(f"BENCHMARK CONTINUATION COMPLETE")
    print(f"Results in: {args.existing_csv}")
    print(f"{'='*70}\n")

if __name__ == '__main__':
    main()
