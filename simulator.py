# Bharat-Grid AI - Data Simulator Module
# Generates realistic streaming data for grid nodes

from dataclasses import dataclass
from enum import Enum
from typing import Iterator, List, Tuple
import time
import random


class NodeType(Enum):
    """Types of nodes in the grid"""
    SOLAR = "solar"
    HOSPITAL = "hospital"
    PUMP = "pump"
    HOME = "home"


class Priority(Enum):
    """Priority levels for energy distribution"""
    CRITICAL = 1  # Hospital
    MEDIUM = 2    # Pump
    LOW = 3       # Home


@dataclass
class NodeData:
    """Raw sensor data from a grid node"""
    node_id: str
    node_type: NodeType
    supply_kw: float
    demand_kw: float
    battery_level: float
    weather: str
    timestamp: int


@dataclass
class NodeAllocation:
    """Energy allocation for a single node"""
    node_id: str
    node_type: NodeType
    priority: Priority
    requested_kw: float
    allocated_kw: float
    is_connected: bool


@dataclass
class DistributionDecision:
    """Complete distribution decision for one cycle"""
    timestamp: int
    total_supply: float
    total_demand: float
    allocations: List[NodeAllocation]
    emergency_mode: bool
    explanation: str = ""


@dataclass
class GridState:
    """Complete grid state at a point in time"""
    timestamp: int
    nodes: List[NodeData]
    decision: DistributionDecision


# Priority mapping for node types
PRIORITY_MAP = {
    NodeType.HOSPITAL: Priority.CRITICAL,
    NodeType.PUMP: Priority.MEDIUM,
    NodeType.HOME: Priority.LOW,
    NodeType.SOLAR: None  # Producers have no priority
}



class DataSimulator:
    """Generates realistic streaming data for all grid nodes"""
    
    def __init__(self):
        """Initialize simulator with node configuration"""
        self.nodes = {
            # Solar sources
            "SOLAR_1": NodeType.SOLAR,
            "SOLAR_2": NodeType.SOLAR,
            # Hospital (critical)
            "HOSPITAL_1": NodeType.HOSPITAL,
            # Pumps (medium priority)
            "PUMP_1": NodeType.PUMP,
            "PUMP_2": NodeType.PUMP,
            # Homes (low priority)
            "HOME_1": NodeType.HOME,
            "HOME_2": NodeType.HOME,
            "HOME_3": NodeType.HOME,
        }
        
        # Battery levels for each node (simulated state)
        self.battery_levels = {node_id: 50.0 for node_id in self.nodes.keys()}
    
    def _generate_weather(self) -> str:
        """Generate weather condition (70% sunny, 30% cloudy)"""
        return "sunny" if random.random() < 0.7 else "cloudy"
    
    def _generate_solar_supply(self, weather: str) -> float:
        """Generate solar supply based on weather"""
        if weather == "sunny":
            return random.uniform(15.0, 25.0)
        else:  # cloudy
            return random.uniform(5.0, 10.0)
    
    def _generate_hospital_demand(self) -> float:
        """Generate hospital demand (constant high demand)"""
        return random.uniform(20.0, 30.0)
    
    def _generate_pump_demand(self) -> float:
        """Generate pump demand"""
        return random.uniform(8.0, 15.0)
    
    def _generate_home_demand(self) -> float:
        """Generate home demand"""
        return random.uniform(3.0, 7.0)
    
    def _update_battery(self, node_id: str, supply: float, demand: float) -> float:
        """Update battery level based on supply/demand balance"""
        # Simplified battery simulation
        balance = supply - demand
        self.battery_levels[node_id] += balance * 0.1  # 10% charge/discharge rate
        
        # Clamp to valid range
        self.battery_levels[node_id] = max(0.0, min(100.0, self.battery_levels[node_id]))
        
        return self.battery_levels[node_id]
    
    def generate_node_data(self) -> Iterator[List[NodeData]]:
        """
        Infinite generator yielding node data every 1 second.
        Returns data for all 8 nodes in each iteration.
        """
        while True:
            timestamp = int(time.time())
            weather = self._generate_weather()
            batch = []
            
            for node_id, node_type in self.nodes.items():
                if node_type == NodeType.SOLAR:
                    supply = self._generate_solar_supply(weather)
                    demand = 0.0
                elif node_type == NodeType.HOSPITAL:
                    supply = 0.0
                    demand = self._generate_hospital_demand()
                elif node_type == NodeType.PUMP:
                    supply = 0.0
                    demand = self._generate_pump_demand()
                elif node_type == NodeType.HOME:
                    supply = 0.0
                    demand = self._generate_home_demand()
                
                battery = self._update_battery(node_id, supply, demand)
                
                node_data = NodeData(
                    node_id=node_id,
                    node_type=node_type,
                    supply_kw=supply,
                    demand_kw=demand,
                    battery_level=battery,
                    weather=weather,
                    timestamp=timestamp
                )
                batch.append(node_data)
            
            yield batch
            time.sleep(1)  # Generate data every 1 second
