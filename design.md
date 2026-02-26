# Design Document: Bharat-Grid AI

## Overview

Bharat-Grid AI is a real-time energy orchestration system built on streaming data processing principles. The architecture combines Pathway's streaming engine for continuous data processing, a RAG-based AI agent for decision explanation, and a Streamlit dashboard for real-time visualization.

The system operates in a continuous loop: simulated sensor data flows into Pathway tables, distribution logic computes allocations based on priority rules, the RAG agent explains decisions, and the dashboard visualizes results—all updating automatically every second.

Key design principles:
- **Stream-first architecture**: All data flows through Pathway streaming tables
- **Priority-driven allocation**: Deterministic rules ensure critical infrastructure receives power first
- **Explainable AI**: Every decision is accompanied by a human-readable explanation
- **Zero-restart operation**: System runs continuously without manual intervention

## Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        SIM[Data Simulator]
        STREAM[Data Stream Queue]
    end
    
    subgraph "Processing Layer"
        PW[Pathway Engine]
        SUPPLY[Supply Table]
        DEMAND[Demand Table]
        JOIN[Real-time Join]
    end
    
    subgraph "Decision Layer"
        DIST[Distribution Logic]
        RAG[RAG Agent]
        RULES[rules.txt]
    end
    
    subgraph "Presentation Layer"
        DASH[Streamlit Dashboard]
        GRAPH[Supply/Demand Graph]
        ALERTS[Alert System]
        LOGS[Explanation Logs]
    end
    
    SIM -->|1 Hz| STREAM
    STREAM --> PW
    PW --> SUPPLY
    PW --> DEMAND
    SUPPLY --> JOIN
    DEMAND --> JOIN
    JOIN --> DIST
    DIST --> RAG
    RULES --> RAG
    DIST --> DASH
    RAG --> LOGS
    DIST --> GRAPH
    DIST --> ALERTS
```

### Component Interaction Flow

1. **Data Generation**: Simulator generates node data every 1 second
2. **Stream Ingestion**: Pathway engine ingests data into streaming tables
3. **Real-time Computation**: Pathway performs joins and aggregations automatically
4. **Distribution Decision**: Logic computes allocations based on supply/demand and priorities
5. **AI Explanation**: RAG agent generates explanation using rules document
6. **Visualization**: Dashboard updates with new data, decisions, and explanations

## Components and Interfaces

### 1. Data Simulator (simulator.py)

**Purpose**: Generate realistic streaming data for all grid nodes

**Data Model**:
```python
NodeData:
    node_id: str          # Unique identifier (e.g., "SOLAR_1", "HOSPITAL_1")
    node_type: str        # One of: "solar", "hospital", "pump", "home"
    supply_kw: float      # Energy supplied (0 for consumers)
    demand_kw: float      # Energy demanded (0 for solar)
    battery_level: float  # Battery percentage (0-100)
    weather: str          # "sunny" or "cloudy"
    timestamp: int        # Unix timestamp
```

**Node Configuration**:
- 2 Solar nodes: SOLAR_1, SOLAR_2
- 1 Hospital node: HOSPITAL_1 (critical priority)
- 2 Pump nodes: PUMP_1, PUMP_2 (medium priority)
- 3 Home nodes: HOME_1, HOME_2, HOME_3 (low priority)

**Generation Logic**:
- Solar nodes: Supply varies by weather (sunny: 15-25 kW, cloudy: 5-10 kW), no demand
- Hospital: Constant demand 20-30 kW, no supply
- Pumps: Demand 8-15 kW each, no supply
- Homes: Demand 3-7 kW each, no supply
- Weather: Random selection with 70% sunny, 30% cloudy probability
- Battery: Simulated charge/discharge based on supply/demand balance

**Interface**:
```python
def generate_node_data() -> Iterator[NodeData]:
    """
    Infinite generator yielding node data every 1 second.
    Returns data for all 8 nodes in each iteration.
    """
```

### 2. Pathway Pipeline (pathway_pipeline.py)

**Purpose**: Process streaming data and maintain real-time grid state

**Pathway Tables**:

```python
# Input stream schema
input_schema = pw.schema_from_types(
    node_id=str,
    node_type=str,
    supply_kw=float,
    demand_kw=float,
    battery_level=float,
    weather=str,
    timestamp=int
)

# Supply aggregation
supply_table = input_stream.groupby(pw.this.timestamp).reduce(
    timestamp=pw.this.timestamp,
    total_supply=pw.reducers.sum(pw.this.supply_kw)
)

# Demand aggregation
demand_table = input_stream.groupby(pw.this.timestamp).reduce(
    timestamp=pw.this.timestamp,
    total_demand=pw.reducers.sum(pw.this.demand_kw)
)

# Node-level table (latest state per node)
node_state_table = input_stream.groupby(pw.this.node_id).reduce(
    node_id=pw.this.node_id,
    node_type=pw.this.node_type,
    supply_kw=pw.this.supply_kw,
    demand_kw=pw.this.demand_kw,
    battery_level=pw.this.battery_level,
    weather=pw.this.weather,
    timestamp=pw.this.timestamp
)
```

**Distribution Computation**:
```python
def compute_distribution(supply: float, demand: float, nodes: List[NodeData]) -> DistributionDecision:
    """
    Computes energy allocation based on priority rules.
    
    Algorithm:
    1. If supply >= demand: allocate full demand to all nodes
    2. If supply < demand:
        a. Check if hospital demand can be met
        b. If not: Emergency Mode (hospital only)
        c. If yes: Allocate to hospital, then pumps, then homes until supply exhausted
    
    Returns:
        DistributionDecision with allocated nodes and disconnected nodes
    """
```

**Interface**:
```python
class DistributionDecision:
    total_supply: float
    total_demand: float
    allocated_nodes: List[Tuple[str, float]]  # (node_id, allocated_kw)
    disconnected_nodes: List[str]
    emergency_mode: bool
    timestamp: int

def create_pathway_pipeline(data_source) -> pw.Table:
    """
    Creates Pathway computation graph.
    Returns table with distribution decisions.
    """
```

### 3. RAG Engine (rag_engine.py)

**Purpose**: Generate human-readable explanations for distribution decisions using retrieval-augmented generation

**Rules Document (rules.txt)**:
```
Rule 1: Hospital Priority
Hospitals must always receive power as they provide critical medical services. 
Hospital nodes have the highest priority in the grid.

Rule 2: Pump Priority
Water pumps are essential for agriculture and drinking water supply.
Pump nodes have medium priority, second only to hospitals.

Rule 3: Home Priority
Residential homes have the lowest priority in the distribution hierarchy.
Homes are disconnected first during energy shortages.

Rule 4: Diesel Avoidance
The system should maximize solar energy usage and avoid diesel generators.
Solar energy is clean, renewable, and cost-effective.

Rule 5: Shortage Handling
During energy shortages, disconnect lowest priority nodes first.
Always maintain power to higher priority nodes before lower priority nodes.
```

**RAG Implementation**:
```python
class RAGEngine:
    def __init__(self, rules_path: str, llm_config: dict):
        """
        Initialize RAG engine with Pathway LLM xPack.
        Loads rules document into vector store.
        """
        self.rules = self._load_rules(rules_path)
        self.vector_store = self._create_vector_store()
        self.llm = self._initialize_llm(llm_config)
    
    def explain_decision(self, decision: DistributionDecision) -> str:
        """
        Generate explanation for distribution decision.
        
        Process:
        1. Retrieve relevant rules based on decision context
        2. Format decision data as context
        3. Generate explanation using LLM with retrieved rules
        4. Return human-readable explanation
        """
```

**Explanation Format**:
```
Decision Explanation:
Supply: {total_supply} kW | Demand: {total_demand} kW

{emergency_mode_message if applicable}

Allocation:
- {node_id}: {allocated_kw} kW (Priority: {priority})
...

Disconnected:
- {node_id} (Priority: {priority})
...

Reasoning: {AI-generated explanation referencing rules}
```

### 4. Streamlit Dashboard (dashboard.py)

**Purpose**: Real-time visualization of grid state and decisions

**Dashboard Layout**:

```
┌─────────────────────────────────────────────────────────┐
│  🌞 Bharat-Grid AI - Real-Time Energy Orchestrator     │
├─────────────────────────────────────────────────────────┤
│  [Emergency Alert Banner - if active]                   │
├─────────────────────────────────────────────────────────┤
│  📊 Supply vs Demand (Live Graph)                       │
│  [Line chart showing last 60 seconds]                   │
├─────────────────────────────────────────────────────────┤
│  ⚡ Current Grid Status                                 │
│  Total Supply: XX kW | Total Demand: XX kW             │
│  Balance: XX kW                                         │
├─────────────────────────────────────────────────────────┤
│  🔌 Active Nodes                    ❌ Disconnected     │
│  [List with status indicators]      [List]             │
├─────────────────────────────────────────────────────────┤
│  🤖 AI Decision Log                                     │
│  [Scrolling explanation text]                           │
└─────────────────────────────────────────────────────────┘
```

**Update Mechanism**:
```python
def render_dashboard():
    """
    Main dashboard rendering function.
    Uses st.empty() containers for real-time updates.
    Polls Pathway output table every 1 second.
    """
    
    # Create placeholder containers
    alert_container = st.empty()
    graph_container = st.empty()
    status_container = st.empty()
    nodes_container = st.empty()
    log_container = st.empty()
    
    # Update loop
    while True:
        latest_decision = get_latest_decision()
        
        # Update each section
        update_alert(alert_container, latest_decision)
        update_graph(graph_container, decision_history)
        update_status(status_container, latest_decision)
        update_nodes(nodes_container, latest_decision)
        update_log(log_container, latest_decision)
        
        time.sleep(1)
```

**Visualization Components**:
- **Supply/Demand Graph**: Plotly line chart with 60-second rolling window
- **Node Status Cards**: Color-coded cards (green=active, red=disconnected, orange=emergency)
- **Priority Indicators**: Visual badges showing node priority levels
- **Emergency Banner**: Full-width red alert when Emergency Mode is active

### 5. Main Orchestrator (main.py)

**Purpose**: Coordinate all components and manage system lifecycle

**Execution Flow**:
```python
def main():
    """
    1. Initialize simulator
    2. Create Pathway pipeline
    3. Start RAG engine
    4. Launch dashboard in separate thread
    5. Run Pathway computation
    """
    
    # Setup
    simulator = DataSimulator()
    data_stream = simulator.generate_node_data()
    
    # Pathway pipeline
    pipeline = create_pathway_pipeline(data_stream)
    
    # RAG engine
    rag = RAGEngine("rules.txt", llm_config)
    
    # Attach RAG to pipeline output
    pipeline = pipeline.select(
        *pw.this,
        explanation=pw.apply(rag.explain_decision, pw.this)
    )
    
    # Start dashboard in thread
    dashboard_thread = threading.Thread(
        target=run_dashboard,
        args=(pipeline,)
    )
    dashboard_thread.start()
    
    # Run Pathway computation (blocking)
    pw.run()
```

## Data Models

### Core Data Structures

```python
from dataclasses import dataclass
from typing import List, Tuple
from enum import Enum

class NodeType(Enum):
    SOLAR = "solar"
    HOSPITAL = "hospital"
    PUMP = "pump"
    HOME = "home"

class Priority(Enum):
    CRITICAL = 1  # Hospital
    MEDIUM = 2    # Pump
    LOW = 3       # Home

@dataclass
class NodeData:
    """Raw sensor data from a grid node"""
    node_id: str
    node_type: NodeType
    supply_kw: float
    demand_kw: float
    battery_level: float
    weather: str
    timestamp: int

@dataclass
class NodeAllocation:
    """Energy allocation for a single node"""
    node_id: str
    node_type: NodeType
    priority: Priority
    requested_kw: float
    allocated_kw: float
    is_connected: bool

@dataclass
class DistributionDecision:
    """Complete distribution decision for one cycle"""
    timestamp: int
    total_supply: float
    total_demand: float
    allocations: List[NodeAllocation]
    emergency_mode: bool
    explanation: str  # Generated by RAG

@dataclass
class GridState:
    """Complete grid state at a point in time"""
    timestamp: int
    nodes: List[NodeData]
    decision: DistributionDecision
```

### Priority Mapping

```python
PRIORITY_MAP = {
    NodeType.HOSPITAL: Priority.CRITICAL,
    NodeType.PUMP: Priority.MEDIUM,
    NodeType.HOME: Priority.LOW,
    NodeType.SOLAR: None  # Producers have no priority
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Generated data completeness
*For any* generated node data point, it must contain all required fields: node_id, node_type, supply_kw, demand_kw, battery_level, weather, and timestamp, with valid types for each field.

**Validates: Requirements 1.2**

### Property 2: Realistic value ranges
*For any* generated node data, the values must be realistic for the node type and weather condition: solar nodes have higher supply when sunny than cloudy, consumer nodes have zero supply, solar nodes have zero demand, and all values are non-negative.

**Validates: Requirements 1.4**

### Property 3: Supply and demand aggregation
*For any* set of node data at a given timestamp, the computed total supply must equal the sum of all individual supply values, and the computed total demand must equal the sum of all individual demand values.

**Validates: Requirements 2.4**

### Property 4: Full allocation when supply exceeds demand
*For any* grid state where total supply is greater than or equal to total demand, all consumer nodes must receive their full requested demand amount.

**Validates: Requirements 3.1**

### Property 5: Priority-based allocation ordering
*For any* grid state where total supply is less than total demand, if a node with priority P receives any power, then all nodes with priority higher than P must have their demands fully satisfied. Specifically: if any pump receives power, all hospitals must be fully satisfied; if any home receives power, all hospitals and pumps must be fully satisfied.

**Validates: Requirements 3.2, 3.3, 3.4**

### Property 6: Explanation generation
*For any* distribution decision, an explanation string must be generated that is non-empty and contains human-readable text.

**Validates: Requirements 4.3**

### Property 7: Explanation references rules
*For any* generated explanation, it must contain at least one reference to a rule from the rules document, either by rule number (e.g., "Rule 1") or by rule content.

**Validates: Requirements 4.4**

### Property 8: Decision output completeness
*For any* distribution decision output, it must contain all required fields: total_supply, total_demand, a list of allocated nodes with amounts, a list of disconnected nodes, an explanation, and a timestamp.

**Validates: Requirements 5.1, 5.2, 5.3, 5.5**

### Property 9: Emergency mode activation
*For any* grid state where the sum of hospital demands exceeds total available supply, the emergency_mode flag must be set to true.

**Validates: Requirements 7.1**

### Property 10: Emergency mode allocation
*For any* distribution decision where emergency_mode is true, only hospital nodes may appear in the allocated nodes list, all non-hospital nodes must be disconnected, and the sum of hospital allocations must equal the total available supply.

**Validates: Requirements 7.2, 7.3**

### Property 11: Emergency mode deactivation
*For any* grid state where total available supply is greater than or equal to the sum of hospital demands, the emergency_mode flag must be set to false.

**Validates: Requirements 7.5**

### Property 12: Conservation of energy
*For any* distribution decision, the sum of all allocated energy across all nodes must be less than or equal to the total available supply (no energy can be allocated that doesn't exist).

**Validates: Requirements 3.1, 3.2** (implicit correctness property)

## Error Handling

### Data Generation Errors

**Invalid Node Configuration**:
- Error: Attempting to create nodes with invalid types
- Handling: Validate node type against NodeType enum, raise ValueError with descriptive message
- Recovery: System should not start with invalid configuration

**Value Range Violations**:
- Error: Generated values outside realistic bounds (negative energy, battery > 100%)
- Handling: Clamp values to valid ranges, log warning
- Recovery: Continue operation with clamped values

### Pathway Processing Errors

**Stream Interruption**:
- Error: Data stream stops or becomes unavailable
- Handling: Log error, attempt to reconnect to data source
- Recovery: Resume processing when stream is restored

**Computation Failures**:
- Error: Pathway computation raises exception (e.g., division by zero)
- Handling: Log full stack trace, emit error state to output
- Recovery: Continue processing next data batch

**Table Join Failures**:
- Error: Missing data for expected nodes in join operation
- Handling: Use default values (0 for missing supply/demand)
- Recovery: Continue with partial data, log warning

### Distribution Logic Errors

**Negative Supply/Demand**:
- Error: Computed totals are negative
- Handling: Treat as zero, log error
- Recovery: Continue with zero value

**Allocation Exceeds Supply**:
- Error: Bug in allocation logic causes over-allocation
- Handling: Detect in validation, scale allocations proportionally to match supply
- Recovery: Log critical error, apply corrected allocation

**Priority Violation**:
- Error: Lower priority node allocated before higher priority satisfied
- Handling: Detect in validation, reject decision, recompute
- Recovery: Log critical error, use fallback allocation (hospital only)

### RAG Engine Errors

**Rules File Missing**:
- Error: rules.txt not found at startup
- Handling: Raise FileNotFoundError with clear message
- Recovery: System should not start without rules

**LLM API Failure**:
- Error: LLM service unavailable or returns error
- Handling: Retry up to 3 times with exponential backoff
- Recovery: If all retries fail, use template-based explanation without AI generation

**Explanation Generation Timeout**:
- Error: LLM takes too long to respond (>5 seconds)
- Handling: Cancel request, use template-based explanation
- Recovery: Continue with next decision cycle

### Dashboard Errors

**Pathway Connection Lost**:
- Error: Cannot read from Pathway output table
- Handling: Display "Connection Lost" message, attempt reconnection
- Recovery: Resume display when connection restored

**Rendering Failures**:
- Error: Streamlit component raises exception
- Handling: Log error, display error message in component area
- Recovery: Continue rendering other components

**Data Format Errors**:
- Error: Received data doesn't match expected schema
- Handling: Log error with data sample, skip rendering that update
- Recovery: Continue with next data update

### General Error Handling Principles

1. **Fail Fast on Configuration**: Invalid configuration should prevent system startup
2. **Graceful Degradation**: Transient errors should not crash the system
3. **Comprehensive Logging**: All errors logged with context and timestamps
4. **User Visibility**: Critical errors displayed in dashboard
5. **Recovery Mechanisms**: Automatic retry for transient failures
6. **Validation Layers**: Validate data at module boundaries

## Testing Strategy

### Overview

The testing strategy employs a dual approach combining property-based testing for universal correctness guarantees and unit testing for specific examples and edge cases. Property-based tests validate that the system behaves correctly across all possible inputs, while unit tests verify concrete scenarios and integration points.

### Property-Based Testing

**Framework**: Use `hypothesis` library for Python property-based testing

**Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with feature name and property number
- Tag format: `# Feature: bharat-grid-ai, Property N: [property text]`

**Test Organization**:
```
tests/
├── test_properties.py          # All property-based tests
├── test_simulator_unit.py      # Unit tests for simulator
├── test_distribution_unit.py   # Unit tests for distribution logic
├── test_rag_unit.py           # Unit tests for RAG engine
└── conftest.py                # Shared fixtures and generators
```

**Property Test Implementation Pattern**:
```python
from hypothesis import given, strategies as st
import pytest

@given(
    supply=st.floats(min_value=0, max_value=100),
    demand=st.floats(min_value=0, max_value=100)
)
def test_property_4_full_allocation_when_supply_exceeds_demand(supply, demand):
    """
    Feature: bharat-grid-ai, Property 4: Full allocation when supply exceeds demand
    
    For any grid state where total supply >= total demand,
    all consumer nodes must receive their full requested demand.
    """
    # Assume supply >= demand for this test
    if supply < demand:
        return  # Skip this example
    
    # Create test grid state
    nodes = create_test_nodes(total_demand=demand)
    
    # Compute distribution
    decision = compute_distribution(supply, demand, nodes)
    
    # Verify all nodes fully allocated
    for node in nodes:
        if node.node_type != NodeType.SOLAR:
            allocation = find_allocation(decision, node.node_id)
            assert allocation.allocated_kw == node.demand_kw
```

**Custom Generators**:
```python
# conftest.py
from hypothesis import strategies as st

@st.composite
def grid_state_strategy(draw):
    """Generate valid grid states for testing"""
    num_hospitals = draw(st.integers(min_value=1, max_value=3))
    num_pumps = draw(st.integers(min_value=1, max_value=5))
    num_homes = draw(st.integers(min_value=1, max_value=10))
    num_solar = draw(st.integers(min_value=1, max_value=5))
    
    nodes = []
    # Generate hospital nodes
    for i in range(num_hospitals):
        nodes.append(draw(hospital_node_strategy(f"HOSPITAL_{i}")))
    # ... similar for other node types
    
    return GridState(nodes=nodes)

@st.composite
def hospital_node_strategy(draw, node_id):
    """Generate valid hospital node data"""
    return NodeData(
        node_id=node_id,
        node_type=NodeType.HOSPITAL,
        supply_kw=0.0,
        demand_kw=draw(st.floats(min_value=20, max_value=30)),
        battery_level=draw(st.floats(min_value=0, max_value=100)),
        weather="sunny",
        timestamp=draw(st.integers(min_value=0))
    )
```

### Unit Testing

**Framework**: Use `pytest` for unit testing

**Focus Areas**:
- Specific examples demonstrating correct behavior
- Edge cases (empty grids, single node, all nodes same priority)
- Error conditions and exception handling
- Integration between components
- Configuration validation

**Example Unit Tests**:
```python
def test_emergency_mode_with_single_hospital():
    """Test emergency mode activates when hospital demand exceeds supply"""
    hospital = create_hospital_node("H1", demand=30)
    solar = create_solar_node("S1", supply=20)
    
    decision = compute_distribution(20, 30, [hospital, solar])
    
    assert decision.emergency_mode is True
    assert len(decision.allocated_nodes) == 1
    assert decision.allocated_nodes[0][0] == "H1"

def test_priority_ordering_with_shortage():
    """Test that pumps are disconnected before hospitals during shortage"""
    hospital = create_hospital_node("H1", demand=20)
    pump = create_pump_node("P1", demand=10)
    solar = create_solar_node("S1", supply=25)
    
    decision = compute_distribution(25, 30, [hospital, pump, solar])
    
    # Hospital should be fully allocated
    assert find_allocation(decision, "H1").allocated_kw == 20
    # Pump should get remaining 5 kW
    assert find_allocation(decision, "P1").allocated_kw == 5

def test_rag_explanation_contains_rule_reference():
    """Test that RAG explanations reference rules from rules.txt"""
    decision = create_test_decision(emergency_mode=True)
    rag = RAGEngine("rules.txt", test_llm_config)
    
    explanation = rag.explain_decision(decision)
    
    assert "Rule 1" in explanation or "Hospital" in explanation
```

**Edge Case Tests**:
```python
def test_zero_supply_zero_demand():
    """Test system handles zero supply and demand gracefully"""
    nodes = [create_hospital_node("H1", demand=0)]
    decision = compute_distribution(0, 0, nodes)
    assert decision.emergency_mode is False

def test_all_nodes_same_priority():
    """Test distribution when all consumer nodes have same priority"""
    # This is an edge case that shouldn't occur in normal operation
    # but tests robustness
    pass

def test_supply_exactly_equals_demand():
    """Test boundary condition where supply == demand"""
    pass
```

### Integration Testing

**Scope**: Test interactions between major components

**Key Integration Tests**:
1. **Simulator → Pathway**: Verify data flows correctly into Pathway tables
2. **Pathway → Distribution**: Verify distribution logic receives correct aggregated data
3. **Distribution → RAG**: Verify RAG receives complete decision context
4. **RAG → Dashboard**: Verify dashboard receives and displays explanations
5. **End-to-End**: Verify complete data flow from generation to visualization

**Example Integration Test**:
```python
def test_end_to_end_distribution_cycle():
    """Test complete cycle from data generation to decision output"""
    # Setup
    simulator = DataSimulator()
    pipeline = create_pathway_pipeline(simulator.generate_node_data())
    rag = RAGEngine("rules.txt", test_llm_config)
    
    # Generate one cycle of data
    data_batch = next(simulator.generate_node_data())
    
    # Process through pipeline
    decision = pipeline.process(data_batch)
    
    # Generate explanation
    explanation = rag.explain_decision(decision)
    
    # Verify complete output
    assert decision.total_supply > 0
    assert decision.total_demand > 0
    assert len(explanation) > 0
    assert decision.timestamp == data_batch[0].timestamp
```

### Test Coverage Goals

- **Line Coverage**: Minimum 80% for core logic modules
- **Branch Coverage**: Minimum 70% for decision logic
- **Property Coverage**: 100% of design properties must have corresponding tests
- **Edge Case Coverage**: All identified edge cases must have unit tests

### Continuous Testing

**Pre-commit Hooks**:
- Run fast unit tests (<5 seconds)
- Run linting and type checking

**CI Pipeline**:
1. Run all unit tests
2. Run property-based tests (100 iterations)
3. Run integration tests
4. Generate coverage report
5. Fail if coverage below thresholds

**Performance Testing**:
- Measure data processing latency (target: <100ms per cycle)
- Measure dashboard update frequency (target: 1 Hz)
- Measure memory usage over 1-hour run (target: <500MB)

### Testing Best Practices

1. **Isolation**: Each test should be independent and not rely on global state
2. **Determinism**: Use fixed random seeds for reproducible property tests
3. **Clear Assertions**: Each test should have clear, specific assertions
4. **Descriptive Names**: Test names should describe what is being tested
5. **Fast Execution**: Unit tests should complete in milliseconds
6. **Comprehensive Fixtures**: Reuse test data generators across tests
7. **Error Messages**: Assertions should include helpful error messages

### Manual Testing Checklist

Before deployment, manually verify:
- [ ] Dashboard loads and displays initial state
- [ ] Supply/demand graph updates in real-time
- [ ] Emergency mode banner appears when triggered
- [ ] Node status cards update correctly
- [ ] AI explanations are readable and relevant
- [ ] System runs for 10+ minutes without crashes
- [ ] All priority scenarios work correctly (surplus, shortage, emergency)
