"""
Benchmark Results Analysis Tool
================================
Analyzes benchmark results from benchmark_multi_start.py and generates
comprehensive statistics, comparisons, and visualizations.

Usage:
    python analyze_results.py results/benchmark_multistart_*.csv
    python analyze_results.py results/benchmark_multistart_*.csv --export-latex
    python analyze_results.py results/benchmark_multistart_*.csv --compare previous_results.csv
"""

import sys
import csv
import argparse
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict
import statistics


class ResultsAnalyzer:
    """Analyzes benchmark results and generates reports"""
    
    def __init__(self, results_file: str):
        self.results_file = Path(results_file)
        self.results = []
        self.load_results()
    
    def load_results(self):
        """Load results from CSV file"""
        with open(self.results_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convert numeric fields
                if 'cost' in row and row['cost']:
                    row['cost'] = float(row['cost'])
                    row['vehicles'] = int(row['vehicles'])
                    row['gap_pct'] = float(row['gap_pct']) if row['gap_pct'] else None
                    row['total_time'] = float(row['total_time'])
                    row['improvement_pct'] = float(row['improvement_pct'])
                    row['converged'] = row['converged'] == 'True'
                    self.results.append(row)
        
        print(f"Loaded {len(self.results)} results from {self.results_file}")
    
    def analyze_by_series(self):
        """Analyze results grouped by instance series"""
        print(f"\n{'='*70}")
        print("ANALYSIS BY INSTANCE SERIES")
        print(f"{'='*70}\n")
        
        # Group by series
        series_groups = defaultdict(list)
        for r in self.results:
            if 'cost' not in r:
                continue
            
            instance = r['instance']
            if instance.startswith('c1'):
                series = 'C1'
            elif instance.startswith('c2'):
                series = 'C2'
            elif instance.startswith('r1'):
                series = 'R1'
            elif instance.startswith('r2'):
                series = 'R2'
            elif instance.startswith('rc1'):
                series = 'RC1'
            elif instance.startswith('rc2'):
                series = 'RC2'
            else:
                series = 'Other'
            
            series_groups[series].append(r)
        
        # Analyze each series
        print(f"{'Series':<8} {'Count':<7} {'Avg Gap':<10} {'Min Gap':<10} {'Max Gap':<10} {'Optimal':<8}")
        print(f"{'-'*70}")
        
        for series in ['C1', 'C2', 'R1', 'R2', 'RC1', 'RC2']:
            if series not in series_groups:
                continue
            
            results = series_groups[series]
            gaps = [r['gap_pct'] for r in results if r['gap_pct'] is not None]
            
            if gaps:
                avg_gap = statistics.mean(gaps)
                min_gap = min(gaps)
                max_gap = max(gaps)
                optimal = len([g for g in gaps if g <= 0.01])
                
                print(f"{series:<8} {len(results):<7} {avg_gap:>8.2f}%  {min_gap:>8.2f}%  {max_gap:>8.2f}%  {optimal}/{len(results)}")
        
        print(f"{'-'*70}\n")
        
        return series_groups
    
    def analyze_convergence(self):
        """Analyze convergence behavior"""
        print(f"\n{'='*70}")
        print("CONVERGENCE ANALYSIS")
        print(f"{'='*70}\n")
        
        converged = [r for r in self.results if r.get('converged', False)]
        not_converged = [r for r in self.results if 'converged' in r and not r['converged']]
        
        print(f"Converged instances: {len(converged)}/{len(converged)+len(not_converged)} ({len(converged)/(len(converged)+len(not_converged))*100:.1f}%)")
        
        if converged and not_converged:
            conv_gaps = [r['gap_pct'] for r in converged if r['gap_pct'] is not None]
            no_conv_gaps = [r['gap_pct'] for r in not_converged if r['gap_pct'] is not None]
            
            if conv_gaps and no_conv_gaps:
                print(f"Avg gap (converged): {statistics.mean(conv_gaps):.2f}%")
                print(f"Avg gap (not converged): {statistics.mean(no_conv_gaps):.2f}%")
        
        print()
    
    def analyze_multi_start_benefit(self):
        """Analyze benefit of multi-start strategy"""
        print(f"\n{'='*70}")
        print("MULTI-START BENEFIT ANALYSIS")
        print(f"{'='*70}\n")
        
        improvements = [r['improvement_pct'] for r in self.results if 'improvement_pct' in r]
        
        if improvements:
            avg_improvement = statistics.mean(improvements)
            max_improvement = max(improvements)
            improved_count = len([i for i in improvements if i > 0.01])
            
            print(f"Instances with improvement: {improved_count}/{len(improvements)} ({improved_count/len(improvements)*100:.1f}%)")
            print(f"Average improvement: {avg_improvement:.2f}%")
            print(f"Maximum improvement: {max_improvement:.2f}%")
            
            # Distribution
            small = len([i for i in improvements if 0 < i <= 1])
            medium = len([i for i in improvements if 1 < i <= 5])
            large = len([i for i in improvements if i > 5])
            
            print(f"\nImprovement distribution:")
            print(f"  0-1%: {small} instances")
            print(f"  1-5%: {medium} instances")
            print(f"  >5%: {large} instances")
        
        print()
    
    def identify_difficult_instances(self, threshold: float = 5.0):
        """Identify instances with large gaps from BKS"""
        print(f"\n{'='*70}")
        print(f"DIFFICULT INSTANCES (gap > {threshold}%)")
        print(f"{'='*70}\n")
        
        difficult = [r for r in self.results if r.get('gap_pct', 0) > threshold]
        difficult.sort(key=lambda r: r['gap_pct'], reverse=True)
        
        if difficult:
            print(f"{'Instance':<12} {'Gap':<8} {'Vehicles':<10} {'Cost':<10} {'Improved':<10}")
            print(f"{'-'*70}")
            for r in difficult:
                v_diff = f"{r['vehicles']-int(r['bks_vehicles']):+d}" if r.get('bks_vehicles') else "-"
                print(f"{r['instance']:<12} {r['gap_pct']:>6.2f}%  {v_diff:<8} {r['cost']:>9.2f}  {r['improvement_pct']:>8.2f}%")
        else:
            print("No difficult instances found!")
        
        print()
        return difficult
    
    def identify_best_results(self, n: int = 10):
        """Identify instances with best results"""
        print(f"\n{'='*70}")
        print(f"TOP {n} BEST RESULTS (smallest gaps)")
        print(f"{'='*70}\n")
        
        with_gaps = [r for r in self.results if r.get('gap_pct') is not None]
        best = sorted(with_gaps, key=lambda r: r['gap_pct'])[:n]
        
        print(f"{'Instance':<12} {'Gap':<8} {'Vehicles':<10} {'Cost':<12} {'BKS Cost':<12}")
        print(f"{'-'*70}")
        for r in best:
            v_match = "✓" if r['vehicles'] == int(r['bks_vehicles']) else "✗"
            bks_cost = float(r['bks_cost']) if r.get('bks_cost') else 0
            print(f"{r['instance']:<12} {r['gap_pct']:>6.2f}%  {v_match:<8} {r['cost']:>11.2f}  {bks_cost:>11.2f}")
        
        print()
    
    def generate_comparison_table(self, output_file: str = None):
        """Generate detailed comparison table"""
        if output_file:
            f = open(output_file, 'w', encoding='utf-8')
        else:
            f = sys.stdout
        
        f.write(f"\n{'='*90}\n")
        f.write("DETAILED RESULTS COMPARISON\n")
        f.write(f"{'='*90}\n\n")
        
        f.write(f"{'Instance':<10} {'BKS (V,Cost)':<18} {'MAVROS (V,Cost)':<18} {'Gap':<8} {'Time':<7} {'Runs':<6}\n")
        f.write(f"{'-'*90}\n")
        
        for r in sorted(self.results, key=lambda x: x.get('instance', '')):
            if 'cost' not in r:
                continue
            
            bks_str = f"({int(r['bks_vehicles'])},{float(r['bks_cost']):.2f})" if r.get('bks_vehicles') else "-"
            mavros_str = f"({r['vehicles']},{r['cost']:.2f})"
            gap_str = f"{r['gap_pct']:.2f}%" if r.get('gap_pct') is not None else "-"
            time_str = f"{r['total_time']:.1f}s"
            runs_str = f"{r['runs_completed']}/{r['n_starts']}"
            
            f.write(f"{r['instance']:<10} {bks_str:<18} {mavros_str:<18} {gap_str:<8} {time_str:<7} {runs_str:<6}\n")
        
        f.write(f"{'-'*90}\n")
        
        if output_file:
            f.close()
            print(f"Comparison table saved to: {output_file}")
    
    def export_for_paper(self, output_dir: str = "paper_exports"):
        """Export formatted tables for research paper"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Export summary statistics
        summary_file = output_path / "summary_statistics.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            # Calculate overall statistics
            gaps = [r['gap_pct'] for r in self.results if r.get('gap_pct') is not None]
            
            f.write("MAVROS Multi-Start Benchmark Summary\n")
            f.write("=" * 50 + "\n\n")
            
            if gaps:
                f.write(f"Instances tested: {len(gaps)}\n")
                f.write(f"Average gap: {statistics.mean(gaps):.2f}%\n")
                f.write(f"Median gap: {statistics.median(gaps):.2f}%\n")
                f.write(f"Std deviation: {statistics.stdev(gaps):.2f}%\n")
                f.write(f"Min gap: {min(gaps):.2f}%\n")
                f.write(f"Max gap: {max(gaps):.2f}%\n\n")
                
                # Solution quality breakdown
                optimal = len([g for g in gaps if g <= 0.01])
                near_optimal = len([g for g in gaps if 0.01 < g <= 1.0])
                good = len([g for g in gaps if 1.0 < g <= 3.0])
                acceptable = len([g for g in gaps if 3.0 < g <= 5.0])
                
                f.write(f"Solution quality distribution:\n")
                f.write(f"  Optimal (≤0.01%%): {optimal} ({optimal/len(gaps)*100:.1f}%)\n")
                f.write(f"  Near-optimal (≤1%%): {near_optimal} ({near_optimal/len(gaps)*100:.1f}%)\n")
                f.write(f"  Good (≤3%%): {good} ({good/len(gaps)*100:.1f}%)\n")
                f.write(f"  Acceptable (≤5%%): {acceptable} ({acceptable/len(gaps)*100:.1f}%)\n")
        
        print(f"Paper exports saved to: {output_path}")
        print(f"  - {summary_file}")
    
    def compare_with_baseline(self, baseline_file: str):
        """Compare results with a baseline run"""
        print(f"\n{'='*70}")
        print(f"COMPARISON WITH BASELINE: {baseline_file}")
        print(f"{'='*70}\n")
        
        # Load baseline
        baseline_results = {}
        with open(baseline_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if 'cost' in row and row['cost']:
                    baseline_results[row['instance']] = {
                        'cost': float(row['cost']),
                        'vehicles': int(row['vehicles']),
                        'time': float(row['total_time'])
                    }
        
        # Compare
        improvements = []
        for r in self.results:
            if 'cost' not in r:
                continue
            
            instance = r['instance']
            if instance in baseline_results:
                baseline = baseline_results[instance]
                cost_diff = baseline['cost'] - r['cost']
                cost_improvement = (cost_diff / baseline['cost']) * 100
                
                improvements.append({
                    'instance': instance,
                    'baseline_cost': baseline['cost'],
                    'current_cost': r['cost'],
                    'improvement': cost_improvement,
                    'baseline_vehicles': baseline['vehicles'],
                    'current_vehicles': r['vehicles'],
                })
        
        if improvements:
            avg_improvement = statistics.mean([i['improvement'] for i in improvements])
            improved_count = len([i for i in improvements if i['improvement'] > 0])
            
            print(f"Instances compared: {len(improvements)}")
            print(f"Improved: {improved_count}/{len(improvements)} ({improved_count/len(improvements)*100:.1f}%)")
            print(f"Average improvement: {avg_improvement:.2f}%")
            
            # Show top improvements
            top = sorted(improvements, key=lambda i: i['improvement'], reverse=True)[:5]
            print(f"\nTop 5 improvements:")
            for i in top:
                print(f"  {i['instance']}: {i['improvement']:.2f}% ({i['baseline_cost']:.2f} → {i['current_cost']:.2f})")
        
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Analyze MAVROS benchmark results"
    )
    parser.add_argument(
        'results_file',
        type=str,
        help='Path to benchmark results CSV file'
    )
    parser.add_argument(
        '--compare',
        type=str,
        help='Compare with baseline results file'
    )
    parser.add_argument(
        '--export-paper',
        action='store_true',
        help='Export formatted tables for research paper'
    )
    parser.add_argument(
        '--output-table',
        type=str,
        help='Save comparison table to file'
    )
    parser.add_argument(
        '--difficult-threshold',
        type=float,
        default=5.0,
        help='Threshold for identifying difficult instances (default: 5.0%%)'
    )
    
    args = parser.parse_args()
    
    if not Path(args.results_file).exists():
        print(f"Error: Results file not found: {args.results_file}")
        sys.exit(1)
    
    # Create analyzer
    analyzer = ResultsAnalyzer(args.results_file)
    
    # Run analyses
    analyzer.analyze_by_series()
    analyzer.analyze_convergence()
    analyzer.analyze_multi_start_benefit()
    analyzer.identify_difficult_instances(args.difficult_threshold)
    analyzer.identify_best_results(10)
    
    if args.output_table:
        analyzer.generate_comparison_table(args.output_table)
    
    if args.export_paper:
        analyzer.export_for_paper()
    
    if args.compare:
        analyzer.compare_with_baseline(args.compare)


if __name__ == "__main__":
    main()
