# MAVROS Algorithm - Detailed Flowchart

```mermaid
flowchart TD
    Start([Input: Depot, Customers, Vehicle Capacity]) --> LoadData
    
    LoadData[Load Instance Data]
    LoadData --> SortCustomers[Sort Customers by Due Date]
    SortCustomers --> InitRoutes[Initialize Empty Routes]
    
    %% Phase 1: Construction
    InitRoutes --> MIH_Start[Phase 1: Parallel MIH Construction]
    MIH_Start --> MIH_Loop{For Each Customer}
    MIH_Loop --> MIH_Calc[Calculate Regret Values]
    MIH_Calc --> MIH_Insert[Insert at Best Position]
    MIH_Insert --> MIH_Check{All Inserted?}
    MIH_Check -->|No| MIH_Loop
    MIH_Check -->|Yes| MIH_Stats[Stats: Initial Routes Created]
    
    %% Phase 2: Consolidation
    MIH_Stats --> Consol_Start[Phase 2: Route Consolidation]
    Consol_Start --> Merge_Loop[Merge Loop: Threshold 0.8 → 0.6 → 0.4]
    Merge_Loop --> Merge_Check[Check Spatial Proximity]
    Merge_Check --> Merge_Capacity{Capacity OK?}
    Merge_Capacity -->|Yes| Merge_Time{Time Windows OK?}
    Merge_Capacity -->|No| Merge_Next
    Merge_Time -->|Yes| Merge_Apply[Apply Merge]
    Merge_Time -->|No| Merge_Next[Try Next Pair]
    Merge_Apply --> Merge_Update[Update Solution]
    Merge_Update --> Merge_Done{More Merges?}
    Merge_Next --> Merge_Done
    Merge_Done -->|Yes| Merge_Loop
    Merge_Done -->|No| MDS_Start
    
    %% Phase 3: MDS - Fleet Reduction
    MDS_Start[Phase 3: Multi-Directional Search]
    MDS_Start --> Fleet_Start[Sub-Phase A: Fleet Reduction]
    Fleet_Start --> Fleet_Iter{Iteration < 80?}
    
    Fleet_Iter -->|Yes| Fleet_Relocate[Inter-Route Relocate]
    Fleet_Relocate --> Fleet_Empty[Route Empty Check]
    Fleet_Empty --> Fleet_Merge[Aggressive Route Merging]
    Fleet_Merge --> Fleet_Select[Smart Route Selection]
    Fleet_Select --> Fleet_Eject[Enhanced Ejection Chain]
    
    Fleet_Eject --> Eject_Target[Select Target Route]
    Eject_Target --> Eject_Depth{Depth < MaxDepth?}
    Eject_Depth -->|Yes| Eject_Try[Try Relocate Customer]
    Eject_Try --> Eject_Success{Success?}
    Eject_Success -->|Yes| Eject_Next[Next Customer]
    Eject_Success -->|No| Eject_Depth
    Eject_Next --> Eject_Complete{All Moved?}
    Eject_Complete -->|Yes| Eject_Kill[Remove Empty Route]
    Eject_Complete -->|No| Eject_Depth
    Eject_Depth -->|No| Fleet_Restore
    Eject_Kill --> Fleet_Restore
    
    Fleet_Restore[Restore Missing Customers]
    Fleet_Restore --> Fleet_Check{Fleet Reduced?}
    Fleet_Check -->|Yes| Fleet_Iter
    Fleet_Check -->|No| Fleet_Done
    Fleet_Iter -->|No| Fleet_Done[Fleet Reduction Complete]
    
    %% Phase 3: MDS - Cost Optimization
    Fleet_Done --> Cost_Start[Sub-Phase B: Cost Optimization]
    Cost_Start --> Cost_Iter{Iteration < MaxIter?}
    
    Cost_Iter -->|Yes| Cost_LNS{Apply LNS?}
    Cost_LNS -->|Yes 40%| LNS_Destroy[Destroy: Remove 20-40% Customers]
    LNS_Destroy --> LNS_Repair[Repair: Regret-Based Insertion]
    LNS_Repair --> Cost_Inter
    Cost_LNS -->|No 60%| Cost_Inter
    
    Cost_Inter[Inter-Route Operators]
    Cost_Inter --> Inter_Choice{Random Selection}
    Inter_Choice -->|50%| Inter_2opt[2-Opt Star]
    Inter_Choice -->|25%| Inter_Relocate[Inter-Route Relocate]
    Inter_Choice -->|25%| Inter_Cross[Cross-Exchange]
    
    Inter_2opt --> Inter_2opt_Eval[Evaluate Route Pairs]
    Inter_2opt_Eval --> Inter_2opt_Best[Best Improvement]
    Inter_2opt_Best --> Cost_Intra
    
    Inter_Relocate --> Inter_Rel_Spatial[Use Spatial Neighbors]
    Inter_Rel_Spatial --> Inter_Rel_Best[Best Delta Cost]
    Inter_Rel_Best --> Cost_Intra
    
    Inter_Cross --> Inter_Cross_Seg[Try Segment Lengths 1-3]
    Inter_Cross_Seg --> Inter_Cross_Best[Best Improvement]
    Inter_Cross_Best --> Cost_Intra
    
    Cost_Intra[Intra-Route Operators]
    Cost_Intra --> Intra_Routes{For Critical Routes}
    Intra_Routes --> Intra_2opt[2-Opt: Limited Lookahead]
    Intra_2opt --> Intra_OrOpt[Or-Opt: Segments 1-4]
    Intra_OrOpt --> Intra_Relocate[Relocate: Best Position]
    Intra_Relocate --> Intra_Done
    
    Intra_Done[Update Solution Cost]
    Intra_Done --> SA_Check{Accept Move?}
    
    SA_Check -->|Better Solution| SA_Accept[Accept & Update Best]
    SA_Check -->|Worse but SA Accepts| SA_Accept_Temp[Accept Temporarily]
    SA_Check -->|Reject| SA_Reject[Revert Solution]
    
    SA_Accept --> SA_Cool
    SA_Accept_Temp --> SA_Cool
    SA_Reject --> SA_Cool
    
    SA_Cool[Cool Temperature]
    SA_Cool --> SA_Reheat{Stuck?}
    SA_Reheat -->|Yes| SA_Heat[Reheat Temperature]
    SA_Reheat -->|No| Cost_Restore
    SA_Heat --> Cost_Restore
    
    Cost_Restore[Restore Missing Customers]
    Cost_Restore --> Cost_Conv{Converged?}
    Cost_Conv -->|No| Cost_Iter
    Cost_Conv -->|Yes| Cost_Done
    Cost_Iter -->|No| Cost_Done[Optimization Complete]
    
    %% Phase 4: Final Polish
    Cost_Done --> Polish_Start[Phase 4: Final Polishing]
    Polish_Start --> Polish_Merge[Final Merge: Threshold 0.3]
    Polish_Merge --> Polish_Done
    
    %% Validation & Output
    Polish_Done --> Validate[Validate Coverage]
    Validate --> Valid_Check{All Customers Served?}
    Valid_Check -->|Yes| Stats
    Valid_Check -->|No| Error[Error: Coverage Failed]
    
    Stats[Calculate Final Statistics]
    Stats --> Output([Output: Routes + Metrics])
    
    %% Styling
    style Start fill:#e1f5ff
    style Output fill:#d4edda
    style Error fill:#f8d7da
    style MIH_Start fill:#fff3cd
    style Consol_Start fill:#fff3cd
    style MDS_Start fill:#fff3cd
    style Fleet_Start fill:#ffeaa7
    style Cost_Start fill:#ffeaa7
    style Polish_Start fill:#fff3cd
    style SA_Accept fill:#d4edda
    style SA_Reject fill:#f8d7da
    style Eject_Kill fill:#d4edda
```

## Detailed Component Breakdown

### Phase 1: Parallel MIH Construction
- **Input Processing**: Load Solomon format data
- **Sorting Strategy**: Earliest due date first (urgency-based)
- **Regret Calculation**: Measures opportunity cost of not inserting
- **Feasibility Checks**: Time windows + capacity constraints

### Phase 2: Route Consolidation
- **Multi-Threshold Merging**: Progressive thresholds (0.8 → 0.6 → 0.4)
- **Spatial Clustering**: Uses centroid distance for route pairing
- **Capacity Validation**: Ensures merged route ≤ vehicle capacity
- **Time Window Validation**: Full schedule recalculation

### Phase 3A: Fleet Reduction (80 iterations)
**Operators Applied:**
1. **Inter-Route Relocate**: Move customers between routes
2. **Route Empty**: Remove routes with 0 customers
3. **Aggressive Merging**: Spatial + utilization-based
4. **Smart Selection**: Prioritize small, underutilized routes
5. **Ejection Chains**: Multi-depth (3-5) customer redistribution

**Ejection Chain Logic:**
- Depth 1: Try direct insertion
- Depth 2: Eject 1 customer to make space
- Depth 3+: Cascade ejections across routes

### Phase 3B: Cost Optimization (35-150 iterations)
**Meta-Heuristic Framework:**
- **Simulated Annealing**:
  - Initial Temp: 60.0
  - Cooling Rate: 0.93
  - Reheating: 40.0 when stuck
  
- **Large Neighborhood Search (40% probability)**:
  - Destroy: Random removal (20-40%)
  - Repair: Regret-based reinsertion

**Inter-Route Operators (Every iteration):**
- **2-Opt\***: Swap route tails (100 attempts)
- **Cross-Exchange**: Swap segments length 1-3 (50 attempts)
- **Inter-Route Relocate**: Spatial neighbor-based

**Intra-Route Operators (Critical routes only):**
- **2-Opt**: Best improvement with 30-move lookahead
- **Or-Opt**: Segment relocation (lengths 1-4)
- **Relocate**: Single customer repositioning

### Phase 4: Final Polishing
- **Ultra-Low Threshold**: 0.3 utilization
- **Last Chance Merging**: Catch any remaining opportunities

### Validation & Output
- **Coverage Check**: Ensures all N customers served
- **Feasibility Verification**: All constraints satisfied
- **Statistics**: Cost, vehicles, improvement %, route details

## Key Performance Features
- **Zero-Copy Operations**: All moves are in-place
- **Delta Cost Evaluation**: O(1) cost updates
- **Spatial Pruning**: K-NN limits search space
- **Adaptive Parameters**: Problem-size dependent tuning
