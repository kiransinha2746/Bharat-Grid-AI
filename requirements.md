# Requirements Document

## Introduction

Bharat-Grid AI is a real-time decentralized green energy orchestrator designed to simulate and optimize energy distribution in rural Indian micro-grids powered by solar energy. The system uses AI-driven decision-making to prioritize critical infrastructure during energy shortages while maintaining continuous operation through streaming data processing.

## Glossary

- **Grid_System**: The complete energy distribution system managing supply and demand
- **Node**: An individual entity in the grid (solar source, hospital, pump, or home)
- **Solar_Node**: A node that generates solar energy
- **Consumer_Node**: A node that consumes energy (hospital, pump, or home)
- **Data_Stream**: Real-time flow of energy metrics from all nodes
- **Pathway_Engine**: The streaming data processing framework handling real-time computations
- **RAG_Agent**: Retrieval-Augmented Generation AI agent providing decision explanations
- **Emergency_Mode**: Critical state when hospital demand cannot be met
- **Priority_Level**: Classification of nodes (critical, medium, low)
- **Dashboard**: Real-time visualization interface for grid monitoring

## Requirements

### Requirement 1: Real-Time Data Stream Simulation

**User Story:** As a system operator, I want to receive live energy data from all grid nodes every second, so that I can monitor the grid state in real-time.

#### Acceptance Criteria

1. WHEN the system starts, THE Data_Stream SHALL generate simulated data every 1 second
2. THE Data_Stream SHALL include node ID, node type, energy supply in kW, energy demand in kW, battery level percentage, and weather condition for each node
3. THE Grid_System SHALL maintain at least 1 hospital node, 2 pump nodes, 3 home nodes, and 2 solar source nodes
4. WHEN generating data, THE Data_Stream SHALL produce realistic values based on node type and weather conditions
5. THE Data_Stream SHALL continue generating data indefinitely until system shutdown

### Requirement 2: Streaming Data Processing

**User Story:** As a system operator, I want the grid to process streaming data automatically, so that energy distribution updates in real-time without manual intervention.

#### Acceptance Criteria

1. THE Pathway_Engine SHALL ingest data from the Data_Stream continuously
2. THE Pathway_Engine SHALL maintain separate tables for energy supply and energy demand
3. WHEN new data arrives, THE Pathway_Engine SHALL perform real-time joins between node data
4. THE Pathway_Engine SHALL compute total supply and total demand automatically on each update
5. THE Pathway_Engine SHALL update grid state without requiring manual triggers or system restarts

### Requirement 3: Priority-Based Energy Distribution

**User Story:** As a system operator, I want energy distributed based on node priority, so that critical infrastructure receives power first during shortages.

#### Acceptance Criteria

1. WHEN total supply exceeds total demand, THE Grid_System SHALL distribute energy to all nodes
2. WHEN total supply is less than total demand, THE Grid_System SHALL prioritize hospital nodes first, pump nodes second, and home nodes third
3. WHEN supply is insufficient for all nodes, THE Grid_System SHALL disconnect lowest priority nodes first
4. THE Grid_System SHALL ensure hospital nodes receive power before any other consumer nodes
5. THE Grid_System SHALL recalculate distribution decisions on every data update

### Requirement 4: RAG-Based Decision Explanation

**User Story:** As a system operator, I want AI-generated explanations for distribution decisions, so that I understand why certain nodes were prioritized or disconnected.

#### Acceptance Criteria

1. THE RAG_Agent SHALL load energy distribution rules from a rules.txt document
2. THE rules.txt document SHALL contain at least 5 rules covering hospital priority, pump priority, home priority, diesel avoidance, and shortage handling
3. WHEN a distribution decision is made, THE RAG_Agent SHALL generate a human-readable explanation
4. THE RAG_Agent SHALL reference specific rules when explaining decisions
5. THE RAG_Agent SHALL use Pathway LLM xPack for retrieval-augmented generation

### Requirement 5: Decision Output Generation

**User Story:** As a system operator, I want detailed output for each distribution cycle, so that I can audit and verify system decisions.

#### Acceptance Criteria

1. THE Grid_System SHALL output total supply and total demand for each cycle
2. THE Grid_System SHALL list all nodes receiving power with their allocated amounts
3. THE Grid_System SHALL list all nodes that were disconnected
4. THE Grid_System SHALL include the AI-generated explanation for the distribution decision
5. THE Grid_System SHALL timestamp each decision output

### Requirement 6: Real-Time Dashboard Visualization

**User Story:** As a system operator, I want a live dashboard showing grid status, so that I can monitor energy distribution visually.

#### Acceptance Criteria

1. THE Dashboard SHALL display a live graph comparing energy supply versus demand over time
2. THE Dashboard SHALL show a list of all active nodes with their current status
3. THE Dashboard SHALL visualize priority-based distribution decisions
4. THE Dashboard SHALL display alerts when Emergency_Mode is activated
5. THE Dashboard SHALL show a scrolling log of AI-generated explanations
6. WHEN new data arrives, THE Dashboard SHALL update automatically without page refresh

### Requirement 7: Emergency Mode Activation

**User Story:** As a system operator, I want automatic emergency mode when hospital demand cannot be met, so that critical medical infrastructure is protected.

#### Acceptance Criteria

1. WHEN hospital demand exceeds total available supply, THE Grid_System SHALL activate Emergency_Mode
2. WHEN Emergency_Mode is active, THE Grid_System SHALL disconnect all non-hospital nodes
3. WHEN Emergency_Mode is active, THE Grid_System SHALL allocate all available power to hospital nodes
4. WHEN Emergency_Mode is active, THE Dashboard SHALL display "🚨 Emergency Mode Activated: Supplying hospital only"
5. WHEN supply becomes sufficient for hospital demand, THE Grid_System SHALL deactivate Emergency_Mode and resume normal priority-based distribution

### Requirement 8: Modular System Architecture

**User Story:** As a developer, I want a modular codebase with clear separation of concerns, so that the system is maintainable and extensible.

#### Acceptance Criteria

1. THE Grid_System SHALL separate functionality into distinct modules: main.py, simulator.py, pathway_pipeline.py, rag_engine.py, and dashboard.py
2. THE simulator.py module SHALL handle all data generation logic
3. THE pathway_pipeline.py module SHALL contain all Pathway streaming processing logic
4. THE rag_engine.py module SHALL implement RAG-based decision explanation
5. THE dashboard.py module SHALL implement the Streamlit visualization interface
6. THE Grid_System SHALL include rules.txt, requirements.txt, and README.md files

### Requirement 9: System Documentation

**User Story:** As a new user, I want comprehensive documentation, so that I can understand, install, and run the system.

#### Acceptance Criteria

1. THE README.md file SHALL explain the problem statement and use case
2. THE README.md file SHALL describe the system architecture with component descriptions
3. THE README.md file SHALL provide step-by-step installation instructions
4. THE README.md file SHALL include commands to run the system
5. THE README.md file SHALL show sample output demonstrating system behavior

### Requirement 10: Local Execution Environment

**User Story:** As a developer, I want to run the entire system locally, so that I can develop and test without external dependencies.

#### Acceptance Criteria

1. THE Grid_System SHALL run entirely on a local machine without requiring cloud services
2. THE Grid_System SHALL use Python as the primary programming language
3. THE Grid_System SHALL use Pathway framework for real-time stream processing
4. THE Grid_System SHALL continue processing updates without requiring system restarts
5. THE requirements.txt file SHALL list all Python dependencies with compatible versions
