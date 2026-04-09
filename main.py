#!/usr/bin/env python3
"""
AI Dungeon Master - A Terminal RPG Game
Main game loop and entry point.
"""

import sys
import time
from typing import Optional

from dungeon import Dungeon
from player import Player
from combat import CombatEngine
from loot import LootTable
from narration import Narrator
from ui import UI


class Game:
    """
    Main game controller.
    Manages game state, player actions, and win/lose conditions.
    """
    
    def __init__(self, seed: Optional[int] = None, demo: bool = False):
        """
        Initialize the game.
        
        Args:
            seed: Random seed for dungeon generation
            demo: If True, run in demo mode
        """
        self.ui = UI()
        self.dungeon = Dungeon(seed=seed)
        self.player = None
        self.combat_engine = CombatEngine()
        self.loot_table = LootTable()
        self.narrator = Narrator()
        self.current_room_id = 0
        self.boss_defeated = False
        self.demo_mode = demo
        
    def run(self):
        """Main game loop."""
        self.ui.show_title()
        
        # Get player name
        loaded = False
        if not self.demo_mode:
            self.ui.show_message("1. New Game", "cyan")
            self.ui.show_message("2. Load Game", "cyan")
            choice = self.ui.get_input("Select option (1-2)")
            if choice == "2":
                loaded = self.load_game()

        if not loaded:
            if self.demo_mode:
                player_name = "Hero"
                char_class = "Warrior"
                self.ui.show_message(f"[Demo Mode] Player name: {player_name}", "cyan")
            else:
                player_name = self.ui.get_input("Enter your hero's name")
                if not player_name:
                    player_name = "Adventurer"
                    
                self.ui.show_message("\nChoose your class:", "cyan")
                self.ui.show_message("1. Warrior (High HP/DEF, 10% damage reduction)")
                self.ui.show_message("2. Rogue (Fast, high damage, 20% dodge chance)")
                self.ui.show_message("3. Mage (Highest damage, low HP/DEF)")
                class_choice = self.ui.get_input("Select class (1-3)")
                
                if class_choice == "2":
                    char_class = "Rogue"
                elif class_choice == "3":
                    char_class = "Mage"
                else:
                    char_class = "Warrior"
            
            self.player = Player(player_name, char_class)
            
            self.ui.show_message(f"\nWelcome, {self.player.name} the {self.player.char_class}!", "bold green")
            self.ui.show_message("Your quest: Defeat the Dragon Overlord and escape the dungeon!", "yellow")
            self.ui.wait_for_enter()
            
            # Generate and visualize dungeon
            self.ui.show_message("\nGenerating dungeon...", "cyan")
            viz_file = self.dungeon.visualize()
            self.ui.show_message(f"Dungeon map saved to: {viz_file}", "green")
        
        # Main game loop
        while self.player.is_alive():
            self.ui.clear()
            
            # Get current room
            current_room = self.dungeon.get_room(self.current_room_id)
            
            # Mark room as visited
            if not current_room.visited:
                current_room.visited = True
                self._on_room_enter(current_room)
            
            # Display current state
            self.ui.show_map(self.dungeon, self.current_room_id)
            self.ui.show_stats(self.player)
            
            # Check win condition
            if current_room.type == 'exit' and self.boss_defeated:
                self._game_victory()
                return
            
            # Get available actions
            neighbors = self.dungeon.get_neighbors(self.current_room_id)
            valid_moves = self._get_valid_moves(neighbors)
            
            # Get player action
            if self.demo_mode:
                action = self._demo_action(current_room, neighbors)
                self.ui.show_message(f"\n[Demo Mode] Action: {action}", "cyan")
                time.sleep(1)
            else:
                action = self.ui.get_action(valid_moves)
            
            # Process action
            if action in valid_moves:
                self._move_player(action, neighbors)
            elif action in ['a', 'attack']:
                self.ui.show_message("No enemies to attack in this room!", "yellow")
            elif action in ['i', 'inventory']:
                self._show_inventory_menu()
            elif action == 'save':
                self.save_game()
            elif action in ['q', 'quit']:
                self.ui.show_message("Thanks for playing!", "cyan")
                return
            else:
                self.ui.show_message("Invalid action!", "red")
            
            if not self.demo_mode:
                time.sleep(0.5)
        
        # Player died
        self._game_defeat()
    
    def save_game(self):
        """Save the game state to a file."""
        import pickle
        import os
        os.makedirs("saves", exist_ok=True)
        with open("saves/savegame.pkl", "wb") as f:
            state = {
                'dungeon': self.dungeon,
                'player': self.player,
                'current_room_id': self.current_room_id,
                'boss_defeated': self.boss_defeated
            }
            pickle.dump(state, f)
        self.ui.show_message("\n💾 Game saved successfully!", "green")
        self.ui.wait_for_enter()

    def load_game(self) -> bool:
        """Load the game state from a file."""
        import pickle
        import os
        if not os.path.exists("saves/savegame.pkl"):
            self.ui.show_message("\n❌ No save game found!", "red")
            self.ui.wait_for_enter()
            return False
            
        try:
            with open("saves/savegame.pkl", "rb") as f:
                state = pickle.load(f)
                self.dungeon = state['dungeon']
                self.player = state['player']
                self.current_room_id = state['current_room_id']
                self.boss_defeated = state['boss_defeated']
            self.ui.show_message("\n💾 Game loaded successfully!", "green")
            self.ui.wait_for_enter()
            return True
        except Exception as e:
            self.ui.show_message(f"\n❌ Error loading save: {e}", "red")
            self.ui.wait_for_enter()
            return False
            
    def _on_room_enter(self, room):
        """
        Handle room entry events.
        
        Args:
            room: Room being entered
        """
        self.ui.clear()
        
        # Generate enemies for combat/boss rooms
        if room.type == 'combat':
            enemy = self.combat_engine.create_enemy()
            room.enemies = [enemy]
        elif room.type == 'boss':
            boss = self.combat_engine.create_enemy(boss=True)
            room.enemies = [boss]
        
        # Narrate the room
        narration = self.narrator.describe_room(room, self.player, room.enemies)
        self.ui.show_narration(narration)
        
        # Handle different room types
        if room.type == 'combat' or room.type == 'boss':
            if room.enemies:
                self.ui.wait_for_enter("\nPress Enter to engage in combat...")
                self._combat(room)
        elif room.type == 'treasure':
            self._treasure_room(room)
        elif room.type == 'rest':
            self._rest_room(room)
        elif room.type == 'shop':
            self._shop_room(room)
        elif room.type == 'stairs':
            if not self.boss_defeated:
                self.ui.show_message("\nThe stairs are sealed! Defeat the boss first!", "red")
                self.ui.wait_for_enter()
            else:
                self._descend_stairs()
        elif room.type == 'exit':
            if not self.boss_defeated:
                self.ui.show_message("\nThe exit is sealed! You must defeat the Dragon Overlord first!", "red")
                self.ui.wait_for_enter()
    
    def _combat(self, room):
        """
        Handle combat encounter.
        
        Args:
            room: Room with enemies
        """
        enemy = room.enemies[0]
        
        # Start combat (interactive if not demo)
        ui_to_pass = None if self.demo_mode else self.ui
        winner, combat_log, loot_item = self.combat_engine.fight(self.player, enemy, ui_to_pass)
        
        # Show final combat log
        self.ui.clear()
        self.ui.show_combat(combat_log)
        
        if winner == "player":
            # Grant XP
            xp_gained = max(10, enemy.max_hp // 2 + enemy.atk)
            leveled_up = self.player.add_xp(xp_gained)
            self.ui.show_message(f"\n🌟 Gained {xp_gained} XP!", "cyan")
            if leveled_up:
                self.ui.show_message(f"✨ LEVEL UP! You are now Level {self.player.level} ✨", "bold yellow")
                
            # Handle loot
            if loot_item:
                if self.player.add_item(loot_item):
                    self.ui.show_message(f"\n✨ Received: {loot_item['name']} ({loot_item['rarity']})", "green")
                else:
                    self.ui.show_message(f"\n⚠️ Inventory full! Could not pick up {loot_item['name']}", "yellow")
            
            # Clear enemies from room
            room.enemies = []
            
            # Mark boss as defeated if this was the boss
            if enemy.boss_type:
                self.boss_defeated = True
                self.ui.show_message("\n🏆 The Dragon Overlord has been defeated! The exit is now open!", "bold green")
        
        self.ui.wait_for_enter()
    
    def _treasure_room(self, room):
        """
        Handle treasure room.
        
        Args:
            room: Treasure room
        """
        if not room.loot:
            # Generate treasure
            treasure = self.loot_table.get_treasure_loot()
            room.loot = treasure
        
        self.ui.show_message("\n💰 Treasure found!", "yellow")
        
        for item in room.loot:
            if item['type'] == 'currency':
                self.player.gold += item['amount']
                self.ui.show_message(f"  + {item['amount']} gold", "yellow")
            else:
                if self.player.add_item(item):
                    self.ui.show_message(f"  + {item['name']} ({item['rarity']})", "green")
                else:
                    self.ui.show_message(f"  ⚠️ Inventory full! Could not pick up {item['name']}", "yellow")
        
        room.loot = []  # Clear treasure
        self.ui.wait_for_enter()
    
    def _rest_room(self, room):
        """
        Handle rest room.
        
        Args:
            room: Rest room
        """
        heal_amount = int(self.player.max_hp * 0.5)
        self.player.heal(heal_amount)
        
        self.ui.show_message(f"\n💚 You rest and recover {heal_amount} HP", "green")
        self.ui.show_message(f"Current HP: {self.player.hp}/{self.player.max_hp}", "cyan")
        self.ui.wait_for_enter()
        
    def _shop_room(self, room):
        """Handle shop room"""
        self.ui.show_message("\n🛒 You enter a dimly lit shop...", "magenta")
        if not room.loot:
            # Generate items with prices
            room.loot = [
                {'name': 'Health Potion', 'type': 'potion', 'stat_bonus': {'hp': 50}, 'rarity': 'Common', 'price': 30},
                self.loot_table.roll('uncommon') or {'name': 'Minor Attack Ring', 'type': 'ring', 'stat_bonus': {'atk': 2}, 'rarity': 'Common', 'price': 20},
                self.loot_table.roll('rare') or {'name': 'Iron Sword', 'type': 'weapon', 'stat_bonus': {'atk': 5}, 'rarity': 'Uncommon', 'price': 100}
            ]
            for item in room.loot:
                if 'price' not in item:
                    item['price'] = {'Common': 20, 'Uncommon': 60, 'Rare': 150, 'Legendary': 400}.get(item['rarity'], 50)
            
        while True:
            self.ui.clear()
            self.ui.show_message("-="*10 + " SHOP " + "=-"*10, "bold magenta")
            self.ui.show_message(f"Merchant: 'Welcome! You have {self.player.gold} gold.'", "yellow")
            
            for i, item in enumerate(room.loot):
                if item:
                    self.ui.show_message(f"[{i+1}] {item['name']} ({item['rarity']}) - [{item['price']} gold]", "green")
                else:
                    self.ui.show_message(f"[{i+1}] [SOLD OUT]", "dim")
            
            self.ui.show_message("[0] Exit Shop", "white")
            
            choice = self.ui.get_input("What would you like to buy? (0-3)")
            if choice == "0":
                break
                
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(room.loot) and room.loot[idx]:
                    item = room.loot[idx]
                    if self.player.gold >= item['price']:
                        if self.player.add_item(item):
                            self.player.gold -= item['price']
                            room.loot[idx] = None
                            self.ui.show_message(f"Bought {item['name']}!", "bold green")
                        else:
                            self.ui.show_message("Inventory full!", "red")
                    else:
                        self.ui.show_message("Not enough gold!", "red")
                self.ui.wait_for_enter()
            except ValueError:
                pass
                
    def _descend_stairs(self):
        """Descend to the next floor"""
        self.ui.clear()
        self.ui.show_message(f"\n▼ You descend deeper into the dungeon to Floor {self.dungeon.floor + 1}...", "bold magenta")
        self.ui.wait_for_enter()
        self.dungeon = Dungeon(floor=self.dungeon.floor + 1)
        self.current_room_id = 0
        self.boss_defeated = False
    
    def _show_inventory_menu(self):
        """Display and manage inventory."""
        self.ui.clear()
        self.ui.show_inventory(self.player)
        
        if self.player.inventory:
            action = self.ui.get_input("\nEnter item number to use (or 'b' to go back)")
            
            if action.lower() == 'b':
                return
            
            try:
                idx = int(action)
                item = self.player.use_item(idx)
                
                if item:
                    self.ui.show_message(f"\nUsed {item['name']}!", "green")
                    if item['type'] == 'potion' and 'hp' in item['stat_bonus']:
                        self.ui.show_message(f"Restored {item['stat_bonus']['hp']} HP", "green")
                else:
                    self.ui.show_message("\nCannot use this item!", "red")
            except (ValueError, IndexError):
                self.ui.show_message("\nInvalid item number!", "red")
            
            self.ui.wait_for_enter()
    
    def _get_valid_moves(self, neighbors):
        """
        Get valid movement commands based on neighbors.
        
        Args:
            neighbors: List of neighbor room IDs
            
        Returns:
            List of valid move commands
        """
        # For simplicity, map neighbors to directions
        valid_moves = []
        
        for i, neighbor_id in enumerate(neighbors):
            if i == 0:
                valid_moves.append('n')
            elif i == 1:
                valid_moves.append('e')
            elif i == 2:
                valid_moves.append('s')
            elif i == 3:
                valid_moves.append('w')
        
        return valid_moves
    
    def _move_player(self, direction: str, neighbors):
        """
        Move player to a new room.
        
        Args:
            direction: Direction command
            neighbors: List of neighbor room IDs
        """
        direction_map = {
            'n': 0,
            'e': 1,
            's': 2,
            'w': 3
        }
        
        idx = direction_map.get(direction)
        if idx is not None and idx < len(neighbors):
            self.current_room_id = neighbors[idx]
    
    def _demo_action(self, current_room, neighbors):
        """
        Get automated action for demo mode.
        
        Args:
            current_room: Current room
            neighbors: List of neighbors
            
        Returns:
            Action string
        """
        # Demo AI: explore unvisited rooms, fight when needed
        
        # If there are enemies, they've already been fought on entry
        # So just move to next unvisited room
        
        for neighbor_id in neighbors:
            neighbor_room = self.dungeon.get_room(neighbor_id)
            if not neighbor_room.visited:
                # Move to unvisited room
                for i, n_id in enumerate(neighbors):
                    if n_id == neighbor_id:
                        return ['n', 'e', 's', 'w'][i]
        
        # All neighbors visited, just move to first neighbor
        if neighbors:
            return 'n'
        
        return 'q'
    
    def _game_victory(self):
        """Handle game victory."""
        self.ui.clear()
        self.ui.show_game_over(victory=True)
        self.ui.show_stats(self.player)
    
    def _game_defeat(self):
        """Handle game defeat."""
        self.ui.clear()
        self.ui.show_game_over(victory=False)


def main():
    """Entry point for the game."""
    # Check for demo mode
    demo_mode = '--demo' in sys.argv
    
    if demo_mode:
        # Demo mode with fixed seed for reproducibility
        game = Game(seed=42, demo=True)
    else:
        # Normal mode
        game = Game()
    
    try:
        game.run()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Thanks for playing!")
    except Exception as e:
        print(f"\n\nAn error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
