"""
Turn-based combat system with AI for enemies.
Normal enemies use greedy AI, boss uses minimax algorithm.
"""

import random
import json
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from copy import deepcopy


class Enemy:
    """Represents an enemy combatant."""
    
    def __init__(self, name: str, hp: int, atk: int, def_: int, spd: int, 
                 boss_type: bool = False, loot_type: str = 'common',
                 description: str = ''):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.def_ = def_
        self.spd = spd
        self.boss_type = boss_type
        self.loot_type = loot_type
        self.description = description
        self.stunned = False
    
    def take_damage(self, damage: int):
        """Apply damage to enemy."""
        self.hp = max(0, self.hp - damage)
    
    def heal(self, amount: int):
        """Heal the enemy."""
        self.hp = min(self.max_hp, self.hp + amount)
    
    def is_alive(self) -> bool:
        """Check if enemy is alive."""
        return self.hp > 0
    
    def copy(self):
        """Create a copy of this enemy for simulation."""
        return Enemy(
            self.name, self.hp, self.atk, self.def_, 
            self.spd, self.boss_type, self.loot_type, self.description
        )
    
    def __repr__(self):
        return f"Enemy({self.name}, HP:{self.hp}/{self.max_hp})"


class CombatEngine:
    """
    Manages turn-based combat between player and enemy.
    Implements different AI strategies for different enemy types.
    """
    
    def __init__(self, enemies_file: str = None):
        """
        Initialize combat engine.
        
        Args:
            enemies_file: Path to enemies.json file
        """
        if enemies_file is None:
            enemies_file = Path(__file__).parent / 'data' / 'enemies.json'
        
        with open(enemies_file, 'r') as f:
            self.enemy_data = json.load(f)
    
    def create_enemy(self, enemy_name: str = None, boss: bool = False) -> Enemy:
        """
        Create an enemy instance.
        
        Args:
            enemy_name: Specific enemy name, or None for random
            boss: If True, create the boss enemy
            
        Returns:
            Enemy instance
        """
        if boss:
            # Find boss enemy
            enemy_dict = next((e for e in self.enemy_data if e['boss_type']), 
                            self.enemy_data[-1])
        elif enemy_name:
            # Find specific enemy
            enemy_dict = next((e for e in self.enemy_data if e['name'] == enemy_name),
                            self.enemy_data[0])
        else:
            # Random non-boss enemy
            non_boss = [e for e in self.enemy_data if not e['boss_type']]
            enemy_dict = random.choice(non_boss)
        
        return Enemy(
            name=enemy_dict['name'],
            hp=enemy_dict['hp'],
            atk=enemy_dict['atk'],
            def_=enemy_dict['def_'],
            spd=enemy_dict['spd'],
            boss_type=enemy_dict['boss_type'],
            loot_type=enemy_dict['loot_type'],
            description=enemy_dict.get('description', '')
        )
    
    def calculate_damage(self, attacker, defender) -> int:
        """
        Calculate damage using the formula: max(1, atk - def + random(-2, 2))
        
        Args:
            attacker: Attacker (Player or Enemy)
            defender: Defender (Player or Enemy)
            
        Returns:
            Damage amount
        """
        base_damage = attacker.atk - defender.def_
        variance = random.randint(-2, 2)
        damage = max(1, base_damage + variance)
        return damage
    
    def fight(self, player, enemy, ui=None) -> Tuple[str, List[str], Optional[Dict]]:
        """
        Execute turn-based combat between player and enemy.
        
        Args:
            player: Player instance
            enemy: Enemy instance
            ui: UI instance for interactive combat (optional)
            
        Returns:
            Tuple of (winner, combat_log, loot_item)
        """
        combat_log = []
        combat_log.append(f"Combat begins! {player.name} vs {enemy.name}")
        combat_log.append(f"{enemy.description}")
        combat_log.append("")
        
        turn = 1
        
        while player.is_alive() and enemy.is_alive():
            combat_log.append(f"--- Turn {turn} ---")
            
            if ui:
                ui.clear()
                ui.show_message(f"--- Combat: {player.name} vs {enemy.name} ---", "bold red")
                ui.show_stats(player)
                ui.show_message(f"Enemy: {enemy.name} (HP: {enemy.hp}/{enemy.max_hp})", "bold yellow")
                ui.show_combat(combat_log[-8:])
            
            # Determine turn order based on speed
            if player.spd >= enemy.spd:
                # Player goes first
                self._player_turn(player, enemy, combat_log, ui)
                if enemy.is_alive() and not enemy.stunned:
                    self._enemy_turn(player, enemy, combat_log)
                elif enemy.stunned:
                    enemy.stunned = False
                    combat_log.append(f"{enemy.name} is stunned and cannot act!")
            else:
                # Enemy goes first
                if not enemy.stunned:
                    self._enemy_turn(player, enemy, combat_log)
                else:
                    enemy.stunned = False
                    combat_log.append(f"{enemy.name} is stunned and cannot act!")
                
                if player.is_alive():
                    self._player_turn(player, enemy, combat_log, ui)
            
            combat_log.append("")
            turn += 1
        
        # Determine winner and loot
        if player.is_alive():
            combat_log.append(f"Victory! {enemy.name} has been defeated!")
            winner = "player"
            
            # Loot drop handled by loot system
            from loot import LootTable
            loot_table = LootTable()
            loot_item = loot_table.roll(enemy.loot_type)
            
            if loot_item:
                combat_log.append(f"Dropped: {loot_item['name']} ({loot_item['rarity']})")
            
            return winner, combat_log, loot_item
        else:
            combat_log.append(f"Defeat! {player.name} has fallen...")
            winner = "enemy"
            return winner, combat_log, None
    
    def _player_turn(self, player, enemy, combat_log: List[str], ui=None):
        """Execute player's turn with interactive choices if UI is provided."""
        if ui:
            action = ui.get_input("Action: [A]ttack, [H]eavy Strike (5 HP), [P]otion").lower()
        else:
            action = 'a'
            
        if action == 'h' and player.hp > 5:
            player.take_damage(5)
            damage = self.calculate_damage(player, enemy) * 2
            enemy.take_damage(damage)
            combat_log.append(f"{player.name} uses Heavy Strike! Costs 5 HP. Deals {damage} damage!")
        elif action == 'p':
            potion_idx = next((i for i, item in enumerate(player.inventory) if item['type'] == 'potion'), -1)
            if potion_idx >= 0:
                used = player.use_item(potion_idx)
                if 'hp' in used.get('stat_bonus', {}):
                     combat_log.append(f"{player.name} uses {used['name']} and recovers HP!")
                else:
                     combat_log.append(f"{player.name} uses {used['name']}!")
            else:
                combat_log.append(f"{player.name} has no potions! Unprepared, you miss your turn!")
        else:
            damage = self.calculate_damage(player, enemy)
            enemy.take_damage(damage)
            combat_log.append(f"{player.name} attacks {enemy.name} for {damage} damage!")
            
        combat_log.append(f"{enemy.name}: {enemy.hp}/{enemy.max_hp} HP")
    
    def _enemy_turn(self, player, enemy, combat_log: List[str]):
        """Execute enemy's turn using appropriate AI."""
        if enemy.boss_type:
            # Boss uses minimax AI
            move = self._minimax_ai(player, enemy, depth=2)
        else:
            # Normal enemy uses greedy AI
            move = self._greedy_ai(player, enemy)
        
        # Execute the chosen move
        self._execute_move(enemy, player, move, combat_log)
    
    def _greedy_ai(self, player, enemy) -> str:
        """
        Greedy AI: Always pick highest damage move.
        
        Args:
            player: Player instance
            enemy: Enemy instance
            
        Returns:
            Move name ('attack')
        """
        # Normal enemies only have basic attack
        return 'attack'
    
    def _minimax_ai(self, player, enemy, depth: int = 2) -> str:
        """
        Minimax AI for boss: Evaluate moves ahead to minimize player advantage.
        
        Args:
            player: Player instance
            enemy: Enemy instance (boss)
            depth: Search depth
            
        Returns:
            Best move name
        """
        # Boss moves: heavy_strike, stun, heal_self, attack
        moves = ['heavy_strike', 'stun', 'heal_self', 'attack']
        
        best_move = 'attack'
        best_score = float('-inf')
        
        for move in moves:
            # Simulate this move
            sim_player = self._copy_combatant(player)
            sim_enemy = enemy.copy()
            
            self._simulate_move(sim_enemy, sim_player, move)
            
            # Evaluate position after this move
            score = self._minimax(sim_player, sim_enemy, depth - 1, False)
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def _minimax(self, player, enemy, depth: int, maximizing: bool) -> float:
        """
        Minimax recursive evaluation.
        
        Args:
            player: Simulated player
            enemy: Simulated enemy
            depth: Remaining search depth
            maximizing: True if maximizing for enemy, False for player
            
        Returns:
            Evaluation score
        """
        # Terminal conditions
        if depth == 0 or not player.is_alive() or not enemy.is_alive():
            return self._evaluate_position(player, enemy)
        
        if maximizing:
            # Enemy's turn
            max_eval = float('-inf')
            moves = ['heavy_strike', 'stun', 'heal_self', 'attack']
            
            for move in moves:
                sim_player = self._copy_combatant(player)
                sim_enemy = enemy.copy()
                
                self._simulate_move(sim_enemy, sim_player, move)
                
                eval_score = self._minimax(sim_player, sim_enemy, depth - 1, False)
                max_eval = max(max_eval, eval_score)
            
            return max_eval
        else:
            # Player's turn
            min_eval = float('inf')
            
            # Player only has basic attack
            sim_player = self._copy_combatant(player)
            sim_enemy = enemy.copy()
            
            damage = self.calculate_damage(sim_player, sim_enemy)
            sim_enemy.take_damage(damage)
            
            eval_score = self._minimax(sim_player, sim_enemy, depth - 1, True)
            min_eval = min(min_eval, eval_score)
            
            return min_eval
    
    def _evaluate_position(self, player, enemy) -> float:
        """
        Evaluate combat position from enemy's perspective.
        
        Args:
            player: Player instance
            enemy: Enemy instance
            
        Returns:
            Score (higher is better for enemy)
        """
        if not player.is_alive():
            return 1000  # Enemy wins
        if not enemy.is_alive():
            return -1000  # Player wins
        
        # Score based on HP differential
        score = (enemy.hp - player.hp) + (enemy.atk - player.atk) * 2
        return score
    
    def _simulate_move(self, enemy, player, move: str):
        """Simulate a move without logging."""
        if move == 'attack':
            damage = self.calculate_damage(enemy, player)
            player.take_damage(damage)
        elif move == 'heavy_strike':
            damage = int(self.calculate_damage(enemy, player) * 2.5)
            player.take_damage(damage)
        elif move == 'stun':
            # Stun doesn't do damage but would skip player turn
            pass
        elif move == 'heal_self':
            heal_amount = int(enemy.max_hp * 0.2)
            enemy.heal(heal_amount)
    
    def _execute_move(self, enemy, player, move: str, combat_log: List[str]):
        """Execute and log an enemy move."""
        if move == 'attack':
            damage = self.calculate_damage(enemy, player)
            player.take_damage(damage)
            combat_log.append(f"{enemy.name} attacks {player.name} for {damage} damage!")
        elif move == 'heavy_strike':
            damage = int(self.calculate_damage(enemy, player) * 2.5)
            player.take_damage(damage)
            combat_log.append(f"{enemy.name} uses Heavy Strike on {player.name} for {damage} damage!")
        elif move == 'stun':
            player.stunned = True
            combat_log.append(f"{enemy.name} stuns {player.name}! Next turn will be skipped!")
        elif move == 'heal_self':
            heal_amount = int(enemy.max_hp * 0.2)
            enemy.heal(heal_amount)
            combat_log.append(f"{enemy.name} heals itself for {heal_amount} HP!")
        
        combat_log.append(f"{player.name}: {player.hp}/{player.max_hp} HP")
    
    def _copy_combatant(self, combatant):
        """Create a copy of a combatant for simulation."""
        if hasattr(combatant, 'copy'):
            return combatant.copy()
        
        # For Player, create a simple copy
        from player import Player
        copy_obj = Player(combatant.name)
        copy_obj.hp = combatant.hp
        copy_obj.max_hp = combatant.max_hp
        copy_obj.atk = combatant.atk
        copy_obj.def_ = combatant.def_
        copy_obj.spd = combatant.spd
        return copy_obj
