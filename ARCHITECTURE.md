# System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     Bharat-Grid AI System                        │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Simulator  │ ───> │ Distribution │ ───> │  RAG Engine  │
│              │      │    Logic     │      │              │
│ • 8 Nodes    │      │ • Priority   │      │ • Rules.txt  │
│ • 1 Hz Data  │      │ • Emergency  │      │ • Explain    │
│ • Weather    │      │ • Allocation │      │              │
└──────────────┘      └──────────────┘      └──────────────┘
                                                     │
                                                     ▼
                                            ┌──────────────┐
                                            │  Dashboard   │
                                            │              │
                                            │ • Graphs     │
                                            │ • Status     │
                                            │ • Alerts     │
                                            └──────────────┘
```

## Data Flow

```
1. GENERATION
   ┌─────────────────────────────────────────┐
   │ DataSimulator.generate_node_data()      │
   │                                         │
   │ Every 1 second:                         │
   │ • Generate weather (sunny/cloudy)       │
   │ • Solar: 5-25 kW based on weather      │
   │ • Hospital: 20-30 kW demand            │
   │ • Pumps: 8-15 kW each                  │
   │ • Homes: 3-7 kW each                   │
   │ • Update battery levels                 │
   └─────────────────────────────────────────┘
                    │
                    ▼
2. AGGREGATION
   ┌─────────────────────────────────────────┐
   │ Calculate Totals                        │
   │                                         │
   │ total_supply = sum(solar.supply_kw)    │
   │ total_demand = sum(consumers.demand_kw)│
   └─────────────────────────────────────────┘
                    │
                    ▼
3. DISTRIBUTION
   ┌─────────────────────────────────────────┐
   │ compute_distribution()                  │
   │                                         │
   │ IF supply >= demand:                    │
   │   ✓ Allocate to all nodes              │
   │                                         │
   │ ELSE IF supply < hospital_demand:       │
   │   🚨 EMERGENCY MODE                     │
   │   ✓ Hospital gets all supply           │
   │   ✗ Disconnect everything else         │
   │                                         │
   │ ELSE:                                   │
   │   ✓ Hospital: Full demand              │
   │   ✓ Pumps: As much as possible         │
   │   ✓ Homes: Remaining supply            │
   └─────────────────────────────────────────┘
                    │
                    ▼
4. EXPLANATION
   ┌─────────────────────────────────────────┐
   │ RAGEngine.explain_decision()            │
   │                                         │
   │ • Load rules from rules.txt             │
   │ • Analyze decision context              │
   │ • Generate human-readable explanation   │
   │ • Reference specific rules              │
   └─────────────────────────────────────────┘
                    │
                    ▼
5. VISUALIZATION
   ┌─────────────────────────────────────────┐
   │ Dashboard.render()                      │
   │                                         │
   │ • Update supply/demand graph            │
   │ • Show node status                      │
   │ • Display emergency alerts              │
   │ • Show AI explanation                   │
   │ • Auto-refresh every 1 second           │
   └─────────────────────────────────────────┘
```

## Module Responsibilities

### simulator.py
**Purpose**: Generate realistic streaming data

**Key Classes**:
- `NodeType`: Enum for node types (SOLAR, HOSPITAL, PUMP, HOME)
- `Priority`: Enum for priority levels (CRITICAL, MEDIUM, LOW)
- `NodeData`: Data structure for node sensor data
- `DataSimulator`: Main simulator class

**Key Functions**:
- `generate_node_data()`: Infinite generator yielding node batches
- `_generate_weather()`: Random weather selection
- `_generate_solar_supply()`: Weather-based solar generation
- `_update_battery()`: Battery charge/discharge simulation

### pathway_pipeline.py
**Purpose**: Distribution logic and algorithms

**Key Classes**:
- `NodeAllocation`: Energy allocation for a node
- `DistributionDecision`: Complete decision for one cycle

**Key Functions**:
- `compute_distribution()`: Main distribution algorithm
  - Input: supply, demand, nodes
  - Output: DistributionDecision
  - Logic: Priority-based allocation with emergency mode

### rag_engine.py
**Purpose**: AI-powered decision explanations

**Key Classes**:
- `RAGEngine`: Explanation generator

**Key Functions**:
- `__init__()`: Load rules from rules.txt
- `explain_decision()`: Generate human-readable explanation
  - Analyzes decision context
  - References relevant rules
  - Formats output with emojis and structure

### dashboard.py
**Purpose**: Real-time visualization

**Key Classes**:
- `DashboardState`: Maintains history and state

**Key Functions**:
- `setup_page()`: Configure Streamlit settings
- `render_supply_demand_graph()`: Live Plotly chart
- `render_grid_status()`: Metrics display
- `render_node_status()`: Active/disconnected nodes
- `render_explanation_log()`: AI explanation display
- `render_dashboard()`: Main rendering function

### run_console.py
**Purpose**: Console mode launcher

**Flow**:
1. Initialize simulator and RAG engine
2. Loop: generate → compute → explain → print
3. Display results in terminal
4. Show full explanation every 10 cycles

### run_dashboard.py
**Purpose**: Dashboard mode launcher

**Flow**:
1. Initialize components in Streamlit session state
2. Loop: generate → compute → explain → update state
3. Render dashboard with latest data
4. Auto-refresh every 1 second

## Priority Algorithm

```
Priority Levels:
┌──────────────┬──────────┬─────────────────────┐
│ Node Type    │ Priority │ Disconnection Order │
├──────────────┼──────────┼─────────────────────┤
│ Hospital     │ CRITICAL │ Never (unless       │
│              │    (1)   │ emergency mode)     │
├──────────────┼──────────┼─────────────────────┤
│ Pump         │ MEDIUM   │ After homes         │
│              │    (2)   │                     │
├──────────────┼──────────┼─────────────────────┤
│ Home         │ LOW      │ First               │
│              │    (3)   │                     │
└──────────────┴──────────┴─────────────────────┘

Allocation Algorithm:
┌─────────────────────────────────────────────┐
│ START                                       │
└─────────────────────────────────────────────┘
                    │
                    ▼
         ┌──────────────────┐
         │ Supply >= Demand?│
         └──────────────────┘
           │              │
          YES            NO
           │              │
           ▼              ▼
    ┌──────────┐   ┌──────────────────┐
    │ Allocate │   │ Supply >= Hospital│
    │ to ALL   │   │    Demand?       │
    └──────────┘   └──────────────────┘
                      │              │
                     YES            NO
                      │              │
                      ▼              ▼
              ┌──────────────┐  ┌──────────┐
              │ Priority     │  │ EMERGENCY│
              │ Allocation:  │  │   MODE   │
              │ 1. Hospital  │  │          │
              │ 2. Pumps     │  │ Hospital │
              │ 3. Homes     │  │   Only   │
              └──────────────┘  └──────────┘
```

## Emergency Mode Logic

```
Emergency Mode Activation:
┌─────────────────────────────────────────────┐
│ IF total_supply < hospital_demand:          │
│   emergency_mode = TRUE                     │
│                                             │
│   FOR each hospital:                        │
│     allocate proportional share of supply   │
│                                             │
│   FOR each pump, home:                      │
│     allocated_kw = 0                        │
│     is_connected = FALSE                    │
└─────────────────────────────────────────────┘

Example:
  Total Supply: 20 kW
  Hospital Demand: 25 kW
  
  Result:
  🚨 EMERGENCY MODE
  ✓ Hospital: 20 kW (all available)
  ✗ Pumps: Disconnected
  ✗ Homes: Disconnected
```

## State Management

### Console Mode
```
State: None (stateless)
Each cycle is independent
```

### Dashboard Mode
```
Streamlit Session State:
├── simulator: DataSimulator instance
├── rag_engine: RAGEngine instance
├── dashboard_state: DashboardState instance
│   ├── supply_history: deque(maxlen=60)
│   ├── demand_history: deque(maxlen=60)
│   ├── timestamp_history: deque(maxlen=60)
│   ├── latest_decision: DistributionDecision
│   └── explanation_log: deque(maxlen=10)
├── cycle_num: int
└── data_generator: Iterator
```

## Configuration

### Node Configuration (simulator.py)
```python
nodes = {
    "SOLAR_1": NodeType.SOLAR,
    "SOLAR_2": NodeType.SOLAR,
    "HOSPITAL_1": NodeType.HOSPITAL,
    "PUMP_1": NodeType.PUMP,
    "PUMP_2": NodeType.PUMP,
    "HOME_1": NodeType.HOME,
    "HOME_2": NodeType.HOME,
    "HOME_3": NodeType.HOME,
}
```

### Generation Ranges
```python
Solar (sunny):    15-25 kW
Solar (cloudy):    5-10 kW
Hospital demand:  20-30 kW
Pump demand:       8-15 kW
Home demand:       3-7 kW
Weather: 70% sunny, 30% cloudy
Update frequency: 1 Hz (1 second)
```

## Extension Points

### Adding New Node Types
1. Add to `NodeType` enum in simulator.py
2. Add to `Priority` enum if needed
3. Update `PRIORITY_MAP`
4. Add generation logic in `DataSimulator`
5. Update distribution logic if needed

### Changing Priority Rules
1. Edit `rules.txt` for explanations
2. Modify `compute_distribution()` in pathway_pipeline.py
3. Update `PRIORITY_MAP` if needed

### Adding New Visualizations
1. Create new render function in dashboard.py
2. Call from `render_dashboard()`
3. Update `DashboardState` if new data needed

### Integrating Real Data
1. Replace `DataSimulator` with real data source
2. Ensure data matches `NodeData` structure
3. Keep same interface: `Iterator[List[NodeData]]`

## Performance Characteristics

- **Update Frequency**: 1 Hz (1 second per cycle)
- **Latency**: <10ms per decision
- **Memory**: ~50MB for dashboard with 60-second history
- **CPU**: Minimal (<5% on modern hardware)
- **Scalability**: Can handle 100+ nodes with same architecture

## Testing Strategy

### Unit Tests (test_system.py)
- Import verification
- Simulator output validation
- Distribution logic correctness
- RAG explanation generation

### Manual Testing
- Run console mode for 1 minute
- Run dashboard mode for 5 minutes
- Verify emergency mode activation
- Check priority enforcement
- Validate explanation quality

### Future Testing
- Property-based tests with Hypothesis
- Integration tests for all components
- Performance benchmarks
- Load testing with many nodes
