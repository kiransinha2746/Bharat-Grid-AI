# Implementation Plan: Bharat-Grid AI

## Overview

This implementation plan breaks down the Bharat-Grid AI system into incremental coding tasks. The approach follows a bottom-up strategy: first building core data structures and simulation, then adding Pathway streaming processing, integrating RAG-based explanations, and finally wiring everything together with the dashboard. Each task builds on previous work to ensure continuous integration.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create directory structure with all required Python modules
  - Create requirements.txt with Pathway, Streamlit, Hypothesis, and other dependencies
  - Create rules.txt with the 5 energy distribution rules
  - Set up basic README.md with project description
  - _Requirements: 8.6, 10.5_

- [ ] 2. Implement core data models and node simulator
  - [x] 2.1 Create data models in simulator.py
    - Define NodeType, Priority, NodeData, NodeAllocation, DistributionDecision, and GridState dataclasses
    - Implement PRIORITY_MAP dictionary
    - _Requirements: 1.2, 1.3_
  
  - [ ]* 2.2 Write property test for data model completeness
    - **Property 1: Generated data completeness**
    - **Validates: Requirements 1.2**
  
  - [x] 2.3 Implement DataSimulator class
    - Create node initialization (1 hospital, 2 pumps, 3 homes, 2 solar)
    - Implement generate_node_data() method with realistic value generation based on node type and weather
    - Add 1-second delay between generations
    - _Requirements: 1.1, 1.3, 1.4_
  
  - [ ]* 2.4 Write property test for realistic value ranges
    - **Property 2: Realistic value ranges**
    - **Validates: Requirements 1.4**

- [ ] 3. Implement distribution logic
  - [x] 3.1 Create pathway_pipeline.py with distribution algorithm
    - Implement compute_distribution() function with priority-based allocation logic
    - Handle three cases: supply >= demand, supply < demand with priority ordering, emergency mode
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 7.1, 7.2, 7.3, 7.5_
  
  - [ ]* 3.2 Write property test for full allocation when supply exceeds demand
    - **Property 4: Full allocation when supply exceeds demand**
    - **Validates: Requirements 3.1**
  
  - [ ]* 3.3 Write property test for priority-based allocation ordering
    - **Property 5: Priority-based allocation ordering**
    - **Validates: Requirements 3.2, 3.3, 3.4**
  
  - [ ]* 3.4 Write property test for emergency mode activation
    - **Property 9: Emergency mode activation**
    - **Validates: Requirements 7.1**
  
  - [ ]* 3.5 Write property test for emergency mode allocation
    - **Property 10: Emergency mode allocation**
    - **Validates: Requirements 7.2, 7.3**
  
  - [ ]* 3.6 Write property test for emergency mode deactivation
    - **Property 11: Emergency mode deactivation**
    - **Validates: Requirements 7.5**
  
  - [ ]* 3.7 Write property test for conservation of energy
    - **Property 12: Conservation of energy**
    - **Validates: Requirements 3.1, 3.2**
  
  - [ ]* 3.8 Write unit tests for distribution edge cases
    - Test zero supply/demand, single node, exact supply=demand boundary
    - _Requirements: 3.1, 3.2, 7.1_

- [ ] 4. Checkpoint - Ensure core logic tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Integrate Pathway streaming engine
  - [ ] 5.1 Implement Pathway pipeline in pathway_pipeline.py
    - Define input_schema for streaming data
    - Create supply_table and demand_table with groupby and reduce operations
    - Create node_state_table for latest node states
    - Implement create_pathway_pipeline() function
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  
  - [ ]* 5.2 Write property test for supply and demand aggregation
    - **Property 3: Supply and demand aggregation**
    - **Validates: Requirements 2.4**
  
  - [ ]* 5.3 Write integration test for simulator to Pathway data flow
    - Verify data from simulator flows correctly into Pathway tables
    - _Requirements: 2.1, 2.3_

- [ ] 6. Implement RAG-based explanation engine
  - [x] 6.1 Create rag_engine.py with RAGEngine class
    - Implement __init__ to load rules.txt and initialize Pathway LLM xPack
    - Create vector store from rules document
    - Implement explain_decision() method with retrieval and LLM generation
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ]* 6.2 Write property test for explanation generation
    - **Property 6: Explanation generation**
    - **Validates: Requirements 4.3**
  
  - [ ]* 6.3 Write property test for explanation references rules
    - **Property 7: Explanation references rules**
    - **Validates: Requirements 4.4**
  
  - [ ]* 6.4 Write unit test for RAG error handling
    - Test LLM API failure with retry logic and fallback to template
    - _Requirements: 4.3_

- [ ] 7. Implement decision output formatting
  - [ ] 7.1 Add decision output formatting in pathway_pipeline.py
    - Format DistributionDecision with all required fields
    - Add timestamp to each decision
    - _Requirements: 5.1, 5.2, 5.3, 5.5_
  
  - [ ]* 7.2 Write property test for decision output completeness
    - **Property 8: Decision output completeness**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.5**

- [ ] 8. Checkpoint - Ensure all core components work together
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 9. Implement Streamlit dashboard
  - [x] 9.1 Create dashboard.py with basic layout
    - Set up Streamlit page configuration
    - Create placeholder containers for all dashboard sections
    - Implement main dashboard structure with title and sections
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  
  - [ ] 9.2 Implement real-time data visualization components
    - Create supply vs demand line graph with Plotly (60-second rolling window)
    - Implement current grid status display with total supply/demand/balance
    - Create active nodes list with status indicators
    - Create disconnected nodes list
    - _Requirements: 6.1, 6.2, 6.3_
  
  - [ ] 9.3 Implement emergency mode alert banner
    - Add conditional emergency alert display at top of dashboard
    - Show "🚨 Emergency Mode Activated: Supplying hospital only" message
    - _Requirements: 6.4, 7.4_
  
  - [ ] 9.4 Implement AI explanation log display
    - Create scrolling log container for explanations
    - Format and display latest explanations with timestamps
    - _Requirements: 6.5_
  
  - [ ] 9.5 Implement dashboard update mechanism
    - Create update loop that polls Pathway output every 1 second
    - Use st.empty() containers for real-time updates without page refresh
    - _Requirements: 6.6_
  
  - [ ]* 9.6 Write integration test for dashboard data flow
    - Verify dashboard receives and displays data from Pathway pipeline
    - _Requirements: 6.1, 6.2, 6.5_

- [ ] 10. Create main orchestrator and wire all components
  - [x] 10.1 Implement main.py
    - Initialize DataSimulator
    - Create Pathway pipeline with data stream
    - Initialize RAGEngine with rules.txt
    - Attach RAG explanation generation to Pathway output
    - Launch dashboard in separate thread
    - Start Pathway computation with pw.run()
    - _Requirements: 2.1, 2.5, 3.5, 4.1, 6.6_
  
  - [ ]* 10.2 Write end-to-end integration test
    - Test complete data flow from simulator through Pathway to dashboard
    - Verify all components communicate correctly
    - _Requirements: 1.1, 2.1, 3.5, 4.3, 5.1_

- [ ] 11. Add error handling and logging
  - [ ] 11.1 Implement error handling in all modules
    - Add try-catch blocks for data generation errors in simulator.py
    - Add error handling for Pathway processing failures
    - Add retry logic and fallback for RAG engine LLM failures
    - Add error handling for dashboard rendering failures
    - _Requirements: 2.5, 4.3_
  
  - [ ] 11.2 Add comprehensive logging
    - Add logging configuration in main.py
    - Add log statements for key events in all modules
    - Log errors with full context and stack traces
    - _Requirements: 2.5_
  
  - [ ]* 11.3 Write unit tests for error handling
    - Test error recovery in simulator, Pathway, RAG, and dashboard
    - _Requirements: 2.5, 4.3_

- [ ] 12. Complete documentation
  - [ ] 12.1 Write comprehensive README.md
    - Add problem statement and use case description
    - Document system architecture with component descriptions
    - Provide step-by-step installation instructions
    - Include commands to run the system
    - Add sample output screenshots or text
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_
  
  - [ ] 12.2 Add code documentation
    - Add docstrings to all classes and functions
    - Add inline comments for complex logic
    - _Requirements: 9.2_

- [ ] 13. Final checkpoint - System validation
  - Run complete test suite (unit tests and property tests)
  - Manually test dashboard for 10+ minutes of continuous operation
  - Verify all priority scenarios work correctly (surplus, shortage, emergency)
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties with minimum 100 iterations
- Unit tests validate specific examples, edge cases, and error conditions
- The implementation follows a bottom-up approach: data models → logic → streaming → AI → visualization → integration
