"""
Bharat-Grid AI - Console Mode
Simple script to run the system in console/terminal mode
"""

from datetime import datetime
from simulator import DataSimulator
from pathway_pipeline import compute_distribution
from rag_engine import RAGEngine


def print_decision(decision, cycle_num):
    """Print decision to console"""
    print(f"\n{'='*70}")
    print(f"🌞 Cycle {cycle_num} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")
    print(f"Supply: {decision.total_supply:.1f} kW | Demand: {decision.total_demand:.1f} kW | "
          f"Balance: {decision.total_supply - decision.total_demand:.1f} kW")
    
    if decision.emergency_mode:
        print("\n🚨 EMERGENCY MODE ACTIVE 🚨")
    
    connected = [a for a in decision.allocations if a.is_connected]
    disconnected = [a for a in decision.allocations if not a.is_connected]
    
    print(f"\n⚡ CONNECTED NODES ({len(connected)}):")
    for alloc in connected:
        percentage = (alloc.allocated_kw / alloc.requested_kw * 100) if alloc.requested_kw > 0 else 0
        priority = alloc.priority.name if alloc.priority else "N/A"
        print(f"  ✓ {alloc.node_id:12s}: {alloc.allocated_kw:5.1f} kW / {alloc.requested_kw:5.1f} kW "
              f"({percentage:3.0f}%) [{priority}]")
    
    if disconnected:
        print(f"\n❌ DISCONNECTED NODES ({len(disconnected)}):")
        for alloc in disconnected:
            priority = alloc.priority.name if alloc.priority else "N/A"
            print(f"  ✗ {alloc.node_id:12s}: {alloc.requested_kw:5.1f} kW requested [{priority}]")


def main():
    """Main console application"""
    print("\n" + "="*70)
    print("🌞 Bharat-Grid AI - Real-Time Energy Orchestrator")
    print("="*70)
    print("\nInitializing system...")
    
    # Initialize components
    simulator = DataSimulator()
    rag_engine = RAGEngine("rules.txt")
    
    print("✓ Simulator initialized (8 nodes: 2 solar, 1 hospital, 2 pumps, 3 homes)")
    print("✓ RAG Engine initialized")
    print("✓ Distribution logic ready")
    print("\nStarting real-time simulation (1 Hz)...")
    print("Press Ctrl+C to stop\n")
    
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
            print_decision(decision, cycle_num)
            
            # Print full explanation every 10 cycles
            if cycle_num % 10 == 0:
                print("\n" + "-"*70)
                print("🤖 AI EXPLANATION:")
                print("-"*70)
                print(decision.explanation)
            
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("🛑 Simulation stopped by user")
        print(f"Total cycles completed: {cycle_num}")
        print(f"Total runtime: ~{cycle_num} seconds")
        print("="*70 + "\n")


if __name__ == "__main__":
    main()
