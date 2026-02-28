# Comprehensive Benchmark Guide

## Quick Start

### Step 1: Test on Subset (5-10 minutes)

Run a small test first to ensure everything works:

```bash
# Test on C1 series only (9 instances)
python benchmark_multi_start.py --instances C1 --n-starts 3

# Or test on specific instances
python benchmark_multi_start.py --instances c101 --n-starts 3
```

### Step 2: Run Full Benchmark (2-4 hours)

Once testing confirms everything works:

```bash
# Run all 56 Solomon instances with 5 multi-start runs
python benchmark_multi_start.py --instances all --n-starts 5
```

**Expected Runtime:**
- Small instances (25 customers): 10-20s per instance
- Medium instances (50 customers): 30-60s per instance  
- Large instances (100 customers): 60-180s per instance
- **Total estimated time: 2-4 hours** for all 56 instances × 5 runs

### Step 3: Analyze Results

```bash
# Basic analysis
python analyze_results.py results/benchmark_multistart_*.csv

# Export for paper
python analyze_results.py results/benchmark_multistart_*.csv --export-paper

# Generate detailed table
python analyze_results.py results/benchmark_multistart_*.csv --output-table results/comparison.txt

# Compare with baseline (if you have single-run results)
python analyze_results.py results/benchmark_multistart_*.csv --compare results/baseline.csv
```

---

## Benchmark Options

### Run Specific Instance Series

```bash
# C-type instances (clustered)
python benchmark_multi_start.py --instances C1 --n-starts 5
python benchmark_multi_start.py --instances C2 --n-starts 5

# R-type instances (random)
python benchmark_multi_start.py --instances R1 --n-starts 5
python benchmark_multi_start.py --instances R2 --n-starts 5

# RC-type instances (mixed)
python benchmark_multi_start.py --instances RC1 --n-starts 5
python benchmark_multi_start.py --instances RC2 --n-starts 5
```

### Adjust Multi-Start Runs

```bash
# Quick test (2 runs)
python benchmark_multi_start.py --instances all --n-starts 2

# Standard (3 runs) - good balance
python benchmark_multi_start.py --instances all --n-starts 3

# Publication quality (5 runs) - recommended
python benchmark_multi_start.py --instances all --n-starts 5

# Maximum quality (8 runs)
python benchmark_multi_start.py --instances all --n-starts 8
```

### Quiet Mode (Less Output)

```bash
# Run without detailed progress
python benchmark_multi_start.py --instances all --n-starts 5 --quiet
```

---

## Output Files

The benchmark creates three files in the `results/` directory:

1. **benchmark_multistart_YYYYMMDD_HHMMSS.csv**
   - Complete results for each instance
   - Includes: cost, vehicles, gap, time, convergence, etc.
   - CSV format for easy processing

2. **summary_YYYYMMDD_HHMMSS.txt**
   - Summary statistics
   - Averages, distributions, top results
   - Human-readable format

3. **results_YYYYMMDD_HHMMSS.tex**
   - LaTeX table ready for publication
   - Formatted with booktabs package
   - Copy-paste into paper

---

## Expected Results

Based on validation testing:

### By Instance Type

| Type | Instances | Expected Avg Gap | Expected Best Case |
|------|-----------|------------------|-------------------|
| C1 (Clustered, tight) | 9 | 3-5% | 0-2% |
| C2 (Clustered, wide) | 8 | 2-4% | 0-1% |
| R1 (Random, tight) | 12 | 4-6% | 1-3% |
| R2 (Random, wide) | 11 | 3-5% | 0-2% |
| RC1 (Mixed, tight) | 8 | 4-7% | 2-4% |
| RC2 (Mixed, wide) | 8 | 3-6% | 1-3% |

### Multi-Start Improvements

- **Convergence rate**: 80-100% (early stopping)
- **Average improvement**: 3-7% over single run
- **Best cases**: 10-17% improvement (RC-types)
- **Vehicle reduction**: Possible on R-types

---

## Troubleshooting

### Issue: Out of Memory

**Solution:**
- Run instance series separately (--instances C1, etc.)
- Reduce --n-starts to 3
- Close other applications

### Issue: Taking Too Long

**Solution:**
- Start with --n-starts 3 instead of 5
- Early stopping will trigger on easy instances
- Run overnight if needed

### Issue: Missing Instance Files

**Solution:**
- Ensure all 56 Solomon instances are in `data/` folder
- Files named: c101.txt, r102.txt, rc201.txt, etc.
- Download from: [Solomon Benchmark Website](http://web.cba.neu.edu/~msolomon/problems.htm)

### Issue: Results Look Wrong

**Solution:**
- Check if best known solutions are up-to-date
- Some BKS values in literature vary slightly
- Focus on relative performance across series

---

## Best Known Solutions Source

The BKS (Best Known Solutions) values are from:

1. **Solomon's Original Paper (1987)**
   - Published solutions for benchmark instances
   - Widely cited baseline

2. **SINTEF Website**
   - https://www.sintef.no/projectweb/top/vrptw/
   - Maintained list of best results

3. **Recent Research Literature**
   - State-of-art metaheuristics
   - Updated regularly

**Note:** Some instances have multiple "best" values in literature. We use the most conservative (hardest to beat) values.

---

## After Benchmark Completion

### 1. Review Summary Statistics

Check `summary_*.txt` for:
- Average gap from BKS
- Optimal/near-optimal counts
- Multi-start convergence rate
- Difficult instances

### 2. Identify Areas for Improvement

If average gap > 5%:
- Consider implementing adaptive operator selection
- Increase multi-start runs (N=8)
- Analyze difficult instances specifically

If average gap ≤ 3%:
- **Excellent!** Ready for publication
- Focus on writing paper
- Document methodology

### 3. Prepare for Publication

Use the analysis output to create:
- Results tables (LaTeX file provided)
- Comparison with state-of-art
- Statistical significance tests
- Algorithm parameter documentation

---

## Publication Checklist

After benchmark, you should have:

✅ Complete results on 56 Solomon instances  
✅ Comparison with best known solutions  
✅ Average gap < 5% (competitive)  
✅ Multi-start improvement statistics  
✅ Convergence analysis  
✅ Time complexity validation  
✅ LaTeX tables ready  
✅ Summary statistics  

**Next:** Write algorithm description and results section!

---

## Estimated Timeline

```
Day 1 (4 hours):
├─ Hour 1:  Test on C1 series (9 instances × 5 runs)
├─ Hour 2:  Review results, verify correctness
├─ Hour 3:  Start full benchmark (all 56 instances)
└─ Hour 4:  Monitor progress (runs in background)

Day 2 (2 hours):
├─ Hour 1:  Analyze results (gaps, convergence, etc.)
└─ Hour 2:  Generate paper exports and tables

Day 3 (Optional - 3 hours):
└─ Hours 1-3:  Implement enhancements if gaps > 5%
```

---

## Quick Reference Commands

```bash
# Most common usage
python benchmark_multi_start.py --instances all --n-starts 5

# Analyze results
python analyze_results.py results/benchmark_multistart_*.csv --export-paper

# Test subset first
python benchmark_multi_start.py --instances C1 --n-starts 3
```

---

## Support

If you encounter issues:

1. Check error messages in console
2. Review results CSV for error rows
3. Verify instance files are valid
4. Check memory usage with Task Manager
5. Run single instance first: `python main.py data/c101.txt --multi-start 5`

---

*Ready to start comprehensive benchmarking! Good luck!* 🚀
