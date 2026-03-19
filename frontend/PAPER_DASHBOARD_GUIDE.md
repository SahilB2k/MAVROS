# MAVROS Paper Dashboard - Screenshot Guide

## Quick Start

### 1. Install Dependencies

```powershell
cd c:\projects\MAVROS\frontend
npm install
```

This will install the new `recharts` library needed for the Paper Dashboard.

### 2. Start Development Server

```powershell
npm run dev
```

The frontend will start at `http://localhost:5173`

### 3. Access Paper Dashboard

1. Open browser to `http://localhost:5173`
2. Click the **"Paper View"** button in the navigation bar
3. You'll see the professional publication-ready dashboard

### 4. Take Screenshots

The Paper Dashboard shows two sample instances:
- **R101** - Random distribution with tight time windows
- **C201** - Clustered distribution (BKS-matching result)

#### Recommended Screenshots for Paper:

**Screenshot 1: Full Dashboard (R101)**
- Shows: Metrics, convergence chart, phase timing, routes
- Resolution: 1920×1080 or 1600×900
- Use browser zoom: 100%
- Include: Full page from header to route cards

**Screenshot 2: Full Dashboard (C201)**  
- Shows optimal solution (0.00% gap)
- Demonstrates BKS-matching capability
- Same resolution as above

#### Screenshot Tips:

1. **Remove browser UI before screenshot:**
   - Press `F11` for fullscreen mode
   - Or crop browser bars in image editor

2. **High-quality capture:**
   - Windows: `Win + Shift + S` → Select area
   - Or use Snipping Tool for PNG format
   - Save as PNG (not JPG) for paper quality

3. **If text is too small:**
   - Use browser zoom: `Ctrl + Plus` to zoom in
   - 110% or 125% works well for presentations
   - Remember to zoom back to 100% for final screenshot

4. **Image processing for paper:**
   - Crop to dashboard area (remove header if needed)
   - Ensure resolution: minimum 1200px wide for publication
   - Save as high-quality PNG (300 DPI for print)

## Adding to LaTeX Paper

Once you have screenshots saved (e.g., `dashboard_r101.png`, `dashboard_c201.png`):

### Option 1: Add to Results Section

```latex
\subsection{System Implementation and Deployment Interface}

MAVROS includes a web-based dashboard for operational deployment, 
providing real-time route visualization and performance monitoring.
Figure~\ref{fig:ui_dashboard} demonstrates the system interface 
showing route assignments, convergence behavior, and fleet utilization 
metrics for instance R101.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/dashboard_r101.png}
\caption{MAVROS deployment dashboard showing route visualization, 
three-phase convergence behavior, and real-time performance metrics. 
The interface enables operational dispatchers to monitor optimization 
progress and verify time window compliance for dynamic routing scenarios.}
\label{fig:ui_dashboard}
\end{figure}
```

### Option 2: Add to Appendix

```latex
\appendix
\section{System Implementation}

Figure~\ref{fig:ui_optimal} shows the dashboard interface for instance 
C201, demonstrating BKS-matching solution (0.00\% gap) with 3 vehicles 
and full capacity utilization.

\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{figures/dashboard_c201.png}
\caption{Dashboard showing optimal solution on C201 instance...}
\label{fig:ui_optimal}
\end{figure}
```

## Customizing the Dashboard

If you want to add more instances or real data:

### Connect to Backend API

Edit `src/components/PaperDashboard.jsx`:

```javascript
// Replace sampleResults with API call
useEffect(() => {
  fetch(`http://localhost:5000/api/results/${selectedInstance}`)
    .then(res => res.json())
    .then(data => setResults(data));
}, [selectedInstance]);
```

### Add More Instances

Edit the `<select>` dropdown in `PaperDashboard.jsx`:

```javascript
<select value={selectedInstance} onChange={(e) => setSelectedInstance(e.target.value)}>
  <option value="R101">R101 - Random Tight Windows</option>
  <option value="C201">C201 - Clustered Loose Windows</option>
  <option value="C102">C102 - Clustered Tight Windows</option>
  <option value="RC201">RC201 - Mixed Distribution</option>
</select>
```

## What's Included in Paper Dashboard

### Metrics Section (Top)
- ✅ Optimality Gap (color-coded: green for optimal, blue for near-optimal)
- ✅ Total Cost vs BKS
- ✅ Runtime (formatted as MM:SS)
- ✅ Fleet Size with BKS comparison

### Convergence Chart
- ✅ Line chart showing cost improvement over iterations
- ✅ Visual indication of three phases (construction → consolidation → refinement)
- ✅ Time window statistics (tight/medium/loose)

### Phase Runtime Distribution
- ✅ Horizontal bar chart showing time spent in each phase
- ✅ Percentage breakdown

### Route Cards
- ✅ Individual route details with customer sequences
- ✅ Distance and capacity utilization
- ✅ Visual utilization bar (gradient-filled)
- ✅ Color-coded by route

## Troubleshooting

### Port already in use
```powershell
# Kill process on port 5173
netstat -ano | findstr :5173
taskkill /PID <PID_NUMBER> /F
```

### Charts not displaying
```powershell
# Reinstall dependencies
rm -r node_modules
npm install
```

### Module not found: recharts
```powershell
npm install recharts
```

## Final Checklist

Before taking final screenshots:

- [ ] Frontend running without errors
- [ ] Paper Dashboard loads correctly
- [ ] Both instances (R101, C201) display properly
- [ ] Charts render correctly (no loading errors)
- [ ] Text is readable at target screenshot size
- [ ] Browser UI hidden (F11 fullscreen)
- [ ] Screenshots saved as PNG in high resolution
- [ ] Images placed in `paper_exports/figures/` directory

## Notes for Paper Submission

**Publication Quality:**
- Resolution: ≥300 DPI for print journals
- Format: PNG (lossless) or high-quality PDF
- Size: Full-width figures (1-column or 2-column spanning)

**Caption Guidelines:**
- Explain what the dashboard shows
- Mention the instance being visualized
- Highlight key features (convergence, routes, metrics)
- Keep caption concise (2-3 sentences max)

**Where to Include:**
- **Option A:** End of Section 5 (Results) - "System Implementation" subsection
- **Option B:** Appendix - "Deployment Interface"
- **Option C:** Supplementary Materials (online-only)

For patent applications (India Section 3(k)): UI screenshots strengthen "technical apparatus" claim!
