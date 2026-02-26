# Bharat-Grid AI - Main Orchestrator
# Coordinates all components and manages system lifecycle

import sys
import time
import subprocess
from datetime import datetime
from simulator import DataSimulator, NodeData
from pathway_pipeline import compute_distribution
from rag_engine import RAGEngine
from dashboard import DashboardState
import streamlit as st


def print_decision_to_console(decision, cycle_num):
    """Print decision to console for monitoring"""
    print(f"\n{'='*60}")
    print(f"Cycle {cycle_num} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    print(f"Supply: {decision.total_supply:.1f} kW | Demand: {decision.total_demand:.1f} kW")
    
    if decision.emergency_mode:
        print("🚨 EMERGENCY MODE ACTIVE")
    
    connected = [a for a in decision.allocations if a.is_connected]
    disconnected = [a for a in decision.allocations if not a.is_connected]
    
    print(f"\n✓ Connected: {len(connected)} nodes")
    for alloc in connected:
        print(f"  {alloc.node_id}: {alloc.allocated_kw:.1f} kW")
    
    if disconnected:
        print(f"\n✗ Disconnected: {len(disconnected)} nodes")
        for alloc in disconnected:
            print(f"  {alloc.node_id}")


def run_simulation_loop():
    """
    Main simulation loop - runs in console mode.
    Generates data, computes distribution, and displays results.
    """
    print("🌞 Bharat-Grid AI - Starting Simulation")
    print("="*60)
    
    # Initialize components
    simulator = DataSimulator()
    rag_engine = RAGEngine("rules.txt")
    
    print("✓ Simulator initialized")
    print("✓ RAG Engine initialized")
    print("✓ Starting data generation...\n")
    
    cycle_num = 0
    
    try:
        for node_batch in simulator.generate_node_data():
            cycle_num += 1
            
            # Calculate totals
            total_supply = sum(n.supply_kw for n in node_batch)
            total_demand = sum(n.demand_kw for n in node_batch)
            
            # Get consumer nodes only
            consumers = [n for n in node_batch if n.demand_kw > 0]
            
            # Compute distribution
            decision = compute_distribution(total_supply, total_demand, consumers)
            
            # Generate explanation
            decision.explanation = rag_engine.explain_decision(decision)
            
            # Print to console
            print_decision_to_console(decision, cycle_num)
            
            # Print explanation every 5 cycles to avoid clutter
            if cycle_num % 5 == 0:
                print("\n" + "="*60)
                print("AI EXPLANATION:")
                print("="*60)
                print(decision.explanation)
            
            # Continue loop (1 second delay is in simulator)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Simulation stopped by user")
        print(f"Total cycles completed: {cycle_num}")


def run_with_dashboard():
    """
    Run simulation with Streamlit dashboard.
    This function is called by Streamlit.
    """
    # Initialize components
    if 'simulator' not in st.session_state:
        st.session_state.simulator = DataSimulator()
        st.session_state.rag_engine = RAGEngine("rules.txt")
        st.session_state.dashboard_state = DashboardState()
        st.session_state.cycle_num = 0
        st.session_state.data_generator = st.session_state.simulator.generate_node_data()
    
    # Get next batch of data
    try:
        node_batch = next(st.session_state.data_generator)
        st.session_state.cycle_num += 1
        
        # Calculate totals
        total_supply = sum(n.supply_kw for n in node_batch)
        total_demand = sum(n.demand_kw for n in node_batch)
        
        # Get consumer nodes only
        consumers = [n for n in node_batch if n.demand_kw > 0]
        
        # Compute distribution
        decision = compute_distribution(total_supply, total_demand, consumers)
        
        # Generate explanation
        decision.explanation = st.session_state.rag_engine.explain_decision(decision)
        
        # Update dashboard state
        state = st.session_state.dashboard_state
        state.supply_history.append(total_supply)
        state.demand_history.append(total_demand)
        state.timestamp_history.append(datetime.now().strftime('%H:%M:%S'))
        state.latest_decision = decision
        
        # Render dashboard
        from dashboard import render_dashboard
        render_dashboard(state)
        
        # Auto-refresh every 1 second
        time.sleep(1)
        st.rerun()
        
    except StopIteration:
        st.error("Data generation stopped")


def main():
    """Main entry point"""
    if len(sys.argv) > 1 and sys.argv[1] == "--dashboard":
        # Run with Streamlit dashboard
        print("Starting Streamlit dashboard...")
        print("Dashboard will open in your browser at http://localhost:8501")
        subprocess.run([
            "streamlit", "run", __file__, 
            "--server.headless", "true",
            "--server.runOnSave", "false"
        ])
    elif len(sys.argv) > 1 and sys.argv[1] == "--streamlit-mode":
        # This is called by Streamlit itself
        run_with_dashboard()
    else:
        # Run console mode
        print("\n" + "="*60)
        print("Bharat-Grid AI - Console Mode")
        print("="*60)
        print("\nRunning simulation in console mode...")
        print("Press Ctrl+C to stop\n")
        print("To run with dashboard, use: python main.py --dashboard")
        print("="*60 + "\n")
        
        run_simulation_loop()


if __name__ == "__main__":
    # Check if running under Streamlit
    try:
        import streamlit as st
        if hasattr(st, 'runtime') and st.runtime.exists():
            run_with_dashboard()
        else:
            main()
    except:
        main()

