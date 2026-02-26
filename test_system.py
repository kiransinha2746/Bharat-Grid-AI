"""
Quick test script to verify all components work
"""

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from simulator import DataSimulator, NodeType, Priority, NodeData
        print("  ✓ simulator module")
        
        from pathway_pipeline import compute_distribution
        print("  ✓ pathway_pipeline module")
        
        from rag_engine import RAGEngine
        print("  ✓ rag_engine module")
        
        from dashboard import DashboardState
        print("  ✓ dashboard module")
        
        return True
    except Exception as e:
        print(f"  ✗ Import failed: {e}")
        return False


def test_simulator():
    """Test data simulator"""
    print("\nTesting simulator...")
    try:
        from simulator import DataSimulator
        
        sim = DataSimulator()
        gen = sim.generate_node_data()
        batch = next(gen)
        
        assert len(batch) == 8, f"Expected 8 nodes, got {len(batch)}"
        assert sum(1 for n in batch if "SOLAR" in n.node_id) == 2, "Expected 2 solar nodes"
        assert sum(1 for n in batch if "HOSPITAL" in n.node_id) == 1, "Expected 1 hospital"
        assert sum(1 for n in batch if "PUMP" in n.node_id) == 2, "Expected 2 pumps"
        assert sum(1 for n in batch if "HOME" in n.node_id) == 3, "Expected 3 homes"
        
        print("  ✓ Simulator generates correct nodes")
        print(f"  ✓ Sample supply: {sum(n.supply_kw for n in batch):.1f} kW")
        print(f"  ✓ Sample demand: {sum(n.demand_kw for n in batch):.1f} kW")
        
        return True
    except Exception as e:
        print(f"  ✗ Simulator test failed: {e}")
        return False


def test_distribution():
    """Test distribution logic"""
    print("\nTesting distribution logic...")
    try:
        from simulator import DataSimulator, NodeType
        from pathway_pipeline import compute_distribution
        
        sim = DataSimulator()
        gen = sim.generate_node_data()
        batch = next(gen)
        
        total_supply = sum(n.supply_kw for n in batch)
        total_demand = sum(n.demand_kw for n in batch)
        consumers = [n for n in batch if n.demand_kw > 0]
        
        decision = compute_distribution(total_supply, total_demand, consumers)
        
        assert decision.total_supply == total_supply
        assert decision.total_demand == total_demand
        assert len(decision.allocations) > 0
        
        print("  ✓ Distribution logic works")
        print(f"  ✓ Emergency mode: {decision.emergency_mode}")
        print(f"  ✓ Allocations: {len(decision.allocations)}")
        
        return True
    except Exception as e:
        print(f"  ✗ Distribution test failed: {e}")
        return False


def test_rag():
    """Test RAG engine"""
    print("\nTesting RAG engine...")
    try:
        from simulator import DataSimulator
        from pathway_pipeline import compute_distribution
        from rag_engine import RAGEngine
        
        sim = DataSimulator()
        gen = sim.generate_node_data()
        batch = next(gen)
        
        total_supply = sum(n.supply_kw for n in batch)
        total_demand = sum(n.demand_kw for n in batch)
        consumers = [n for n in batch if n.demand_kw > 0]
        
        decision = compute_distribution(total_supply, total_demand, consumers)
        
        rag = RAGEngine("rules.txt")
        explanation = rag.explain_decision(decision)
        
        assert len(explanation) > 0, "Explanation should not be empty"
        assert "Rule" in explanation, "Explanation should reference rules"
        
        print("  ✓ RAG engine generates explanations")
        print(f"  ✓ Explanation length: {len(explanation)} characters")
        
        return True
    except Exception as e:
        print(f"  ✗ RAG test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("Bharat-Grid AI - System Test")
    print("="*60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Simulator", test_simulator()))
    results.append(("Distribution", test_distribution()))
    results.append(("RAG Engine", test_rag()))
    
    print("\n" + "="*60)
    print("Test Results:")
    print("="*60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name:20s}: {status}")
    
    all_passed = all(r[1] for r in results)
    
    print("="*60)
    if all_passed:
        print("✓ All tests passed! System is ready to run.")
        print("\nNext steps:")
        print("  - Console mode: python run_console.py")
        print("  - Dashboard:    streamlit run run_dashboard.py")
    else:
        print("✗ Some tests failed. Please check the errors above.")
    print("="*60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    exit(main())
