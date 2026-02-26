"""
Demo Scenarios - Shows different grid situations
Useful for presentations and testing
"""

from simulator import NodeData, NodeType
from pathway_pipeline import compute_distribution
from rag_engine import RAGEngine


def create_node(node_id, node_type, supply=0, demand=0):
    """Helper to create test nodes"""
    return NodeData(
        node_id=node_id,
        node_type=node_type,
        supply_kw=supply,
        demand_kw=demand,
        battery_level=50.0,
        weather="sunny",
        timestamp=0
    )


def print_scenario(title, decision):
    """Print scenario results"""
    print("\n" + "="*70)
    print(f"📋 SCENARIO: {title}")
    print("="*70)
    print(f"Supply: {decision.total_supply:.1f} kW | Demand: {decision.total_demand:.1f} kW")
    
    if decision.emergency_mode:
        print("\n🚨 EMERGENCY MODE ACTIVE")
    
    connected = [a for a in decision.allocations if a.is_connected]
    disconnected = [a for a in decision.allocations if not a.is_connected]
    
    print(f"\n✓ CONNECTED ({len(connected)}):")
    for alloc in connected:
        pct = (alloc.allocated_kw / alloc.requested_kw * 100) if alloc.requested_kw > 0 else 0
        print(f"  {alloc.node_id:12s}: {alloc.allocated_kw:5.1f} / {alloc.requested_kw:5.1f} kW ({pct:3.0f}%)")
    
    if disconnected:
        print(f"\n✗ DISCONNECTED ({len(disconnected)}):")
        for alloc in disconnected:
            print(f"  {alloc.node_id:12s}: {alloc.requested_kw:5.1f} kW requested")


def scenario_1_surplus():
    """Scenario 1: Abundant solar energy - everyone gets power"""
    print("\n" + "#"*70)
    print("# SCENARIO 1: Sunny Day - Abundant Energy")
    print("#"*70)
    
    nodes = [
        create_node("HOSPITAL_1", NodeType.HOSPITAL, demand=25),
        create_node("PUMP_1", NodeType.PUMP, demand=10),
        create_node("PUMP_2", NodeType.PUMP, demand=12),
        create_node("HOME_1", NodeType.HOME, demand=5),
        create_node("HOME_2", NodeType.HOME, demand=4),
        create_node("HOME_3", NodeType.HOME, demand=6),
    ]
    
    supply = 70  # Plenty of solar
    demand = sum(n.demand_kw for n in nodes)
    
    decision = compute_distribution(supply, demand, nodes)
    print_scenario("Sunny Day - All Nodes Powered", decision)
    
    print("\n💡 Key Point: When supply exceeds demand, everyone gets full power!")


def scenario_2_shortage():
    """Scenario 2: Cloudy day - homes disconnected"""
    print("\n" + "#"*70)
    print("# SCENARIO 2: Cloudy Day - Moderate Shortage")
    print("#"*70)
    
    nodes = [
        create_node("HOSPITAL_1", NodeType.HOSPITAL, demand=25),
        create_node("PUMP_1", NodeType.PUMP, demand=10),
        create_node("PUMP_2", NodeType.PUMP, demand=12),
        create_node("HOME_1", NodeType.HOME, demand=5),
        create_node("HOME_2", NodeType.HOME, demand=4),
        create_node("HOME_3", NodeType.HOME, demand=6),
    ]
    
    supply = 50  # Reduced solar due to clouds
    demand = sum(n.demand_kw for n in nodes)
    
    decision = compute_distribution(supply, demand, nodes)
    print_scenario("Cloudy Day - Priority Allocation", decision)
    
    print("\n💡 Key Point: Hospital and pumps get power, homes are disconnected first!")


def scenario_3_emergency():
    """Scenario 3: Critical shortage - emergency mode"""
    print("\n" + "#"*70)
    print("# SCENARIO 3: Critical Shortage - Emergency Mode")
    print("#"*70)
    
    nodes = [
        create_node("HOSPITAL_1", NodeType.HOSPITAL, demand=30),
        create_node("PUMP_1", NodeType.PUMP, demand=10),
        create_node("PUMP_2", NodeType.PUMP, demand=12),
        create_node("HOME_1", NodeType.HOME, demand=5),
        create_node("HOME_2", NodeType.HOME, demand=4),
        create_node("HOME_3", NodeType.HOME, demand=6),
    ]
    
    supply = 20  # Very low solar (heavy clouds or evening)
    demand = sum(n.demand_kw for n in nodes)
    
    decision = compute_distribution(supply, demand, nodes)
    print_scenario("Critical Shortage - Hospital Only", decision)
    
    print("\n💡 Key Point: When hospital demand exceeds supply, ONLY hospital gets power!")


def scenario_4_partial_allocation():
    """Scenario 4: Partial allocation to pumps"""
    print("\n" + "#"*70)
    print("# SCENARIO 4: Tight Supply - Partial Allocations")
    print("#"*70)
    
    nodes = [
        create_node("HOSPITAL_1", NodeType.HOSPITAL, demand=25),
        create_node("PUMP_1", NodeType.PUMP, demand=10),
        create_node("PUMP_2", NodeType.PUMP, demand=12),
        create_node("HOME_1", NodeType.HOME, demand=5),
        create_node("HOME_2", NodeType.HOME, demand=4),
        create_node("HOME_3", NodeType.HOME, demand=6),
    ]
    
    supply = 40  # Just enough for hospital and partial pumps
    demand = sum(n.demand_kw for n in nodes)
    
    decision = compute_distribution(supply, demand, nodes)
    print_scenario("Tight Supply - Partial Pump Power", decision)
    
    print("\n💡 Key Point: Pumps can receive partial power when supply is limited!")


def scenario_5_recovery():
    """Scenario 5: Recovery from emergency"""
    print("\n" + "#"*70)
    print("# SCENARIO 5: Recovery - Supply Increases")
    print("#"*70)
    
    nodes = [
        create_node("HOSPITAL_1", NodeType.HOSPITAL, demand=25),
        create_node("PUMP_1", NodeType.PUMP, demand=10),
        create_node("PUMP_2", NodeType.PUMP, demand=12),
        create_node("HOME_1", NodeType.HOME, demand=5),
        create_node("HOME_2", NodeType.HOME, demand=4),
        create_node("HOME_3", NodeType.HOME, demand=6),
    ]
    
    supply = 48  # Supply increases as clouds clear
    demand = sum(n.demand_kw for n in nodes)
    
    decision = compute_distribution(supply, demand, nodes)
    print_scenario("Recovery - More Nodes Online", decision)
    
    print("\n💡 Key Point: As supply increases, more nodes come back online!")


def main():
    """Run all demo scenarios"""
    print("\n" + "="*70)
    print("🌞 Bharat-Grid AI - Demo Scenarios")
    print("="*70)
    print("\nThis demo shows 5 different grid situations:")
    print("1. Abundant energy (sunny day)")
    print("2. Moderate shortage (cloudy day)")
    print("3. Critical shortage (emergency mode)")
    print("4. Partial allocations (tight supply)")
    print("5. Recovery (supply increases)")
    print("\nPress Enter to continue through each scenario...")
    input()
    
    # Run scenarios
    scenario_1_surplus()
    input("\nPress Enter for next scenario...")
    
    scenario_2_shortage()
    input("\nPress Enter for next scenario...")
    
    scenario_3_emergency()
    input("\nPress Enter for next scenario...")
    
    scenario_4_partial_allocation()
    input("\nPress Enter for next scenario...")
    
    scenario_5_recovery()
    
    # Show AI explanation for last scenario
    print("\n" + "="*70)
    print("🤖 AI EXPLANATION (for last scenario):")
    print("="*70)
    
    rag = RAGEngine("rules.txt")
    nodes = [
        create_node("HOSPITAL_1", NodeType.HOSPITAL, demand=25),
        create_node("PUMP_1", NodeType.PUMP, demand=10),
        create_node("PUMP_2", NodeType.PUMP, demand=12),
        create_node("HOME_1", NodeType.HOME, demand=5),
        create_node("HOME_2", NodeType.HOME, demand=4),
        create_node("HOME_3", NodeType.HOME, demand=6),
    ]
    supply = 48
    demand = sum(n.demand_kw for n in nodes)
    decision = compute_distribution(supply, demand, nodes)
    
    print(rag.explain_decision(decision))
    
    print("\n" + "="*70)
    print("✅ Demo Complete!")
    print("="*70)
    print("\nNext steps:")
    print("  • Run live simulation: python run_console.py")
    print("  • View dashboard: streamlit run run_dashboard.py")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
