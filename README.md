# AI Dungeon Master 🎮🐉

A complete terminal-based RPG game featuring procedural dungeon generation, intelligent AI combat, and dynamic narration powered by Claude AI.

## 🌟 Features

### Core Gameplay
- **8-Room Procedural Dungeons** generated using Depth-First Search (DFS) algorithm
- **Turn-Based Combat** with strategic AI opponents
- **Boss Battle** against the Dragon Overlord with advanced Minimax AI (depth=2)
- **Weighted Loot System** with four rarity tiers (Common, Uncommon, Rare, Legendary)
- **Inventory Management** with equipment bonuses and consumable items
- **Win/Lose Conditions** - defeat the boss and escape, or fall in battle

### Technical Highlights
- **DFS Dungeon Generation**: Connected graph of 8 rooms with varied types
- **NetworkX Visualization**: Color-coded dungeon maps saved as PNG
- **Minimax AI**: Boss uses 2-ply lookahead to minimize player advantage
- **Greedy AI**: Normal enemies pick highest damage moves
- **Anthropic Claude Integration**: Dynamic narration with fallback to static descriptions
- **Rich Terminal UI**: Colored ASCII art, HP bars, combat logs, styled panels

## 📋 Room Types

1. **Entrance** (1) - Starting point
2. **Combat** (3) - Random enemy encounters
3. **Treasure** (1) - Loot and gold
4. **Rest** (1) - Restore 50% HP
5. **Boss** (1) - Dragon Overlord battle
6. **Exit** (1) - Victory condition (unlocked after defeating boss)

## 🎯 Combat System

### Damage Formula
```
damage = max(1, attacker.atk - defender.def_ + random(-2, 2))
```

### Boss Moves
- **Heavy Strike**: 2.5x damage
- **Stun**: Skip player's next turn
- **Heal Self**: Restore 20% of max HP
- **Attack**: Standard damage

### AI Behavior
- **Normal Enemies**: Greedy algorithm (always attack)
- **Dragon Overlord**: Minimax depth=2 (evaluates 2 moves ahead)

## 💎 Loot System

### Rarity Weights
- **Common**: 60% (Basic weapons, armor, potions)
- **Uncommon**: 25% (Steel weapons, chainmail)
- **Rare**: 12% (Enchanted items, dragon scale armor)
- **Legendary**: 3% (Excalibur, Aegis Shield, Elixir of Life)

### Drop Rates
- Normal enemies: 70% chance to drop loot
- Boss: 100% guaranteed Legendary drop
- Treasure rooms: 1-3 items with enhanced rarity weights

## 🛠️ Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Setup

1. **Clone or download this repository**

2. **Install dependencies**
   ```bash
   cd dungeon_master
   pip install -r requirements.txt
   ```

3. **Optional: Configure Anthropic API for dynamic narration**
   ```bash
   export ANTHROPIC_API_KEY='your-api-key-here'
   ```
   
   *Note: The game works perfectly without the API key - it will use atmospheric static descriptions as fallback.*

## 🎮 How to Play

### Normal Mode
```bash
python main.py
```

### Demo Mode (Automated Playthrough)
```bash
python main.py --demo
```

### Controls
- **N/E/S/W** - Move North/East/South/West to connected rooms
- **A** - Attack (in combat)
- **I** - Open inventory and use items
- **Q** - Quit game

### Gameplay Flow

1. **Start**: Enter your hero's name
2. **Explore**: Navigate through the dungeon map
3. **Fight**: Engage in turn-based combat with enemies
4. **Loot**: Collect items and equipment to become stronger
5. **Rest**: Find rest rooms to heal
6. **Boss Fight**: Defeat the Dragon Overlord
7. **Escape**: Reach the exit to win!

## 📊 Game Stats

### Player Stats
- **HP**: 100 (health points)
- **ATK**: 15 (attack power)
- **DEF**: 8 (defense)
- **SPD**: 10 (speed - determines turn order)
- **Inventory**: 8 slots maximum

### Enemy Examples

| Enemy | HP | ATK | DEF | SPD | Type |
|-------|----|----|-----|-----|------|
| Goblin | 30 | 8 | 3 | 12 | Normal |
| Orc | 50 | 14 | 7 | 9 | Normal |
| Shadow Wraith | 45 | 18 | 4 | 14 | Normal |
| Dragon Overlord | 150 | 25 | 15 | 12 | Boss |

## 🏗️ Architecture

### Project Structure
```
dungeon_master/
├── main.py              # Game loop and entry point
├── dungeon.py           # DFS dungeon generation + NetworkX
├── combat.py            # Combat engine with AI
├── loot.py              # Weighted loot system
├── narration.py         # Anthropic API integration
├── player.py            # Player character management
├── ui.py                # Rich terminal UI
├── requirements.txt     # Dependencies
├── README.md           # This file
└── data/
    ├── enemies.json     # Enemy definitions
    ├── items.json       # Item database
    └── rooms.json       # Fallback room descriptions
```

### Key Algorithms

#### 1. DFS Dungeon Generation
```python
- Start from entrance (room 0)
- Use stack-based DFS to visit all rooms
- Randomly connect 1-2 unvisited rooms per node
- Add 10-20% extra connections for complexity
- Result: Connected graph of 8 rooms
```

#### 2. Minimax AI (Boss)
```python
def minimax(depth, maximizing):
    if depth == 0 or game_over:
        return evaluate()
    
    if maximizing:  # Boss turn
        for move in [heavy_strike, stun, heal, attack]:
            score = minimax(depth-1, False)
            best_score = max(best_score, score)
    else:  # Player turn
        score = minimax(depth-1, True)
        best_score = min(best_score, score)
    
    return best_score
```

#### 3. Weighted Loot System
```python
import random

rarities = ['Common', 'Uncommon', 'Rare', 'Legendary']
weights = [60, 25, 12, 3]

selected = random.choices(rarities, weights=weights)[0]
```

## 🎨 UI Features

### Rich Terminal Elements
- **Colored ASCII Map**: Visual dungeon layout with room types
- **HP Bars**: 
  - Green: >50% HP
  - Yellow: 25-50% HP
  - Red: <25% HP
- **Combat Logs**: Color-coded damage, healing, and loot
- **Styled Panels**: Narration, maps, stats, and inventory
- **Interactive Prompts**: Action selection and item usage

## 🧪 Testing

The demo mode provides an automated playthrough for testing:

```bash
python main.py --demo
```

This mode:
- Uses seed=42 for reproducible dungeons
- Automatically explores and fights
- Showcases all game features
- Perfect for demonstrations and debugging

## 🔧 Configuration

### API Key Setup

For dynamic narration with Claude AI:

**Linux/Mac:**
```bash
export ANTHROPIC_API_KEY='sk-ant-...'
```

**Windows (Command Prompt):**
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY='sk-ant-...'
```

**Persistent (add to ~/.bashrc or ~/.zshrc):**
```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.bashrc
source ~/.bashrc
```

### Fallback Mode

If no API key is provided, the game automatically uses atmospheric static descriptions from `data/rooms.json`. The gameplay experience remains fully functional.

## 🎓 Educational Value

This project demonstrates:

1. **Graph Algorithms**: DFS for connected graph generation
2. **Game AI**: Minimax algorithm with alpha-beta pruning potential
3. **Object-Oriented Design**: Clean separation of concerns
4. **API Integration**: Graceful fallback patterns
5. **Terminal UI**: Rich library for professional CLI interfaces
6. **Data-Driven Design**: JSON-based content management
7. **Randomization**: Weighted probability distributions

## 📝 Game Design Notes

### Balance Considerations

- **Player starts at**: 100 HP, 15 ATK, 8 DEF
- **Boss stats**: 150 HP, 25 ATK, 15 DEF (3x normal enemy)
- **Expected progression**: Find 1-2 items before boss to survive
- **Rest room**: Strategic placement for resource management
- **Inventory limit**: Forces meaningful choices

### Replay Value

- **Random dungeons**: Different layout every playthrough
- **Random encounters**: Varied enemy spawns
- **Random loot**: Different item drops
- **Strategic depth**: Multiple paths through dungeon

## 🐛 Troubleshooting

### Issue: Import errors
**Solution**: Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Anthropic API errors
**Solution**: Either:
1. Set `ANTHROPIC_API_KEY` environment variable, or
2. Ignore - game works with static fallback descriptions

### Issue: Visualization not saving
**Solution**: Ensure matplotlib is installed and you have write permissions in the directory

## 🏆 Win Conditions

1. ✅ Defeat the Dragon Overlord in the Boss room
2. ✅ Navigate to the Exit room
3. ✅ Survive with HP > 0

## 💀 Lose Condition

- Player HP reaches 0 in combat

## 🎬 Demo Mode Features

- **Seed**: 42 (reproducible layout)
- **Auto-exploration**: Visits unvisited rooms
- **Auto-combat**: Engages all enemies
- **Speed**: 1-second delays for visibility
- **Perfect for**: Demonstrations, testing, debugging

## 📜 License

This is a demonstration project created for educational purposes.

## 🙏 Credits

- **UI**: Rich library by Will McGugan
- **Graph Algorithms**: NetworkX
- **Visualization**: Matplotlib
- **AI Narration**: Anthropic Claude API
- **Game Design**: Classic dungeon crawler mechanics

---

**Enjoy your adventure! May your blade stay sharp and your HP never reach zero! ⚔️🛡️**
