"""
Bharat-Grid AI - Dashboard Launcher
Simple script to run the system with Streamlit dashboard
"""

import time
from datetime import datetime
from simulator import DataSimulator
from pathway_pipeline import compute_distribution
from rag_engine import RAGEngine
from dashboard import DashboardState, render_dashboard
import streamlit as st


def main():
    """Main dashboard application"""
    
    # Initialize components (only once)
    if 'initialized' not in st.session_state:
        st.session_state.simulator = DataSimulator()
        st.session_state.rag_engine = RAGEngine("rules.txt")
        st.session_state.dashboard_state = DashboardState()
        st.session_state.cycle_num = 0
        st.session_state.data_generator = st.session_state.simulator.generate_node_data()
        st.session_state.initialized = True
    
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
        render_dashboard(state)
        
        # Auto-refresh every 1 second
        time.sleep(1)
        st.rerun()
        
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.stop()


if __name__ == "__main__":
    main()
