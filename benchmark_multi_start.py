"""
Comprehensive Benchmark: Multi-Start on 56 Solomon Instances
=============================================================
Runs MAVROS with multi-start strategy on all Solomon VRPTW instances
and compares results with best known solutions.

Usage:
    python benchmark_multi_start.py --instances all --n-starts 5
    python benchmark_multi_start.py --instances C1 --n-starts 3
    python benchmark_multi_start.py --instances custom --files data/c101.txt data/r101.txt
"""

import sys
import time
import json
import csv
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import argparse

from core.solomon_loader import load_solomon_instance
from algorithms.multi_start import multi_start_solve


# Best Known Solutions (BKS) from literature and SINTEF
# Format: {instance: (vehicles, cost)}
BEST_KNOWN_SOLUTIONS = {
    # C1 series (100 customers, tight time windows)
    'c101': (10, 828.94),
    'c102': (10, 828.94),
    'c103': (10, 828.06),
    'c104': (10, 824.78),
    'c105': (10, 828.94),
    'c106': (10, 828.94),
    'c107': (10, 828.94),
    'c108': (10, 828.94),
    'c109': (10, 828.94),
    
    # C2 series (100 customers, wide time windows)
    'c201': (3, 591.56),
    'c202': (3, 591.56),
    'c203': (3, 591.17),
    'c204': (3, 590.60),
    'c205': (3, 588.88),
    'c206': (3, 588.49),
    'c207': (3, 588.29),
    'c208': (3, 588.32),
    
    # R1 series (100 customers, tight time windows)
    'r101': (19, 1650.80),
    'r102': (17, 1486.12),
    'r103': (13, 1292.68),
    'r104': (9, 1007.31),
    'r105': (14, 1377.11),
    'r106': (12, 1252.03),
    'r107': (10, 1104.66),
    'r108': (9, 960.88),
    'r109': (11, 1194.73),
    'r110': (10, 1118.84),
    'r111': (10, 1096.72),
    'r112': (9, 982.14),
    
    # R2 series (100 customers, wide time windows)
    'r201': (4, 1252.37),
    'r202': (3, 1191.70),
    'r203': (3, 939.50),
    'r204': (2, 825.52),
    'r205': (3, 994.42),
    'r206': (3, 906.14),
    'r207': (2, 890.61),
    'r208': (2, 726.82),
    'r209': (3, 909.16),
    'r210': (3, 939.37),
    'r211': (2, 885.71),
    
    # RC1 series (100 customers, tight time windows)
    'rc101': (14, 1696.95),
    'rc102': (12, 1554.75),
    'rc103': (11, 1261.67),
    'rc104': (10, 1135.48),
    'rc105': (13, 1629.44),
    'rc106': (11, 1424.73),
    'rc107': (11, 1230.48),
    'rc108': (10, 1139.82),
    
    # RC2 series (100 customers, wide time windows)
    'rc201': (4, 1406.94),
    'rc202': (3, 1365.65),
    'rc203': (3, 1049.62),
    'rc204': (3, 798.46),
    'rc205': (4, 1297.65),
    'rc206': (3, 1146.32),
    'rc207': (3, 1061.14),
    'rc208': (3, 828.14),
}


class BenchmarkRunner:
    """Manages benchmark execution and result collection"""
    
    def __init__(self, n_starts: int = 5, output_dir: str = "results", verbose: bool = True):
        self.n_starts = n_starts
        self.output_dir = Path(output_dir)
        self.verbose = verbose
        self.results = []
        
        # Create output directory
        self.output_dir.mkdir(exist_ok=True)
        
        # Results file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results_file = self.output_dir / f"benchmark_multistart_{timestamp}.csv"
        self.summary_file = self.output_dir / f"summary_{timestamp}.txt"
        self.latex_file = self.output_dir / f"results_{timestamp}.tex"
    
    def get_instance_files(self, instance_pattern: str) -> List[Path]:
        """Get list of instance files matching pattern"""
        data_dir = Path("data")
        
        if instance_pattern == "all":
            # All 56 Solomon instances
            patterns = ["c1*.txt", "c2*.txt", "r1*.txt", "r2*.txt", "rc1*.txt", "rc2*.txt"]
            files = []
            for pattern in patterns:
                files.extend(sorted(data_dir.glob(pattern)))
            return files
        
        elif instance_pattern.upper() in ["C1", "C2", "R1", "R2", "RC1", "RC2"]:
            # Specific series
            pattern = f"{instance_pattern.lower()}*.txt"
            return sorted(data_dir.glob(pattern))
        
        else:
            # Single instance
            return [data_dir / f"{instance_pattern.lower()}.txt"]
    
    def run_instance(self, instance_file: Path) -> Dict:
        """Run multi-start on a single instance"""
        instance_name = instance_file.stem.lower()
        
        if self.verbose:
            print(f"\n{'='*70}")
            print(f"BENCHMARK: {instance_name.upper()}")
            print(f"{'='*70}")
        
        try:
            # Load instance
            start_time = time.time()
            depot, customers, capacity, fleet_size = load_solomon_instance(str(instance_file))
            load_time = time.time() - start_time
            
            n_customers = len(customers)
            
            if self.verbose:
                print(f"Loaded {n_customers} customers in {load_time:.3f}s")
            
            instance_dict = {
                'depot': depot,
                'customers': customers,
                'vehicle_capacity': capacity,
                'file': str(instance_file)
            }
            
            # Run multi-start
            solution, stats = multi_start_solve(
                instance=instance_dict,
                n_starts=self.n_starts,
                verbose=self.verbose
            )
            
            # Extract results
            cost = stats['best_cost']
            vehicles = stats['best_vehicles']
            total_time = stats['total_time']
            improvement = stats['improvement_pct']
            runs_completed = stats['runs_completed']
            converged = stats['converged_early']
            avg_cost = stats['avg_cost']
            cost_std = stats['cost_std']
            
            # Compare with best known
            bks_vehicles, bks_cost = BEST_KNOWN_SOLUTIONS.get(instance_name, (None, None))
            
            if bks_cost:
                gap_pct = ((cost - bks_cost) / bks_cost) * 100
                vehicle_gap = vehicles - bks_vehicles if bks_vehicles else None
            else:
                gap_pct = None
                vehicle_gap = None
            
            result = {
                'instance': instance_name,
                'n_customers': n_customers,
                'capacity': capacity,
                'vehicles': vehicles,
                'cost': cost,
                'bks_vehicles': bks_vehicles,
                'bks_cost': bks_cost,
                'gap_pct': gap_pct,
                'vehicle_gap': vehicle_gap,
                'total_time': total_time,
                'n_starts': self.n_starts,
                'runs_completed': runs_completed,
                'improvement_pct': improvement,
                'converged': converged,
                'avg_cost': avg_cost,
                'cost_std': cost_std,
                'timestamp': datetime.now().isoformat()
            }
            
            if self.verbose:
                print(f"\n{'─'*70}")
                print(f"Results for {instance_name.upper()}:")
                print(f"  Solution: {vehicles} vehicles, cost={cost:.2f}")
                if bks_cost:
                    print(f"  Best Known: {bks_vehicles} vehicles, cost={bks_cost:.2f}")
                    print(f"  Gap: {gap_pct:.2f}% (vehicles: {vehicle_gap:+d})")
                print(f"  Time: {total_time:.2f}s ({runs_completed} runs)")
                print(f"  Improvement: {improvement:.2f}%")
                print(f"{'─'*70}")
            
            return result
        
        except Exception as e:
            if self.verbose:
                print(f"\nERROR processing {instance_name}: {e}")
            
            return {
                'instance': instance_name,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def run_benchmark(self, instance_pattern: str):
        """Run benchmark on specified instances"""
        instance_files = self.get_instance_files(instance_pattern)
        
        if not instance_files:
            print(f"No instances found matching pattern: {instance_pattern}")
            return
        
        print(f"\n{'='*70}")
        print(f"COMPREHENSIVE BENCHMARK - Multi-Start Strategy")
        print(f"{'='*70}")
        print(f"Instances: {len(instance_files)}")
        print(f"Multi-start runs: {self.n_starts}")
        print(f"Output directory: {self.output_dir}")
        print(f"{'='*70}\n")
        
        total_start = time.time()
        
        # Run each instance
        for i, instance_file in enumerate(instance_files, 1):
            print(f"\n[{i}/{len(instance_files)}] Processing {instance_file.stem.upper()}...")
            
            result = self.run_instance(instance_file)
            self.results.append(result)
            
            # Save intermediate results
            self.save_results()
        
        total_time = time.time() - total_start
        
        # Generate summary
        self.generate_summary(total_time)
        
        print(f"\n{'='*70}")
        print(f"BENCHMARK COMPLETE")
        print(f"{'='*70}")
        print(f"Total time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
        print(f"Results saved to: {self.results_file}")
        print(f"Summary saved to: {self.summary_file}")
        print(f"LaTeX table saved to: {self.latex_file}")
        print(f"{'='*70}\n")
    
    def save_results(self):
        """Save results to CSV"""
        if not self.results:
            return
        
        # Write CSV
        with open(self.results_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.results[0].keys())
            writer.writeheader()
            writer.writerows(self.results)
    
    def generate_summary(self, total_time: float):
        """Generate summary statistics"""
        # Filter successful runs
        successful = [r for r in self.results if 'cost' in r]
        
        if not successful:
            print("No successful runs to summarize")
            return
        
        # Calculate statistics
        n_total = len(self.results)
        n_success = len(successful)
        n_errors = n_total - n_success
        
        # Results with BKS comparison
        with_bks = [r for r in successful if r['gap_pct'] is not None]
        
        if with_bks:
            avg_gap = sum(r['gap_pct'] for r in with_bks) / len(with_bks)
            min_gap = min(r['gap_pct'] for r in with_bks)
            max_gap = max(r['gap_pct'] for r in with_bks)
            
            # Count optimal/near-optimal
            optimal = len([r for r in with_bks if r['gap_pct'] <= 0.01])
            near_optimal = len([r for r in with_bks if 0.01 < r['gap_pct'] <= 1.0])
            good = len([r for r in with_bks if 1.0 < r['gap_pct'] <= 3.0])
            
            # Vehicle comparison
            vehicle_exact = len([r for r in with_bks if r['vehicle_gap'] == 0])
            vehicle_better = len([r for r in with_bks if r['vehicle_gap'] < 0])
            vehicle_worse = len([r for r in with_bks if r['vehicle_gap'] > 0])
        
        # Convergence statistics
        converged_count = len([r for r in successful if r['converged']])
        avg_improvement = sum(r['improvement_pct'] for r in successful) / len(successful)
        
        # Time statistics
        avg_time = sum(r['total_time'] for r in successful) / len(successful)
        total_algorithm_time = sum(r['total_time'] for r in successful)
        
        # Write summary text file
        with open(self.summary_file, 'w') as f:
            f.write("="*70 + "\n")
            f.write("MULTI-START BENCHMARK SUMMARY\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"Execution Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Multi-start runs per instance: {self.n_starts}\n\n")
            
            f.write(f"Instances Processed:\n")
            f.write(f"  Total: {n_total}\n")
            f.write(f"  Successful: {n_success}\n")
            f.write(f"  Errors: {n_errors}\n\n")
            
            if with_bks:
                f.write(f"Gap from Best Known Solutions:\n")
                f.write(f"  Average gap: {avg_gap:.2f}%\n")
                f.write(f"  Min gap: {min_gap:.2f}%\n")
                f.write(f"  Max gap: {max_gap:.2f}%\n\n")
                
                f.write(f"Solution Quality:\n")
                f.write(f"  Optimal (≤0.01%): {optimal} ({optimal/len(with_bks)*100:.1f}%)\n")
                f.write(f"  Near-optimal (≤1%): {near_optimal} ({near_optimal/len(with_bks)*100:.1f}%)\n")
                f.write(f"  Good (≤3%): {good} ({good/len(with_bks)*100:.1f}%)\n\n")
                
                f.write(f"Vehicle Comparison:\n")
                f.write(f"  Exact match: {vehicle_exact} ({vehicle_exact/len(with_bks)*100:.1f}%)\n")
                f.write(f"  Fewer vehicles: {vehicle_better} ({vehicle_better/len(with_bks)*100:.1f}%)\n")
                f.write(f"  More vehicles: {vehicle_worse} ({vehicle_worse/len(with_bks)*100:.1f}%)\n\n")
            
            f.write(f"Multi-Start Statistics:\n")
            f.write(f"  Converged early: {converged_count}/{n_success} ({converged_count/n_success*100:.1f}%)\n")
            f.write(f"  Avg improvement: {avg_improvement:.2f}%\n\n")
            
            f.write(f"Time Statistics:\n")
            f.write(f"  Total wall time: {total_time:.2f}s ({total_time/60:.1f} min)\n")
            f.write(f"  Total algorithm time: {total_algorithm_time:.2f}s ({total_algorithm_time/60:.1f} min)\n")
            f.write(f"  Avg time per instance: {avg_time:.2f}s\n\n")
            
            # Top 10 best gaps
            if with_bks:
                f.write("Top 10 Results (smallest gaps):\n")
                sorted_bks = sorted(with_bks, key=lambda r: r['gap_pct'])[:10]
                for r in sorted_bks:
                    f.write(f"  {r['instance']:8s}: {r['gap_pct']:6.2f}% ({r['vehicles']} vehicles, {r['cost']:.2f})\n")
        
        # Generate LaTeX table
        self.generate_latex_table(with_bks)
        
        # Print summary to console
        if self.verbose:
            print(f"\n{'='*70}")
            print("SUMMARY STATISTICS")
            print(f"{'='*70}")
            if with_bks:
                print(f"Average gap from BKS: {avg_gap:.2f}%")
                print(f"Optimal solutions: {optimal}/{len(with_bks)} ({optimal/len(with_bks)*100:.1f}%)")
                print(f"Near-optimal (≤1%): {near_optimal + optimal}/{len(with_bks)} ({(near_optimal+optimal)/len(with_bks)*100:.1f}%)")
                print(f"Good (≤3%): {good + near_optimal + optimal}/{len(with_bks)} ({(good+near_optimal+optimal)/len(with_bks)*100:.1f}%)")
            print(f"Early convergence: {converged_count}/{n_success} ({converged_count/n_success*100:.1f}%)")
            print(f"Avg multi-start improvement: {avg_improvement:.2f}%")
            print(f"{'='*70}")
    
    def generate_latex_table(self, results_with_bks: List[Dict]):
        """Generate LaTeX table for publication"""
        if not results_with_bks:
            return
        
        with open(self.latex_file, 'w') as f:
            f.write("% LaTeX table for MAVROS Multi-Start Benchmark Results\n")
            f.write("% Compile with: \\usepackage{booktabs}\n\n")
            
            f.write("\\begin{table}[htbp]\n")
            f.write("\\centering\n")
            f.write("\\caption{MAVROS Multi-Start Results on Solomon VRPTW Instances}\n")
            f.write("\\label{tab:mavros_results}\n")
            f.write("\\begin{tabular}{lrrrrrrr}\n")
            f.write("\\toprule\n")
            f.write("Instance & \\multicolumn{2}{c}{Best Known} & \\multicolumn{2}{c}{MAVROS} & Gap & Time & Runs \\\\\n")
            f.write("         & V & Cost & V & Cost & (\\%) & (s) & \\\\\n")
            f.write("\\midrule\n")
            
            # Group by series
            for series in ['c1', 'c2', 'r1', 'r2', 'rc1', 'rc2']:
                series_results = [r for r in results_with_bks if r['instance'].startswith(series)]
                if not series_results:
                    continue
                
                f.write(f"% {series.upper()} series\n")
                for r in sorted(series_results, key=lambda x: x['instance']):
                    f.write(f"{r['instance'].upper():8s} & ")
                    f.write(f"{r['bks_vehicles']:2d} & {r['bks_cost']:7.2f} & ")
                    f.write(f"{r['vehicles']:2d} & {r['cost']:7.2f} & ")
                    f.write(f"{r['gap_pct']:5.2f} & {r['total_time']:5.1f} & ")
                    f.write(f"{r['runs_completed']}/{self.n_starts} \\\\\n")
                
                f.write("\\midrule\n")
            
            f.write("\\bottomrule\n")
            f.write("\\end{tabular}\n")
            f.write("\\end{table}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Comprehensive benchmark of MAVROS with multi-start strategy"
    )
    parser.add_argument(
        '--instances',
        type=str,
        default='all',
        help='Instances to run: "all", "C1", "R2", etc., or specific instance name'
    )
    parser.add_argument(
        '--n-starts',
        type=int,
        default=5,
        help='Number of multi-start runs (default: 5)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='results',
        help='Output directory (default: results)'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress progress output'
    )
    
    args = parser.parse_args()
    
    # Create and run benchmark
    runner = BenchmarkRunner(
        n_starts=args.n_starts,
        output_dir=args.output,
        verbose=not args.quiet
    )
    
    runner.run_benchmark(args.instances)


if __name__ == "__main__":
    main()
