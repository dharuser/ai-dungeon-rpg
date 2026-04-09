"""
User interface using Rich library for colored ASCII art, HP bars, and formatted text.
"""

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt
from rich import box
from typing import List, Dict


class UI:
    """
    Manages all UI rendering using Rich library.
    Provides colored output, HP bars, combat logs, and interactive prompts.
    """
    
    def __init__(self):
        """Initialize the UI with a Rich console."""
        self.console = Console()
    
    def clear(self):
        """Clear the console screen."""
        self.console.clear()
    
    def show_title(self):
        """Display the game title screen."""
        title_art = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║           █████╗ ██╗    ██████╗ ██╗   ██╗███╗   ██╗          ║
    ║          ██╔══██╗██║    ██╔══██╗██║   ██║████╗  ██║          ║
    ║          ███████║██║    ██║  ██║██║   ██║██╔██╗ ██║          ║
    ║          ██╔══██║██║    ██║  ██║██║   ██║██║╚██╗██║          ║
    ║          ██║  ██║██║    ██████╔╝╚██████╔╝██║ ╚████║          ║
    ║          ╚═╝  ╚═╝╚═╝    ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝          ║
    ║                                                               ║
    ║              ██████╗ ███╗   ███╗                              ║
    ║              ██╔══██╗████╗ ████║                              ║
    ║              ██║  ██║██╔████╔██║                              ║
    ║              ██║  ██║██║╚██╔╝██║                              ║
    ║              ██████╔╝██║ ╚═╝ ██║                              ║
    ║              ╚═════╝ ╚═╝     ╚═╝                              ║
    ║                                                               ║
    ║                   AI Dungeon Master                           ║
    ║            A Terminal RPG Adventure Game                      ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
        """
        self.console.print(title_art, style="bold cyan")
        self.console.print()
    
    def show_map(self, dungeon, current_id: int):
        """
        Display the dungeon map with colored ASCII art.
        
        Args:
            dungeon: Dungeon instance
            current_id: Current room ID
        """
        map_text = dungeon.print_ascii_map(current_id)
        
        # Color code the map
        colored_lines = []
        for line in map_text.split('\n'):
            if '<<<' in line:
                colored_lines.append(Text(line, style="bold yellow"))
            elif 'entrance' in line.lower():
                colored_lines.append(Text(line, style="green"))
            elif 'boss' in line.lower():
                colored_lines.append(Text(line, style="bold red"))
            elif 'combat' in line.lower():
                colored_lines.append(Text(line, style="red"))
            elif 'treasure' in line.lower():
                colored_lines.append(Text(line, style="yellow"))
            elif 'rest' in line.lower():
                colored_lines.append(Text(line, style="cyan"))
            elif 'shop' in line.lower():
                colored_lines.append(Text(line, style="magenta"))
            elif 'stairs' in line.lower() or '▼' in line:
                colored_lines.append(Text(line, style="bold blue"))
            elif 'exit' in line.lower():
                colored_lines.append(Text(line, style="blue"))
            else:
                colored_lines.append(Text(line, style="white"))
        
        panel = Panel(
            Text.assemble(*[Text(line.plain + '\n', style=line.style) for line in colored_lines]),
            title=f"[bold cyan]Dungeon Map - Floor {dungeon.floor}[/bold cyan]",
            border_style="cyan",
            box=box.DOUBLE
        )
        
        self.console.print(panel)
    
    def show_stats(self, player):
        """
        Display player stats with HP bar and inventory.
        
        Args:
            player: Player instance
        """
        stats = player.show_stats()
        
        # Create stats table
        table = Table(title=f"[bold cyan]{stats['name']}[/bold cyan]", 
                     box=box.ROUNDED,
                     show_header=False)
        
        table.add_column("Stat", style="cyan")
        table.add_column("Value", style="white")
        
        # HP bar with color coding
        hp_percent = (stats['hp'] / stats['max_hp']) * 100
        if hp_percent > 50:
            hp_color = "green"
        elif hp_percent > 25:
            hp_color = "yellow"
        else:
            hp_color = "red"
        
        hp_bar = self._create_bar(stats['hp'], stats['max_hp'], hp_color)
        xp_bar = self._create_bar(stats['xp'], stats['xp_to_next'], "blue")
        
        table.add_row("Class", f"Level {stats['level']} {stats['char_class']}")
        table.add_row("XP", f"{xp_bar} {stats['xp']}/{stats['xp_to_next']}")
        table.add_row("HP", f"{hp_bar} {stats['hp']}/{stats['max_hp']}")
        table.add_row("ATK", str(stats['atk']))
        table.add_row("DEF", str(stats['def_']))
        table.add_row("SPD", str(stats['spd']))
        table.add_row("Gold", str(stats['gold']))
        table.add_row("Inventory", stats['inventory_slots'])
        
        self.console.print(table)
    
    def show_inventory(self, player):
        """
        Display detailed inventory.
        
        Args:
            player: Player instance
        """
        if not player.inventory:
            self.console.print("[yellow]Inventory is empty.[/yellow]")
            return
        
        table = Table(title="[bold cyan]Inventory[/bold cyan]", box=box.ROUNDED)
        table.add_column("#", style="cyan")
        table.add_column("Item", style="white")
        table.add_column("Type", style="yellow")
        table.add_column("Rarity", style="magenta")
        table.add_column("Bonus", style="green")
        
        for idx, item in enumerate(player.inventory):
            bonus_str = ", ".join([f"+{v} {k}" for k, v in item.get('stat_bonus', {}).items()])
            
            # Color code rarity
            rarity = item['rarity']
            if rarity == 'Common':
                rarity_style = "white"
            elif rarity == 'Uncommon':
                rarity_style = "green"
            elif rarity == 'Rare':
                rarity_style = "blue"
            elif rarity == 'Legendary':
                rarity_style = "bold magenta"
            else:
                rarity_style = "white"
            
            table.add_row(
                str(idx),
                item['name'],
                item['type'],
                f"[{rarity_style}]{rarity}[/{rarity_style}]",
                bonus_str
            )
        
        self.console.print(table)
    
    def show_combat(self, combat_log: List[str]):
        """
        Display combat log with colored text.
        
        Args:
            combat_log: List of combat messages
        """
        colored_log = []
        
        for message in combat_log:
            # Color code based on message content
            if 'damage' in message.lower():
                colored_log.append(Text(message, style="red"))
            elif 'heal' in message.lower():
                colored_log.append(Text(message, style="green"))
            elif 'victory' in message.lower() or 'defeated' in message.lower():
                colored_log.append(Text(message, style="bold green"))
            elif 'defeat' in message.lower() or 'fallen' in message.lower():
                colored_log.append(Text(message, style="bold red"))
            elif 'dropped' in message.lower() or 'loot' in message.lower():
                colored_log.append(Text(message, style="yellow"))
            elif 'stun' in message.lower():
                colored_log.append(Text(message, style="magenta"))
            elif '---' in message:
                colored_log.append(Text(message, style="cyan"))
            else:
                colored_log.append(Text(message, style="white"))
        
        panel = Panel(
            Text.assemble(*[Text(line.plain + '\n', style=line.style) for line in colored_log]),
            title="[bold red]Combat Log[/bold red]",
            border_style="red",
            box=box.HEAVY
        )
        
        self.console.print(panel)
    
    def show_narration(self, text: str):
        """
        Display narration text in an italic styled panel.
        
        Args:
            text: Narration text
        """
        panel = Panel(
            Text(text, style="italic white"),
            title="[bold magenta]Dungeon Master[/bold magenta]",
            border_style="magenta",
            box=box.DOUBLE
        )
        
        self.console.print(panel)
    
    def show_message(self, message: str, style: str = "white"):
        """
        Display a simple message.
        
        Args:
            message: Message text
            style: Rich style string
        """
        self.console.print(message, style=style)
    
    def show_error(self, message: str):
        """
        Display an error message.
        
        Args:
            message: Error message
        """
        self.console.print(f"[bold red]Error:[/bold red] {message}")
    
    def get_action(self, valid_moves: List[str] = None) -> str:
        """
        Prompt player for an action.
        
        Args:
            valid_moves: List of valid movement directions
            
        Returns:
            Player's chosen action
        """
        if valid_moves:
            moves_str = ", ".join(valid_moves)
            prompt_text = f"\n[cyan]Actions:[/cyan] Move ({moves_str}), [I]nventory, [Save], [Q]uit\n> "
        else:
            prompt_text = "\n[cyan]Actions:[/cyan] [I]nventory, [Save], [Q]uit\n> "
        
        action = Prompt.ask(prompt_text)
        return action.strip().lower()
    
    def get_input(self, prompt_text: str) -> str:
        """
        Get generic input from the player.
        
        Args:
            prompt_text: Prompt message
            
        Returns:
            Player's input
        """
        return Prompt.ask(f"[cyan]{prompt_text}[/cyan]")
    
    def wait_for_enter(self, message: str = "Press Enter to continue..."):
        """
        Wait for player to press Enter.
        
        Args:
            message: Message to display
        """
        self.console.print(f"\n[dim]{message}[/dim]")
        input()
    
    def _create_bar(self, current: int, maximum: int, color: str = "green") -> str:
        """
        Create a visual HP/progress bar.
        
        Args:
            current: Current value
            maximum: Maximum value
            color: Bar color
            
        Returns:
            Formatted bar string
        """
        bar_length = 20
        filled = int((current / maximum) * bar_length)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        return f"[{color}]{bar}[/{color}]"
    
    def show_game_over(self, victory: bool):
        """
        Display game over screen.
        
        Args:
            victory: True if player won, False if lost
        """
        if victory:
            message = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║              ██╗   ██╗██╗ ██████╗████████╗ ██████╗ ██╗██████╗ ██╗
    ║              ██║   ██║██║██╔════╝╚══██╔══╝██╔═══██╗██║██╔══██╗██║
    ║              ██║   ██║██║██║        ██║   ██║   ██║██║██████╔╝██║
    ║              ╚██╗ ██╔╝██║██║        ██║   ██║   ██║██║██╔══██╗╚═╝
    ║               ╚████╔╝ ██║╚██████╗   ██║   ╚██████╔╝██║██║  ██║██╗
    ║                ╚═══╝  ╚═╝ ╚═════╝   ╚═╝    ╚═════╝ ╚═╝╚═╝  ╚═╝╚═╝
    ║                                                               ║
    ║        You have conquered the dungeon and defeated the        ║
    ║        Dragon Overlord! Your legend will be sung for          ║
    ║        generations to come!                                   ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
            """
            self.console.print(message, style="bold green")
        else:
            message = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║              ██████╗ ███████╗███████╗███████╗ █████╗ ████████╗
    ║              ██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗╚══██╔══╝
    ║              ██║  ██║█████╗  █████╗  █████╗  ███████║   ██║   
    ║              ██║  ██║██╔══╝  ██╔══╝  ██╔══╝  ██╔══██║   ██║   
    ║              ██████╔╝███████╗██║     ███████╗██║  ██║   ██║   
    ║              ╚═════╝ ╚══════╝╚═╝     ╚══════╝╚═╝  ╚═╝   ╚═╝   
    ║                                                               ║
    ║        You have fallen in the dungeon...                      ║
    ║        But heroes never truly die. Try again!                 ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
            """
            self.console.print(message, style="bold red")
