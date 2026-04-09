"""
Narration system with Anthropic API integration and fallback to static descriptions.
"""

import os
import json
import random
from typing import List, Optional
from pathlib import Path

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class Narrator:
    """
    Generates atmospheric narration for dungeon rooms.
    Uses Anthropic Claude API with fallback to static descriptions.
    """
    
    MODEL = "claude-haiku-4-5-20251001"
    MAX_TOKENS = 120
    
    def __init__(self, rooms_file: str = None):
        """
        Initialize narrator.
        
        Args:
            rooms_file: Path to rooms.json file with fallback descriptions
        """
        if rooms_file is None:
            rooms_file = Path(__file__).parent / 'data' / 'rooms.json'
        
        # Load fallback descriptions
        with open(rooms_file, 'r') as f:
            self.fallback_descriptions = json.load(f)
        
        # Initialize Anthropic client if available
        self.client = None
        self.api_available = False
        
        if ANTHROPIC_AVAILABLE:
            api_key = os.environ.get('ANTHROPIC_API_KEY')
            if api_key:
                try:
                    self.client = Anthropic(api_key=api_key)
                    self.api_available = True
                except Exception:
                    self.api_available = False
    
    def describe_room(self, room, player, enemies: List = None) -> str:
        """
        Generate a description for a room.
        
        Args:
            room: Room object with type and properties
            player: Player object
            enemies: List of enemies in the room
            
        Returns:
            Atmospheric description string
        """
        # Try API first if available
        if self.api_available and self.client:
            try:
                description = self._generate_api_description(room, player, enemies)
                if description:
                    return description
            except Exception:
                # Fall through to fallback
                pass
        
        # Use fallback descriptions
        return self._get_fallback_description(room.type)
    
    def _generate_api_description(self, room, player, enemies: List = None) -> Optional[str]:
        """
        Generate description using Anthropic API.
        
        Args:
            room: Room object
            player: Player object
            enemies: List of enemies
            
        Returns:
            Generated description or None on failure
        """
        # Build context for the AI
        context_parts = [
            f"Room type: {room.type}",
            f"Player HP: {player.hp}/{player.max_hp}",
        ]
        
        if enemies:
            enemy_names = [e.name for e in enemies]
            context_parts.append(f"Enemies present: {', '.join(enemy_names)}")
        
        if room.type == 'treasure':
            context_parts.append("The room contains treasure and valuable items.")
        elif room.type == 'rest':
            context_parts.append("This is a safe room where the player can recover.")
        elif room.type == 'boss':
            context_parts.append("This is the boss chamber, the final challenge.")
        
        context = " ".join(context_parts)
        
        # Create the prompt
        user_prompt = f"Describe this dungeon room: {context}"
        
        try:
            response = self.client.messages.create(
                model=self.MODEL,
                max_tokens=self.MAX_TOKENS,
                system="You are a dramatic Dungeon Master narrator for a fantasy RPG. Describe the scene in 2-3 vivid sentences. Be atmospheric and immersive.",
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ]
            )
            
            # Extract text from response
            if response.content and len(response.content) > 0:
                return response.content[0].text
            
        except Exception as e:
            # API call failed, will use fallback
            return None
        
        return None
    
    def _get_fallback_description(self, room_type: str) -> str:
        """
        Get a random fallback description for a room type.
        
        Args:
            room_type: Type of room
            
        Returns:
            Static description string
        """
        descriptions = self.fallback_descriptions.get(room_type, [])
        
        if descriptions:
            return random.choice(descriptions)
        
        # Ultimate fallback
        return f"You enter a {room_type} room. The air is thick with mystery."
    
    def narrate_combat_start(self, enemy) -> str:
        """
        Generate narration for combat start.
        
        Args:
            enemy: Enemy object
            
        Returns:
            Combat intro narration
        """
        if self.api_available and self.client:
            try:
                response = self.client.messages.create(
                    model=self.MODEL,
                    max_tokens=self.MAX_TOKENS,
                    system="You are a dramatic Dungeon Master narrator. Describe the start of combat in 1-2 intense sentences.",
                    messages=[
                        {
                            "role": "user",
                            "content": f"A {enemy.name} appears! Describe the combat starting. Enemy description: {enemy.description}"
                        }
                    ]
                )
                
                if response.content and len(response.content) > 0:
                    return response.content[0].text
                    
            except Exception:
                pass
        
        # Fallback
        return f"A {enemy.name} emerges from the shadows! {enemy.description} Prepare for battle!"
    
    def narrate_victory(self, enemy_name: str) -> str:
        """
        Generate narration for combat victory.
        
        Args:
            enemy_name: Name of defeated enemy
            
        Returns:
            Victory narration
        """
        if self.api_available and self.client:
            try:
                response = self.client.messages.create(
                    model=self.MODEL,
                    max_tokens=self.MAX_TOKENS,
                    system="You are a dramatic Dungeon Master narrator. Describe a combat victory in 1-2 triumphant sentences.",
                    messages=[
                        {
                            "role": "user",
                            "content": f"The player has defeated the {enemy_name}. Describe the victory."
                        }
                    ]
                )
                
                if response.content and len(response.content) > 0:
                    return response.content[0].text
                    
            except Exception:
                pass
        
        # Fallback
        return f"Victory! The {enemy_name} falls before your might!"
