# Bharat-Grid AI - Pathway Pipeline Module
# Real-time stream processing and distribution logic

from typing import List, Tuple
from simulator import NodeData, NodeAllocation, DistributionDecision, NodeType, Priority, PRIORITY_MAP


def compute_distribution(
    supply: float, 
    demand: float, 
    nodes: List[NodeData]
) -> DistributionDecision:
    """
    Computes energy allocation based on priority rules.
    
    Algorithm:
    1. If supply >= demand: allocate full demand to all nodes
    2. If supply < demand:
        a. Check if hospital demand can be met
        b. If not: Emergency Mode (hospital only)
        c. If yes: Allocate to hospital, then pumps, then homes until supply exhausted
    
    Args:
        supply: Total available supply in kW
        demand: Total demand from all consumers in kW
        nodes: List of all node data
    
    Returns:
        DistributionDecision with allocated nodes and disconnected nodes
    """
    timestamp = nodes[0].timestamp if nodes else 0
    
    # Separate consumers by priority
    hospitals = [n for n in nodes if n.node_type == NodeType.HOSPITAL]
    pumps = [n for n in nodes if n.node_type == NodeType.PUMP]
    homes = [n for n in nodes if n.node_type == NodeType.HOME]
    
    allocations = []
    remaining_supply = supply
    emergency_mode = False
    
    # Calculate total hospital demand
    hospital_demand = sum(h.demand_kw for h in hospitals)
    
    # Case 1: Supply >= Demand - Allocate to all
    if supply >= demand:
        for node in hospitals + pumps + homes:
            priority = PRIORITY_MAP.get(node.node_type)
            allocations.append(NodeAllocation(
                node_id=node.node_id,
                node_type=node.node_type,
                priority=priority,
                requested_kw=node.demand_kw,
                allocated_kw=node.demand_kw,
                is_connected=True
            ))
            remaining_supply -= node.demand_kw
    
    # Case 2: Supply < Demand - Priority-based allocation
    else:
        # Check if hospital demand can be met
        if supply < hospital_demand:
            # Emergency Mode: Only hospitals, allocate all available supply
            emergency_mode = True
            for hospital in hospitals:
                # Distribute available supply proportionally among hospitals
                if hospital_demand > 0:
                    allocation = (hospital.demand_kw / hospital_demand) * supply
                else:
                    allocation = 0
                
                allocations.append(NodeAllocation(
                    node_id=hospital.node_id,
                    node_type=hospital.node_type,
                    priority=Priority.CRITICAL,
                    requested_kw=hospital.demand_kw,
                    allocated_kw=allocation,
                    is_connected=True
                ))
            
            # Disconnect all pumps and homes
            for node in pumps + homes:
                priority = PRIORITY_MAP.get(node.node_type)
                allocations.append(NodeAllocation(
                    node_id=node.node_id,
                    node_type=node.node_type,
                    priority=priority,
                    requested_kw=node.demand_kw,
                    allocated_kw=0.0,
                    is_connected=False
                ))
            
            remaining_supply = 0
        
        else:
            # Normal priority allocation: Hospital -> Pump -> Home
            
            # Allocate to hospitals first (full demand)
            for hospital in hospitals:
                allocations.append(NodeAllocation(
                    node_id=hospital.node_id,
                    node_type=hospital.node_type,
                    priority=Priority.CRITICAL,
                    requested_kw=hospital.demand_kw,
                    allocated_kw=hospital.demand_kw,
                    is_connected=True
                ))
                remaining_supply -= hospital.demand_kw
            
            # Allocate to pumps (as much as possible)
            for pump in pumps:
                if remaining_supply >= pump.demand_kw:
                    # Full allocation
                    allocated = pump.demand_kw
                    is_connected = True
                elif remaining_supply > 0:
                    # Partial allocation
                    allocated = remaining_supply
                    is_connected = True
                else:
                    # No allocation
                    allocated = 0.0
                    is_connected = False
                
                allocations.append(NodeAllocation(
                    node_id=pump.node_id,
                    node_type=pump.node_type,
                    priority=Priority.MEDIUM,
                    requested_kw=pump.demand_kw,
                    allocated_kw=allocated,
                    is_connected=is_connected
                ))
                remaining_supply -= allocated
                remaining_supply = max(0, remaining_supply)
            
            # Allocate to homes (as much as possible)
            for home in homes:
                if remaining_supply >= home.demand_kw:
                    # Full allocation
                    allocated = home.demand_kw
                    is_connected = True
                elif remaining_supply > 0:
                    # Partial allocation
                    allocated = remaining_supply
                    is_connected = True
                else:
                    # No allocation
                    allocated = 0.0
                    is_connected = False
                
                allocations.append(NodeAllocation(
                    node_id=home.node_id,
                    node_type=home.node_type,
                    priority=Priority.LOW,
                    requested_kw=home.demand_kw,
                    allocated_kw=allocated,
                    is_connected=is_connected
                ))
                remaining_supply -= allocated
                remaining_supply = max(0, remaining_supply)
    
    return DistributionDecision(
        timestamp=timestamp,
        total_supply=supply,
        total_demand=demand,
        allocations=allocations,
        emergency_mode=emergency_mode,
        explanation=""  # Will be filled by RAG engine
    )

