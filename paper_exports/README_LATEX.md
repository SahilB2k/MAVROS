# MAVROS Research Paper - LaTeX Files

## 📁 Files Overview

This directory contains publication-ready LaTeX source files for the MAVROS algorithm paper:

### Main Files

1. **`preamble.tex`** - Complete document header with packages and styling
2. **`methodology_section.tex`** - Full methodology section (Section 3)
3. **`diagrams.tex`** - TikZ diagrams (system architecture, flowcharts)

### Additional Files

- `summary_statistics.txt` - Benchmark results summary
- `ALGORITHM_EVALUATION.md` - Comprehensive algorithm assessment
- `IMPROVEMENT_ROADMAP.md` - Future improvement strategies

---

## 🚀 Quick Start

### Option 1: Create Complete Paper

Create a new file `main.tex`:

```latex
\input{preamble.tex}

% Your content starts here

\input{methodology_section.tex}

\input{diagrams.tex}

% Add other sections: Introduction, Literature Review, Results, etc.

\end{document}
```

### Option 2: Insert into Existing Paper

If you already have a paper structure, copy-paste specific sections:

**For Methodology Section:**
```latex
% In your main document, at the methodology section:
\input{methodology_section.tex}
```

**For Diagrams:**
```latex
% Where you want figures to appear:
\input{diagrams.tex}
```

---

## 📦 Required LaTeX Packages

Ensure your LaTeX distribution includes:

### Essential Packages
- `amsmath`, `amssymb`, `amsthm` - Mathematical notation
- `algorithm2e` - Algorithm pseudocode
- `tikz` - Diagrams and flowcharts
- `booktabs` - Professional tables
- `hyperref` - Cross-references and links

### Installation

**TeXLive (Linux/Mac):**
```bash
sudo apt-get install texlive-full
```

**MiKTeX (Windows):**
- Install from: https://miktex.org/
- Packages install automatically on first use

**Overleaf (Online):**
- Upload all `.tex` files directly
- All packages pre-installed

---

## 🔨 Compilation Instructions

### Using Command Line

```bash
# Compile with pdflatex
pdflatex main.tex
pdflatex main.tex  # Run twice for cross-references

# Or with latexmk (recommended)
latexmk -pdf main.tex
```

### Using Overleaf

1. Create new project
2. Upload `preamble.tex`, `methodology_section.tex`, `diagrams.tex`
3. Create `main.tex` with structure shown above
4. Click "Recompile"

### Using TeXstudio/TeXworks

1. Open `main.tex`
2. Click "Build & View" (F5)
3. PDF generates automatically

---

## 📐 Document Structure

The generated paper follows this structure:

```
1. Abstract
2. Introduction
3. Literature Review
4. Methodology ← methodology_section.tex
   3.1 Problem Formulation
   3.2 Algorithm Overview
   3.3 Phase 1: MIH
       - Pseudocode (Algorithm 1)
   3.4 Phase 2: Consolidation
   3.5 Phase 3: MDS
       - TRE (Algorithm 2)
       - LNS (Algorithm 3)
   3.6 Complexity Analysis
   3.7 Implementation Details
   3.8 Parameters
5. Experimental Setup
6. Results and Discussion
7. Conclusion
8. References
```

---

## 🎨 Customization Guide

### Adjust Algorithm Style

In `preamble.tex`, modify algorithm2e settings:

```latex
% Change algorithm caption style
\SetAlCapSty{textbf}
\SetAlCapFnt{\large}

% Change line numbering
\SetNlSty{textbf}{}{}
```

### Modify Diagram Colors

In `diagrams.tex`, change TikZ node styles:

```latex
phase/.style={
    rectangle, 
    draw, 
    fill=blue!20,  % Change color here
    ...
}
```

### Adjust Fonts

In `preamble.tex`:

```latex
% Use different font
\usepackage{times}  % Times New Roman
% or
\usepackage{palatino}  % Palatino
```

---

## 📊 Equations and Formulas Included

The methodology section includes these key equations:

1. **Euclidean Distance** (Eq. 1)
2. **Bi-Objective Function** (Eq. 2)
3. **Time-Aware Savings** (Eq. 7)
4. **Time Penalty Components** (Eq. 8-11)
5. **Regret-Based Insertion** (Eq. 12)
6. **Metropolis Acceptance** (Eq. 13)
7. **Cooling Schedule** (Eq. 14)
8. **Complexity Bounds** (Eq. 15)

All equations are properly numbered and cross-referenced.

---

## 🔢 Algorithms Included

Three complete algorithms with pseudocode:

- **Algorithm 1:** Modified Insertion Heuristic (MIH)
- **Algorithm 2:** Targeted Route Elimination (TRE)
- **Algorithm 3:** Large Neighborhood Search (LNS)

Each includes:
- Input/Output specification
- Line-by-line pseudocode
- Complexity annotations
- Cross-references to equations

---

## 📈 Diagrams Included

### Figure 1: System Architecture
- Three-phase flowchart
- Operator connections
- Complexity annotations
- Legend with Big-O notation

### Figure 2: Savings Calculation Flowchart
- Decision tree for time-aware savings
- Formula integration
- Feasibility checking

Both diagrams use TikZ (vector graphics, publication-quality).

---

## ✅ Quality Checklist

Before submission, verify:

- [ ] All equations compile without errors
- [ ] Cross-references work (run pdflatex twice)
- [ ] Figures appear with correct captions
- [ ] Table formatting is clean
- [ ] Bibliography compiles (if using BibTeX)
- [ ] Page numbers are correct
- [ ] No overfull/underfull hbox warnings

---

## 🐛 Common Issues & Solutions

### Issue: "algorithm2e not found"
**Solution:**
```bash
# Install missing package
tlmgr install algorithm2e
```

### Issue: TikZ diagrams don't render
**Solution:**
```latex
% Add to preamble
\usetikzlibrary{shapes.geometric,arrows.meta}
```

### Issue: Equations exceed margins
**Solution:**
```latex
% Use split environment
\begin{equation}
\begin{split}
  long\_equation\_part\_1 \\
  + long\_equation\_part\_2
\end{split}
\end{equation}
```

### Issue: References show "??"
**Solution:**
Run compilation twice:
```bash
pdflatex main.tex
pdflatex main.tex
```

---

## 📖 Citation Recommendation

If publishing this work, use this BibTeX entry:

```bibtex
@article{yourname2026mavros,
  title={MAVROS: A Multi-Directional Adaptive Vehicle Routing Optimization Solver for VRPTW},
  author={Your Name and Co-Author},
  journal={Journal Name},
  year={2026},
  volume={XX},
  pages={XXX--XXX},
  doi={10.XXXX/XXXXX}
}
```

---

## 🎯 Target Journals/Conferences

This methodology section is formatted for:

### Journals
- **Computers & Operations Research** (Elsevier)
- **European Journal of Operational Research** (Elsevier)
- **Transportation Science** (INFORMS)
- **Journal of Heuristics** (Springer)

### Conferences
- **VeRoLog** (Vehicle Routing and Logistics Optimization)
- **EURO** (European Conference on Operational Research)
- **INFORMS Annual Meeting**

---

## 📝 Additional Sections Needed

To complete the paper, you'll need to write:

1. **Introduction** (~2 pages)
   - Problem importance
   - Challenges in VRPTW
   - Contributions (list 3-4 key contributions)
   - Paper organization

2. **Literature Review** (~3-4 pages)
   - Exact methods (branch-and-cut, column generation)
   - Heuristics (savings, sweep, insertion)
   - Metaheuristics (genetic algorithms, tabu search, ALNS)
   - Recent advances (machine learning, matheuristics)

3. **Experimental Setup** (~2 pages)
   - Solomon benchmark description
   - Hardware specifications
   - Software environment (Python version, libraries)
   - Performance metrics (gap %, vehicles, runtime)
   - Statistical testing (Wilcoxon, t-test)

4. **Results and Discussion** (~4-5 pages)
   - Table of results (56 instances)
   - Comparison with OR-Tools, other solvers
   - Series-wise analysis (C1, C2, R1, R2, RC1, RC2)
   - Trade-off analysis (speed vs quality)
   - Failure case analysis (C1 series discussion)

5. **Conclusion** (~1 page)
   - Summary of contributions
   - Limitations (vehicle count, C1 performance)
   - Future work (adaptive parameters, learning-based enhancements)
   - Practical implications

---

## 📞 Support

For LaTeX compilation issues:
- TeX Stack Exchange: https://tex.stackexchange.com/
- Overleaf Documentation: https://www.overleaf.com/learn

For algorithm questions:
- Review `ALGORITHM_EVALUATION.md`
- Check `IMPROVEMENT_ROADMAP.md`

---

## 📄 License

This LaTeX source code is provided for academic research purposes.
Properly cite any published work that uses this methodology.

---

**Last Updated:** February 28, 2026  
**Algorithm Version:** MAVROS v1.0 (Baseline)  
**Benchmark Results:** 56/56 Solomon instances, 4.53% avg gap
