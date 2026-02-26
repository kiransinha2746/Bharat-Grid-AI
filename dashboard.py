# Bharat-Grid AI - Dashboard Module
# Real-time Streamlit visualization interface

import streamlit as st
import plotly.graph_objects as go
from collections import deque
from datetime import datetime
from typing import List, Deque
from simulator import DistributionDecision, NodeAllocation
import time


class DashboardState:
    """Maintains dashboard state across updates"""
    
    def __init__(self, history_size: int = 60):
        """
        Initialize dashboard state.
        
        Args:
            history_size: Number of data points to keep in history (default 60 seconds)
        """
        self.supply_history: Deque[float] = deque(maxlen=history_size)
        self.demand_history: Deque[float] = deque(maxlen=history_size)
        self.timestamp_history: Deque[str] = deque(maxlen=history_size)
        self.latest_decision: DistributionDecision = None
        self.explanation_log: Deque[str] = deque(maxlen=10)


def setup_page():
    """Configure Streamlit page settings"""
    st.set_page_config(
        page_title="Bharat-Grid AI",
        page_icon="🌞",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Custom CSS for better styling
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #FF6B35;
            text-align: center;
            margin-bottom: 1rem;
        }
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
        }
        .emergency-alert {
            background-color: #ff4444;
            color: white;
            padding: 1rem;
            border-radius: 0.5rem;
            text-align: center;
            font-size: 1.2rem;
            font-weight: bold;
            margin-bottom: 1rem;
        }
        .node-connected {
            color: #28a745;
            font-weight: bold;
        }
        .node-disconnected {
            color: #dc3545;
            font-weight: bold;
        }
        </style>
    """, unsafe_allow_html=True)


def render_header():
    """Render dashboard header"""
    st.markdown('<div class="main-header">🌞 Bharat-Grid AI - Real-Time Energy Orchestrator</div>', 
                unsafe_allow_html=True)
    st.markdown("---")


def render_emergency_alert(emergency_mode: bool):
    """Render emergency mode alert banner"""
    if emergency_mode:
        st.markdown(
            '<div class="emergency-alert">🚨 EMERGENCY MODE ACTIVATED: Supplying hospital only</div>',
            unsafe_allow_html=True
        )


def render_supply_demand_graph(state: DashboardState):
    """Render live supply vs demand graph"""
    st.subheader("📊 Supply vs Demand (Live)")
    
    if len(state.supply_history) > 0:
        fig = go.Figure()
        
        # Supply line
        fig.add_trace(go.Scatter(
            x=list(state.timestamp_history),
            y=list(state.supply_history),
            mode='lines+markers',
            name='Supply',
            line=dict(color='#28a745', width=3),
            marker=dict(size=6)
        ))
        
        # Demand line
        fig.add_trace(go.Scatter(
            x=list(state.timestamp_history),
            y=list(state.demand_history),
            mode='lines+markers',
            name='Demand',
            line=dict(color='#dc3545', width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Energy (kW)",
            hovermode='x unified',
            height=400,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Waiting for data...")


def render_grid_status(decision: DistributionDecision):
    """Render current grid status metrics"""
    st.subheader("⚡ Current Grid Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Supply", f"{decision.total_supply:.1f} kW", 
                 delta=None)
    
    with col2:
        st.metric("Total Demand", f"{decision.total_demand:.1f} kW",
                 delta=None)
    
    with col3:
        balance = decision.total_supply - decision.total_demand
        st.metric("Balance", f"{balance:.1f} kW",
                 delta=f"{balance:.1f} kW",
                 delta_color="normal" if balance >= 0 else "inverse")


def render_node_status(decision: DistributionDecision):
    """Render active and disconnected nodes"""
    st.subheader("🔌 Node Status")
    
    col1, col2 = st.columns(2)
    
    connected = [a for a in decision.allocations if a.is_connected]
    disconnected = [a for a in decision.allocations if not a.is_connected]
    
    with col1:
        st.markdown("**Active Nodes**")
        if connected:
            for alloc in connected:
                percentage = (alloc.allocated_kw / alloc.requested_kw * 100) if alloc.requested_kw > 0 else 0
                priority_name = alloc.priority.name if alloc.priority else "N/A"
                st.markdown(
                    f'<span class="node-connected">✓ {alloc.node_id}</span>: '
                    f'{alloc.allocated_kw:.1f}/{alloc.requested_kw:.1f} kW '
                    f'({percentage:.0f}%) [{priority_name}]',
                    unsafe_allow_html=True
                )
        else:
            st.info("No active nodes")
    
    with col2:
        st.markdown("**Disconnected Nodes**")
        if disconnected:
            for alloc in disconnected:
                priority_name = alloc.priority.name if alloc.priority else "N/A"
                st.markdown(
                    f'<span class="node-disconnected">✗ {alloc.node_id}</span>: '
                    f'{alloc.requested_kw:.1f} kW requested [{priority_name}]',
                    unsafe_allow_html=True
                )
        else:
            st.success("All nodes connected")


def render_explanation_log(state: DashboardState):
    """Render AI explanation log"""
    st.subheader("🤖 AI Decision Log")
    
    if state.latest_decision and state.latest_decision.explanation:
        with st.expander("Latest Explanation", expanded=True):
            st.text(state.latest_decision.explanation)
    else:
        st.info("Waiting for decision explanations...")


def render_dashboard(state: DashboardState):
    """
    Main dashboard rendering function.
    
    Args:
        state: Dashboard state object containing history and latest decision
    """
    setup_page()
    render_header()
    
    if state.latest_decision:
        render_emergency_alert(state.latest_decision.emergency_mode)
        render_supply_demand_graph(state)
        st.markdown("---")
        render_grid_status(state.latest_decision)
        st.markdown("---")
        render_node_status(state.latest_decision)
        st.markdown("---")
        render_explanation_log(state)
    else:
        st.info("🔄 Initializing system... Waiting for first data cycle.")


# For standalone testing
if __name__ == "__main__":
    st.write("Dashboard module - Run via main.py")

