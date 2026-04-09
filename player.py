"""
Player character management including stats, inventory, and actions.
"""

from typing import List, Dict, Optional


class Player:
    """Represents the player character with stats and inventory."""
    
    MAX_INVENTORY_SIZE = 8
    
    def __init__(self, name: str, char_class: str = "Warrior"):
        """
        Initialize player with class-based stats.
        
        Args:
            name: Player's name
            char_class: Character class (Warrior, Rogue, Mage)
        """
        self.name = name
        self.char_class = char_class
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        self.gold = 0
        self.inventory: List[Dict] = []
        self.stunned = False
        
        # Base stats according to class
        if char_class == "Rogue":
            self.max_hp = 80
            self.hp = 80
            self.atk = 18
            self.def_ = 5
            self.spd = 15
        elif char_class == "Mage":
            self.max_hp = 60
            self.hp = 60
            self.atk = 22
            self.def_ = 4
            self.spd = 8
        else: # Default: Warrior
            self.char_class = "Warrior"
            self.max_hp = 120
            self.hp = 120
            self.atk = 12
            self.def_ = 10
            self.spd = 6
    
    def take_damage(self, damage: int):
        """
        Apply damage to the player.
        
        Args:
            damage: Amount of damage to take
        """
        # Warrior passive: 10% damage reduction
        if self.char_class == "Warrior":
            damage = max(1, int(damage * 0.9))
        self.hp = max(0, self.hp - damage)
    
    def heal(self, amount: int):
        """
        Heal the player by a certain amount.
        
        Args:
            amount: Amount of HP to restore
        """
        self.hp = min(self.max_hp, self.hp + amount)
        
    def add_xp(self, amount: int) -> bool:
        """
        Add XP and handle level up.
        Returns True if leveled up.
        """
        self.xp += amount
        leveled_up = False
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = int(self.xp_to_next * 1.5)
            self.max_hp += 10
            self.hp += 10
            self.atk += 2
            self.def_ += 1
            self.spd += 1
            leveled_up = True
        return leveled_up
    
    def add_item(self, item: Dict) -> bool:
        """
        Add an item to inventory.
        
        Args:
            item: Item dictionary with stats and properties
            
        Returns:
            True if item was added, False if inventory is full
        """
        if len(self.inventory) >= self.MAX_INVENTORY_SIZE:
            return False
        
        self.inventory.append(item)
        
        # Apply stat bonuses for equipment
        if item['type'] in ['weapon', 'armor']:
            self._apply_item_bonuses(item, equip=True)
        
        return True
    
    def use_item(self, index: int) -> Optional[Dict]:
        """
        Use an item from inventory.
        
        Args:
            index: Index of the item in inventory
            
        Returns:
            The used item dictionary, or None if invalid index
        """
        if index < 0 or index >= len(self.inventory):
            return None
        
        item = self.inventory[index]
        
        # Handle potions (consumable)
        if item['type'] == 'potion':
            if 'hp' in item['stat_bonus']:
                heal_amount = item['stat_bonus']['hp']
                self.heal(heal_amount)
            
            # Remove potion from inventory
            self.inventory.pop(index)
            return item
        
        # Equipment cannot be "used" this way
        return None
    
    def remove_item(self, index: int) -> Optional[Dict]:
        """
        Remove an item from inventory.
        
        Args:
            index: Index of the item in inventory
            
        Returns:
            The removed item dictionary, or None if invalid index
        """
        if index < 0 or index >= len(self.inventory):
            return None
        
        item = self.inventory.pop(index)
        
        # Remove stat bonuses for equipment
        if item['type'] in ['weapon', 'armor']:
            self._apply_item_bonuses(item, equip=False)
        
        return item
    
    def _apply_item_bonuses(self, item: Dict, equip: bool = True):
        """
        Apply or remove item stat bonuses.
        
        Args:
            item: Item dictionary
            equip: True to apply bonuses, False to remove them
        """
        multiplier = 1 if equip else -1
        stat_bonus = item.get('stat_bonus', {})
        
        if 'atk' in stat_bonus:
            self.atk += stat_bonus['atk'] * multiplier
        if 'def_' in stat_bonus:
            self.def_ += stat_bonus['def_'] * multiplier
        if 'hp' in stat_bonus and item['type'] != 'potion':
            # Permanent HP increase (not for potions)
            self.max_hp += stat_bonus['hp'] * multiplier
            self.hp += stat_bonus['hp'] * multiplier
    
    def is_alive(self) -> bool:
        """
        Check if player is alive.
        
        Returns:
            True if player has HP > 0
        """
        return self.hp > 0
    
    def show_stats(self) -> Dict:
        """
        Get player stats as a dictionary.
        
        Returns:
            Dictionary containing all player stats
        """
        return {
            'name': self.name,
            'char_class': self.char_class,
            'level': self.level,
            'xp': self.xp,
            'xp_to_next': self.xp_to_next,
            'hp': self.hp,
            'max_hp': self.max_hp,
            'atk': self.atk,
            'def_': self.def_,
            'spd': self.spd,
            'gold': self.gold,
            'inventory': self.inventory,
            'inventory_slots': f"{len(self.inventory)}/{self.MAX_INVENTORY_SIZE}"
        }
    
    def __repr__(self):
        return (f"Player({self.name}, HP:{self.hp}/{self.max_hp}, "
                f"ATK:{self.atk}, DEF:{self.def_}, SPD:{self.spd})")
