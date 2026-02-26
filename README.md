# 🌞 Bharat-Grid AI - Real-Time Decentralized Green Energy Orchestrator

## Problem Statement

Rural Indian communities face significant challenges in energy distribution, particularly in micro-grids powered by solar energy. These grids must:
- Handle variable solar energy supply based on weather conditions
- Prioritize critical infrastructure (hospitals) during shortages
- Make real-time decisions as conditions change
- Provide transparent explanations for distribution decisions

Bharat-Grid AI solves this by creating an intelligent, real-time energy orchestration system that automatically manages energy distribution based on priority rules while providing AI-powered explanations for every decision.

## System Architecture

### Components

1. **Data Simulator** (`simulator.py`) - Generates realistic streaming data for grid nodes
2. **Pathway Pipeline** (`pathway_pipeline.py`) - Real-time stream processing and distribution logic
3. **RAG Engine** (`rag_engine.py`) - AI-powered decision explanations using retrieval-augmented generation
4. **Dashboard** (`dashboard.py`) - Real-time Streamlit visualization interface
5. **Main Orchestrator** (`main.py`) - Coordinates all components

### Data Flow

```
Simulator → Pathway Engine → Distribution Logic → RAG Explanation → Dashboard
   (1 Hz)      (Streaming)      (Priority-based)    (AI-powered)    (Real-time)
```

## 🚀 Quick Start

**New to the project?** Check out [QUICKSTART.md](QUICKSTART.md) for a 3-minute setup guide!

**Want details?** See [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for architecture and design decisions.

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Setup Steps

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up environment variables:
```bash
cp .env.example .env
# Edit .env if needed
```

4. Test the system:
```bash
python test_system.py
```

This will verify all components are working correctly.

## How to Run

### Quick Start - Console Mode

The simplest way to see the system in action:

```bash
python run_console.py
```

This will:
- Start the data simulator
- Process energy distribution decisions every second
- Display results in your terminal
- Show AI explanations every 10 cycles

Press `Ctrl+C` to stop.

### Dashboard Mode (Recommended)

For the full visual experience with real-time graphs:

```bash
streamlit run run_dashboard.py
```

This will:
- Start the Streamlit web server
- Open your browser automatically to http://localhost:8501
- Display live graphs, node status, and AI explanations
- Update automatically every second

### Alternative: Demo Scenarios

See different grid situations in action:

```bash
python demo_scenarios.py
```

This interactive demo shows:
- Abundant energy (sunny day)
- Moderate shortage (cloudy day)
- Critical shortage (emergency mode)
- Partial allocations
- Recovery scenarios

### Alternative: Using main.py

You can also use the main orchestrator:

```bash
# Console mode
python main.py

# Dashboard mode
python main.py --dashboard
```

## Sample Output

```
=== Bharat-Grid AI - Cycle 1 ===
Timestamp: 2024-02-26 10:30:01
Total Supply: 45.2 kW | Total Demand: 52.8 kW

⚡ ALLOCATION DECISIONS:
✓ HOSPITAL_1: 25.0 kW (CRITICAL)
✓ PUMP_1: 12.0 kW (MEDIUM)
✓ PUMP_2: 8.2 kW (MEDIUM)
✗ HOME_1: DISCONNECTED (LOW)
✗ HOME_2: DISCONNECTED (LOW)
✗ HOME_3: DISCONNECTED (LOW)

🤖 AI EXPLANATION:
According to Rule 5 (Shortage Handling), during energy shortages we disconnect 
lowest priority nodes first. The current supply of 45.2 kW is insufficient to 
meet total demand of 52.8 kW. Following Rule 1 (Hospital Priority), HOSPITAL_1 
receives full power. Rule 2 (Pump Priority) ensures pumps are served next. 
Rule 3 (Home Priority) means residential homes are disconnected to maintain 
critical infrastructure operation.
```

## Features

✅ Real-time data streaming (1 Hz)
✅ Priority-based energy distribution
✅ Emergency mode for critical shortages
✅ AI-powered decision explanations
✅ Live dashboard visualization
✅ Continuous operation without restarts

## System Requirements

- **Nodes**: 1 hospital, 2 pumps, 3 homes, 2 solar sources
- **Update Frequency**: 1 second
- **Processing**: Real-time streaming with Pathway
- **AI**: RAG-based explanations using LLM

## License

MIT License - Feel free to use and modify for your projects.

## Contributing

This is a hackathon prototype. Contributions welcome!
