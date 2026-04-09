"""
Dungeon generation using Depth-First Search (DFS) algorithm.
Creates a connected graph of rooms using networkx and provides visualization.
"""

import random
import networkx as nx
import matplotlib.pyplot as plt
from typing import List, Dict, Optional


class Room:
    """Represents a single room in the dungeon."""
    
    def __init__(self, room_id: int, room_type: str):
        self.id = room_id
        self.type = room_type
        self.visited = False
        self.enemies = []
        self.loot = []
    
    def __repr__(self):
        return f"Room({self.id}, {self.type}, visited={self.visited})"


class Dungeon:
    """
    Dungeon generator using randomized DFS algorithm.
    Creates a connected graph of 8 rooms with different types.
    """
    
    def __init__(self, seed: Optional[int] = None, floor: int = 1):
        """
        Initialize dungeon with optional seed for reproducibility.
        
        Args:
            seed: Random seed for dungeon generation
            floor: Dungeon floor level
        """
        if seed is not None:
            random.seed(seed)
        
        self.floor = floor
        self.graph = nx.Graph()
        self.rooms: Dict[int, Room] = {}
        self.room_types = {
            'entrance': 1,
            'combat': 3 + (floor - 1),
            'treasure': 1,
            'rest': 1,
            'shop': 1,
            'boss': 1,
            'exit': 1 if floor >= 3 else 0,
            'stairs': 1 if floor < 3 else 0
        }
        self.num_rooms = sum(self.room_types.values())
        
        self._generate_dungeon()
    
    def _generate_dungeon(self):
        """Generate dungeon using randomized DFS algorithm."""
        # Create list of room types
        types_list = []
        for room_type, count in self.room_types.items():
            types_list.extend([room_type] * count)
        
        # Shuffle to randomize placement
        random.shuffle(types_list)
        
        # Ensure entrance is first and exit/stairs is last
        if 'entrance' in types_list:
            types_list.remove('entrance')
            types_list.insert(0, 'entrance')
        if 'exit' in types_list:
            types_list.remove('exit')
            types_list.append('exit')
        if 'stairs' in types_list:
            types_list.remove('stairs')
            types_list.append('stairs')
        
        # Create rooms
        for i in range(self.num_rooms):
            room = Room(i, types_list[i])
            self.rooms[i] = room
            self.graph.add_node(i, room_type=types_list[i])
        
        # Generate connections using DFS
        visited = set()
        stack = [0]  # Start from entrance
        parent = {0: None}
        
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            
            visited.add(current)
            
            # Get unvisited neighbors
            unvisited = [i for i in range(self.num_rooms) if i not in visited]
            
            if unvisited:
                # Randomly select 1-2 unvisited rooms to connect
                num_connections = random.randint(1, min(2, len(unvisited)))
                connections = random.sample(unvisited, num_connections)
                
                for next_room in connections:
                    if next_room not in visited:
                        self.graph.add_edge(current, next_room)
                        parent[next_room] = current
                        stack.append(next_room)
        
        # Ensure all rooms are connected (add edges if needed)
        for i in range(self.num_rooms):
            if not self.graph.has_node(i):
                # Connect isolated room to a random existing room
                existing = random.choice(list(self.graph.nodes()))
                self.graph.add_edge(i, existing)
        
        # Add some random extra connections for complexity (10-20% chance per room pair)
        for i in range(self.num_rooms):
            for j in range(i + 1, self.num_rooms):
                if not self.graph.has_edge(i, j) and random.random() < 0.15:
                    self.graph.add_edge(i, j)
    
    def get_neighbors(self, room_id: int) -> List[int]:
        """
        Get neighboring room IDs.
        
        Args:
            room_id: ID of the room
            
        Returns:
            List of neighboring room IDs
        """
        return list(self.graph.neighbors(room_id))
    
    def get_room(self, room_id: int) -> Optional[Room]:
        """
        Get room by ID.
        
        Args:
            room_id: ID of the room
            
        Returns:
            Room object or None if not found
        """
        return self.rooms.get(room_id)
    
    def print_ascii_map(self, current_room_id: int):
        """
        Print ASCII representation of the dungeon map.
        
        Args:
            current_room_id: ID of the current room (highlighted)
        """
        # Room type symbols
        symbols = {
            'entrance': 'E',
            'combat': 'C',
            'treasure': 'T',
            'rest': 'R',
            'shop': 'S',
            'boss': 'B',
            'exit': 'X',
            'stairs': '▼'
        }
        
        # Build map string
        map_lines = []
        map_lines.append("=" * 50)
        map_lines.append(f"DUNGEON MAP - FLOOR {self.floor}")
        map_lines.append("=" * 50)
        
        for room_id in sorted(self.rooms.keys()):
            room = self.rooms[room_id]
            symbol = symbols.get(room.type, '?')
            visited_marker = '✓' if room.visited else ' '
            current_marker = '<<<' if room_id == current_room_id else '   '
            
            neighbors = self.get_neighbors(room_id)
            neighbor_str = ', '.join(map(str, sorted(neighbors)))
            
            line = f"[{room_id}] {symbol} {room.type:10} {visited_marker} {current_marker} -> [{neighbor_str}]"
            map_lines.append(line)
        
        map_lines.append("=" * 50)
        map_lines.append("Legend: E=Entrance, C=Combat, T=Treasure, R=Rest, S=Shop, B=Boss, X=Exit, ▼=Stairs")
        map_lines.append("        ✓=Visited, <<< =Current Location")
        map_lines.append("=" * 50)
        
        return '\n'.join(map_lines)
    
    def visualize(self, filename: str = "dungeon_map.png"):
        """
        Create a visual representation of the dungeon using matplotlib.
        
        Args:
            filename: Output filename for the visualization
        """
        plt.figure(figsize=(12, 8))
        
        # Color mapping for room types
        color_map = {
            'entrance': '#00ff00',    # Green
            'combat': '#ff0000',      # Red
            'treasure': '#ffff00',    # Yellow
            'rest': '#00ffff',        # Cyan
            'boss': '#ff00ff',        # Magenta
            'exit': '#0000ff'         # Blue
        }
        
        # Get node colors
        node_colors = [color_map.get(self.rooms[node].type, '#cccccc') 
                      for node in self.graph.nodes()]
        
        # Create layout
        pos = nx.spring_layout(self.graph, seed=42, k=2, iterations=50)
        
        # Draw the graph
        nx.draw_networkx_nodes(self.graph, pos, 
                              node_color=node_colors,
                              node_size=1500,
                              alpha=0.9)
        
        nx.draw_networkx_labels(self.graph, pos, 
                               font_size=12,
                               font_weight='bold')
        
        nx.draw_networkx_edges(self.graph, pos,
                              width=2,
                              alpha=0.6)
        
        # Add legend
        legend_elements = [plt.Line2D([0], [0], marker='o', color='w', 
                                     markerfacecolor=color, markersize=10, label=rtype.capitalize())
                          for rtype, color in color_map.items()]
        plt.legend(handles=legend_elements, loc='upper left', fontsize=10)
        
        plt.title("AI Dungeon Master - Dungeon Layout", fontsize=16, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        
        # Save the figure
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filename
