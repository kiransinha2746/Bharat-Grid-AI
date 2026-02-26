# Bharat-Grid AI - RAG Engine Module
# AI-powered decision explanations using retrieval-augmented generation

import os
from typing import Optional
from simulator import DistributionDecision, Priority


class RAGEngine:
    """Generate human-readable explanations for distribution decisions"""
    
    def __init__(self, rules_path: str = "rules.txt"):
        """
        Initialize RAG engine.
        Loads rules document for context.
        
        Args:
            rules_path: Path to rules.txt file
        """
        self.rules_path = rules_path
        self.rules = self._load_rules()
    
    def _load_rules(self) -> str:
        """Load rules from rules.txt file"""
        try:
            with open(self.rules_path, 'r') as f:
                return f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Rules file not found: {self.rules_path}")
    
    def explain_decision(self, decision: DistributionDecision) -> str:
        """
        Generate explanation for distribution decision.
        
        Uses template-based approach with rule references for reliability.
        Can be enhanced with LLM integration for more sophisticated explanations.
        
        Args:
            decision: The distribution decision to explain
        
        Returns:
            Human-readable explanation string
        """
        explanation_parts = []
        
        # Header
        explanation_parts.append(f"=== Energy Distribution Decision ===")
        explanation_parts.append(f"Supply: {decision.total_supply:.1f} kW | Demand: {decision.total_demand:.1f} kW")
        explanation_parts.append(f"Balance: {decision.total_supply - decision.total_demand:.1f} kW")
        explanation_parts.append("")
        
        # Emergency mode alert
        if decision.emergency_mode:
            explanation_parts.append("🚨 EMERGENCY MODE ACTIVATED")
            explanation_parts.append("Hospital demand exceeds total supply!")
            explanation_parts.append("")
        
        # Allocation summary
        connected = [a for a in decision.allocations if a.is_connected]
        disconnected = [a for a in decision.allocations if not a.is_connected]
        
        if connected:
            explanation_parts.append("⚡ NODES RECEIVING POWER:")
            for alloc in connected:
                priority_name = alloc.priority.name if alloc.priority else "N/A"
                percentage = (alloc.allocated_kw / alloc.requested_kw * 100) if alloc.requested_kw > 0 else 0
                explanation_parts.append(
                    f"  ✓ {alloc.node_id}: {alloc.allocated_kw:.1f} kW / {alloc.requested_kw:.1f} kW "
                    f"({percentage:.0f}%) [{priority_name}]"
                )
            explanation_parts.append("")
        
        if disconnected:
            explanation_parts.append("❌ DISCONNECTED NODES:")
            for alloc in disconnected:
                priority_name = alloc.priority.name if alloc.priority else "N/A"
                explanation_parts.append(
                    f"  ✗ {alloc.node_id}: {alloc.requested_kw:.1f} kW requested [{priority_name}]"
                )
            explanation_parts.append("")
        
        # Reasoning with rule references
        explanation_parts.append("🤖 REASONING:")
        
        if decision.emergency_mode:
            explanation_parts.append(
                "According to Rule 1 (Hospital Priority), hospitals must always receive power "
                "as they provide critical medical services. Since total supply is insufficient "
                "to meet hospital demand, Emergency Mode is activated. All available power is "
                "allocated to hospitals, and all other nodes are disconnected per Rule 5 "
                "(Shortage Handling)."
            )
        elif decision.total_supply >= decision.total_demand:
            explanation_parts.append(
                "Total supply exceeds demand. Following Rule 4 (Diesel Avoidance), we maximize "
                "solar energy usage by distributing power to all nodes. All consumer nodes "
                "receive their full requested demand."
            )
        else:
            # Shortage but not emergency
            explanation_parts.append(
                "Supply is less than demand, triggering priority-based distribution. "
                "Following Rule 1 (Hospital Priority), hospitals receive full power first. "
            )
            
            # Check if pumps got power
            pump_allocations = [a for a in connected if "PUMP" in a.node_id]
            if pump_allocations:
                explanation_parts.append(
                    "Rule 2 (Pump Priority) ensures water pumps receive power after hospitals, "
                    "as they are essential for agriculture and drinking water. "
                )
            
            # Check if homes were disconnected
            home_disconnected = [a for a in disconnected if "HOME" in a.node_id]
            if home_disconnected:
                explanation_parts.append(
                    "Rule 3 (Home Priority) and Rule 5 (Shortage Handling) require disconnecting "
                    "lowest priority nodes first. Residential homes are disconnected to maintain "
                    "power to critical infrastructure."
                )
        
        return "\n".join(explanation_parts)

