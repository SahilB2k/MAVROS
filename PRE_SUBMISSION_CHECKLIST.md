# PRE-SUBMISSION CHECKLIST

Use this checklist to track remaining tasks before journal submission.

---

## CRITICAL (Must Complete Before Submission)

### 1. Ablation Study Data Verification
- [ ] **Option A:** Run actual ablation experiments
  - Disable time-aware savings → measure gap on R101, C101, RC101, R201
  - Disable consolidation → measure gap
  - Disable refinement → measure gap
  - Disable multi-start → measure gap
  - Update Table 5 with real numbers
  - Update ablation analysis text (lines 831-862)
  - Remove "projected values" caveat (line 800)
  - **Time Required:** 2-3 days (coding + benchmarking)

- [ ] **Option B:** Keep projections but acknowledge everywhere
  - Add caveat to abstract: "ablation study with projected values"
  - Add caveat to contributions: "ablation analysis (projected)"
  - Add caveat to discussion: "pending experimental verification"
  - Mention in cover letter: "ablation data will be finalized during revision"
  - **Time Required:** 1 hour (text changes)

- [ ] **Option C:** Remove ablation section entirely
  - Delete Section 5.6 (lines 797-862)
  - Remove ablation references from abstract, contributions, conclusion
  - Acknowledge as future work
  - **Risk:** Weakens paper significantly (ablation is valuable validation)
  - **Time Required:** 30 minutes

### 2. Expand References (22 → 40-50)
- [ ] **Add recent VRPTW surveys (2022-2024):**
  - Toth & Vigo recent survey
  - Schneider & Stenger VRPTW review
  - [ ] Add recent Vidal papers (2023-2024)

- [ ] **Add fast heuristic methods:**
  - OR-Tools documentation/papers
  - LKH-3 (Helsgaun 2017)
  - Recent ALNS implementations

- [ ] **Add learning-based routing:**
  - Attention models (Kool et al. 2019-2022)
  - Reinforcement learning for VRP

- [ ] **Add deployment/embedded optimization:**
  - Edge computing for routing
  - Real-time vehicle routing systems
  - Memory-efficient algorithms

- [ ] **Add time window analysis:**
  - Time window feasibility studies
  - Clarke-Wright extensions

- [ ] **Create complete references.bib file**
  - Include DOIs for all papers
  - Use consistent formatting
  - Verify all citations used in text exist in bibliography

**Time Required:** 3-5 hours (search + format + verify)

### 3. LaTeX Compilation Check
- [ ] Upload main_corrected.tex to Overleaf
- [ ] Upload all 10+ PDF figures
- [ ] Upload references.bib
- [ ] Set compiler: pdfLaTeX, TeX Live 2024
- [ ] Fix any compilation errors
- [ ] Verify all figure/table numbers are correct
- [ ] Verify all equations render correctly
- [ ] Check page count (target: 35-45 pages for C&OR/ASC)
- [ ] Generate final PDF

**Time Required:** 1-2 hours

---

## IMPORTANT (Should Complete Before Submission)

### 4. Add Modern Comparator (Recommended: OR-Tools)
- [ ] Install OR-Tools Python library
- [ ] Implement Solomon instance loader for OR-Tools format
- [ ] Run OR-Tools on 56 Solomon instances with 10-minute timeout
- [ ] Collect runtime and gap data
- [ ] Add OR-Tools row to Table 6 (efficiency comparison)
- [ ] Add OR-Tools row to Table 9 (deployment comparison)
- [ ] Update text discussing comparisons
- [ ] Add OR-Tools reference to bibliography

**Time Required:** 1-2 days (coding + benchmarking)  
**Value:** Significantly strengthens paper, addresses reviewer concern

### 5. Write Submission Cover Letter
- [ ] **Opening:** Introduce paper and target journal
- [ ] **Positioning:** Emphasize deployment focus (not benchmarking race)
- [ ] **Key Contributions:**
  - Sensitivity-validated time-aware savings metric
  - Mechanistic analysis of C1 performance limitation
  - Complete ablation study (if verified)
  - Deployment resource profiling
- [ ] **Novelty Statement:** O(n) hard-feasibility architecture achieving 8× speedup
- [ ] **Limitations Acknowledged:** Limited comparators (honesty strengthens)
- [ ] **Suggested Reviewers:** 3-5 names with affiliations and justification
  - Prof. Thibaut Vidal (PUC Rio) - hybrid genetic methods
  - Prof. Stefan Ropke (DTU) - large neighborhood search
  - Prof. David Pisinger (DTU) - general heuristics
  - Prof. Michel Gendreau (Polytechnique Montréal) - VRP methods
  - Prof. Gilbert Laporte (HEC Montréal) - vehicle routing pioneer

**Time Required:** 2-3 hours

### 6. Prepare Supplementary Materials
- [ ] **Source Code Package:**
  - Clean up code (remove debug prints, add comments)
  - Upload to GitHub with Apache 2.0 license
  - Create DOI using Zenodo
  - Include README with installation instructions
  - Include example usage script

- [ ] **Detailed Results CSV:**
  - Instance name, BKS cost, BKS vehicles, MAVROS cost, MAVROS vehicles, gap, runtime
  - 56 rows (one per instance)
  - Include multi-start data (5 runs per instance)

- [ ] **High-Resolution Figures:**
  - Re-generate all 10+ figures at 300 DPI
  - Verify colors are colorblind-friendly
  - Add figure sources (Python scripts used to generate)

**Time Required:** 4-6 hours

---

## NICE TO HAVE (Consider If Time Permits)

### 7. Sensitivity Analysis for Ablation Components
- [ ] Vary time-aware savings λ in ablation experiments
- [ ] Test consolidation with different threshold sequences
- [ ] Test refinement with different iteration limits
- [ ] Show ablation is robust across parameter ranges

**Time Required:** 1-2 days (if running ablation anyway)

### 8. Instance Size Scalability Testing
- [ ] Generate 150-customer and 200-customer instances
- [ ] Run MAVROS on larger instances
- [ ] Report runtime and memory scaling
- [ ] Validate O(n) memory claim empirically
- [ ] OR acknowledge as limitation and future work

**Time Required:** 1-2 days

### 9. Real-World Deployment Case Study
- [ ] Partner with local logistics company
- [ ] Obtain real customer location + demand data
- [ ] Map to real road network using OSRM
- [ ] Run MAVROS on real data
- [ ] Compare with company's current solution
- [ ] Report deployment experience

**Time Required:** 2-4 weeks (partnership + data + analysis)  
**Value:** Transforms paper from "benchmark study" to "deployed system"

### 10. Statistical Effect Size Analysis
- [ ] Compute Cohen's d for C1 vs R1 performance difference
- [ ] Compute confidence intervals for gaps
- [ ] Add statistical power analysis
- [ ] Enhance Wilcoxon test with effect size reporting

**Time Required:** 2-3 hours

---

## SUBMISSION PREPARATION

### 11. Journal Selection Decision
- [ ] **Option A: Applied Soft Computing** (Recommended)
  - Impact Factor: 8.7
  - Acceptance Rate: ~30%
  - Focus: Deployment-oriented systems
  - Timeline: 12-16 months
  - **Best fit for MAVROS positioning**

- [ ] **Option B: Computers & Operations Research**
  - Impact Factor: 4.1
  - Acceptance Rate: ~20%
  - Focus: OR algorithms and applications
  - Timeline: 15-20 months
  - **Requires stronger comparator set**

- [ ] **Option C: Computers & Industrial Engineering**
  - Impact Factor: 7.9
  - Acceptance Rate: ~25%
  - Focus: Industrial engineering applications
  - Timeline: 12-15 months
  - **Good fit for deployment angle**

### 12. Journal-Specific Requirements
- [ ] Read author guidelines for chosen journal
- [ ] Check formatting requirements (spacing, sections, citations)
- [ ] Prepare graphical abstract (Elsevier journals require this)
- [ ] Prepare highlights (3-5 bullet points, 85 characters each)
- [ ] Write author contributions statement
- [ ] Write funding acknowledgments
- [ ] Write conflict of interest statement
- [ ] Write data availability statement
- [ ] Verify all figures meet resolution requirements (usually 300 DPI)

**Time Required:** 2-3 hours

### 13. Final Proofreading
- [ ] Read paper aloud (catches awkward phrasing)
- [ ] Check all equation numbers are referenced
- [ ] Check all figure/table numbers are referenced
- [ ] Check all citations are used and formatted correctly
- [ ] Check all abbreviations are defined at first use
- [ ] Check all symbols are defined in notation table
- [ ] Run spell check (US vs UK English consistency)
- [ ] Check verb tense consistency (past for experiments, present for facts)
- [ ] Verify all numbers match between abstract/intro/conclusion

**Time Required:** 3-4 hours

---

## TIMELINE ESTIMATE

### Fast Track (3-4 Weeks):
- Week 1: References expansion + OR-Tools comparison + LaTeX compilation
- Week 2: Ablation decision (Option B or C) + Cover letter + Supplementary materials
- Week 3: Journal requirements + Final proofreading
- Week 4: Submit to Applied Soft Computing

### Standard Track (6-8 Weeks):
- Weeks 1-2: Run ablation experiments + OR-Tools comparison
- Weeks 3-4: References expansion + LaTeX compilation + Figures
- Weeks 5-6: Cover letter + Supplementary materials + Scalability testing
- Weeks 7-8: Journal requirements + Final proofreading + Submit

### Thorough Track (10-12 Weeks):
- Weeks 1-3: Full ablation study + OR-Tools + LKH-3 comparisons
- Weeks 4-6: References expansion + Instance size scalability + Statistical analysis
- Weeks 7-9: Cover letter + Supplementary materials + High-res figures + Code cleanup
- Weeks 10-12: Journal requirements + Final proofreading + Real-world case study + Submit

---

## SUBMISSION CHECKLIST

### On Submission Day:
- [ ] Final LaTeX compilation produces clean PDF
- [ ] All figures embedded and displaying correctly
- [ ] All references complete with DOIs
- [ ] Cover letter finalized
- [ ] Supplementary materials uploaded
- [ ] Code repository live on GitHub with DOI
- [ ] Author information complete (ORCIDs, affiliations, emails)
- [ ] Suggested reviewers list ready (3-5 with justification)
- [ ] Graphical abstract prepared (Elsevier only)
- [ ] Highlights prepared (3-5 bullets)
- [ ] Submission fee payment method ready (if applicable)

### Post-Submission:
- [ ] Save confirmation email
- [ ] Track manuscript ID
- [ ] Monitor editorial system for status updates
- [ ] Prepare for revisions (expected 3-6 months after submission)

---

## Expected Timeline to Publication

- **Submission:** April 2026
- **First Decision:** July-September 2026 (3-5 months)
- **Major Revisions Deadline:** October 2026 (1 month to revise)
- **Second Decision:** December 2026-January 2027 (2 months)
- **Minor Revisions Deadline:** February 2027 (2 weeks)
- **Final Acceptance:** March 2027
- **Publication Online:** April-May 2027
- **Print Publication:** June-August 2027

**Total Timeline:** 12-18 months from submission to publication

---

## NOTES

- **Priority:** Focus on CRITICAL items first (ablation decision, references, compilation)
- **Realism:** Fast track is achievable if you choose Option B for ablation
- **Quality:** Don't rush—thorough track produces stronger paper
- **Flexibility:** Adjust based on your schedule and resources

---

**Last Updated:** March 13, 2026  
**Status:** Pre-Submission Preparation Phase  
**Target Journal:** Applied Soft Computing (recommended)  
**Target Submission Date:** April-May 2026
