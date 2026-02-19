# MAVROS Algorithm - Overview Flowchart

```mermaid
flowchart TD
    Start([Input: Customers with Time Windows & Demands]) --> Phase1
    
    Phase1[Phase 1: Construction - Parallel MIH]
    Phase1 --> P1A[Sort by Urgency]
    P1A --> P1B[Parallel Insertion Heuristic]
    P1B --> P1C[Initial Routes Created]
    
    P1C --> Phase2
    
    Phase2[Phase 2: Route Consolidation]
    Phase2 --> P2A[Aggressive Route Merging]
    P2A --> P2B{Routes Merged?}
    P2B -->|Yes| P2A
    P2B -->|No| Phase3
    
    Phase3[Phase 3: Multi-Directional Search MDS]
    Phase3 --> P3A[Fleet Reduction Loop]
    P3A --> P3B[Cost Optimization Loop]
    
    P3A --> FR1[Route Merging]
    FR1 --> FR2[Ejection Chains]
    FR2 --> FR3{Fleet Reduced?}
    FR3 -->|Yes| P3A
    FR3 -->|No| P3B
    
    P3B --> CO1[Simulated Annealing]
    CO1 --> CO2[Large Neighborhood Search]
    CO2 --> CO3[Local Search Operators]
    CO3 --> CO4{Improved?}
    CO4 -->|Yes| UpdateBest[Update Best Solution]
    CO4 -->|No| Revert[Revert & Cool Temperature]
    UpdateBest --> Check
    Revert --> Check
    
    Check{Converged?}
    Check -->|No| P3B
    Check -->|Yes| Phase4
    
    Phase4[Phase 4: Final Polishing]
    Phase4 --> P4A[Final Merge Pass]
    P4A --> Output
    
    Output([Output: Optimized Routes & Fleet Schedule])
    
    style Start fill:#e1f5ff
    style Output fill:#d4edda
    style Phase1 fill:#fff3cd
    style Phase2 fill:#fff3cd
    style Phase3 fill:#fff3cd
    style Phase4 fill:#fff3cd
    style UpdateBest fill:#d4edda
    style Revert fill:#f8d7da
```

## Key Components

### Phase 1: Construction
- **Parallel MIH**: Modified Insertion Heuristic builds initial routes efficiently
- **Time-Window Sorting**: Prioritizes urgent deliveries

### Phase 2: Consolidation
- **Aggressive Merging**: Combines underfilled routes using spatial clustering

### Phase 3: MDS Optimization
- **Fleet Reduction**: Ejection chains + route merging (Target: minimize vehicles)
- **Cost Optimization**: SA + LNS + Local Search (Target: minimize distance)

### Phase 4: Polishing
- **Final Cleanup**: Last merge attempt with low threshold

## Performance Characteristics
- **Time Complexity**: O(N²)
- **Space Complexity**: O(N)
- **Typical Runtime**: 6-12 seconds for 100 customers
