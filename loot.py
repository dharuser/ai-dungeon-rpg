"""
Loot system with weighted randomization based on rarity.
"""

import json
import random
from typing import Dict, Optional, List
from pathlib import Path


class LootTable:
    """
    Manages loot drops with weighted rarity system.
    Rarities: Common (60%), Uncommon (25%), Rare (12%), Legendary (3%)
    """
    
    RARITY_WEIGHTS = {
        'Common': 60,
        'Uncommon': 25,
        'Rare': 12,
        'Legendary': 3
    }
    
    def __init__(self, items_file: str = None):
        """
        Initialize loot table from items JSON file.
        
        Args:
            items_file: Path to items.json file
        """
        if items_file is None:
            items_file = Path(__file__).parent / 'data' / 'items.json'
        
        with open(items_file, 'r') as f:
            self.all_items: List[Dict] = json.load(f)
        
        # Organize items by rarity
        self.items_by_rarity: Dict[str, List[Dict]] = {
            'Common': [],
            'Uncommon': [],
            'Rare': [],
            'Legendary': []
        }
        
        for item in self.all_items:
            rarity = item['rarity']
            if rarity in self.items_by_rarity:
                self.items_by_rarity[rarity].append(item)
    
    def roll(self, enemy_type: str = 'common') -> Optional[Dict]:
        """
        Roll for a loot drop based on enemy type.
        
        Args:
            enemy_type: Type of enemy (determines drop rates)
                       'common', 'uncommon', 'rare', 'legendary', 'boss'
        
        Returns:
            Item dictionary or None if no drop
        """
        # Boss always drops Legendary
        if enemy_type == 'legendary' or enemy_type == 'boss':
            if self.items_by_rarity['Legendary']:
                return random.choice(self.items_by_rarity['Legendary']).copy()
        
        # 70% chance to drop loot for regular enemies
        if random.random() > 0.7:
            return None
        
        # Adjust weights based on enemy type
        weights = self.RARITY_WEIGHTS.copy()
        
        if enemy_type == 'rare':
            # Rare enemies: better loot chances
            weights['Common'] = 40
            weights['Uncommon'] = 35
            weights['Rare'] = 20
            weights['Legendary'] = 5
        elif enemy_type == 'uncommon':
            # Uncommon enemies: slightly better loot
            weights['Common'] = 50
            weights['Uncommon'] = 30
            weights['Rare'] = 15
            weights['Legendary'] = 5
        
        # Roll for rarity
        rarities = list(weights.keys())
        rarity_weights = list(weights.values())
        
        selected_rarity = random.choices(rarities, weights=rarity_weights, k=1)[0]
        
        # Get random item of selected rarity
        available_items = self.items_by_rarity.get(selected_rarity, [])
        if not available_items:
            # Fallback to common if selected rarity has no items
            available_items = self.items_by_rarity['Common']
        
        if available_items:
            return random.choice(available_items).copy()
        
        return None
    
    def get_treasure_loot(self) -> List[Dict]:
        """
        Get loot for treasure rooms (guaranteed good loot).
        
        Returns:
            List of 1-3 items with higher rarity chances
        """
        loot = []
        num_items = random.randint(1, 3)
        
        # Treasure room weights favor better loot
        weights = {
            'Common': 20,
            'Uncommon': 40,
            'Rare': 30,
            'Legendary': 10
        }
        
        rarities = list(weights.keys())
        rarity_weights = list(weights.values())
        
        for _ in range(num_items):
            selected_rarity = random.choices(rarities, weights=rarity_weights, k=1)[0]
            available_items = self.items_by_rarity.get(selected_rarity, [])
            
            if available_items:
                item = random.choice(available_items).copy()
                loot.append(item)
        
        # Also add some gold
        gold_amount = random.randint(50, 200)
        loot.append({
            'name': 'Gold',
            'type': 'currency',
            'rarity': 'Common',
            'stat_bonus': {},
            'weight': 0,
            'description': f'{gold_amount} gold coins',
            'amount': gold_amount
        })
        
        return loot
    
    def get_item_by_name(self, name: str) -> Optional[Dict]:
        """
        Get a specific item by name.
        
        Args:
            name: Item name
            
        Returns:
            Item dictionary or None if not found
        """
        for item in self.all_items:
            if item['name'].lower() == name.lower():
                return item.copy()
        return None
    
    def __repr__(self):
        return f"LootTable({len(self.all_items)} items)"
