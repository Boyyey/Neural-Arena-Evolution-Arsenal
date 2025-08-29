# Neural Arena: Evolution Arsenal

![Neural Arena](https://img.shields.io/badge/Python-3.7%2B-blue) ![Pygame](https://img.shields.io/badge/Pygame-2.0%2B-green) ![AI](https://img.shields.io/badge/AI-Neural%20Evolution-red)

A real-time neural network evolution battle simulator where AI gladiators fight, learn, and evolve in a dynamic arena.

## 🎮 Overview

Neural Arena is an advanced simulation that combines genetic algorithms with neural networks to create evolving AI combatants. Watch as gladiators develop unique fighting styles, strategies, and special abilities through natural selection and machine learning.

## ✨ Features

- **Real-time Neural Network Evolution**: PPO-inspired learning with genetic algorithms
- **Procedural Arena Generation**: Dynamic terrain with different environmental properties
- **5 Distinct Combat Archetypes**: Berserker, Tactician, Guardian, Assassin, and Saboteur
- **Emergent Combat Tactics**: Flanking, feints, kamikaze attacks, and strategic positioning
- **Neural Network Visualization**: Watch AI decision-making in real-time during combat
- **Multiplayer Support**: Local and online deathmatch modes
- **Advanced Statistics Dashboard**: Track evolution metrics and combat performance
- **Particle Effects & Dynamic Soundscapes**: Immersive visual and audio feedback
- **Save/Load System**: Preserve your best-performing gladiators across sessions

## 🛠️ Installation

1. Ensure you have Python 3.7+ installed
2. Install required dependencies:
   ```
   pip install pygame numpy
   ```
3. Download or clone the repository
4. Run the game:
   ```
   python arena.py
   ```

## 🎯 Controls

| Key | Action |
|-----|--------|
| SPACE | Pause/Resume simulation |
| R | Reset evolution |
| S | Save best gladiator |
| L | Load best gladiator |
| M | Toggle multiplayer mode |
| 1-5 | Change gladiator archetype |
| ESC | Quit to menu |

## 🧬 Archetypes

1. **Berserker**: High damage, moderate health, specializes in aggressive attacks
2. **Tactician**: Balanced fighter with strategic positioning and trap abilities
3. **Guardian**: High health, defensive capabilities with shield special
4. **Assassin**: High speed, stealth abilities, and critical strikes
5. **Saboteur**: Area control with pulse attacks and disruption abilities

## 🔧 Configuration

The game offers extensive customization through the constants section in the code:

- Population size, mutation rates, and crossover probabilities
- Neural network architecture (input/hidden/output layers)
- Physics parameters (speed, friction, knockback)
- Visual settings and arena generation parameters

## 🎪 How It Works

1. **Initialization**: A population of gladiators with randomized neural networks is created
2. **Combat Phase**: Gladiators fight using their neural networks to make decisions
3. **Evaluation**: Performance is measured by kills, damage dealt, and survival
4. **Evolution**: Top performers are selected for reproduction with crossover and mutation
5. **Repetition**: The cycle continues across generations, refining combat strategies

## 🌐 Multiplayer

Neural Arena supports local and online multiplayer:
- Host a server to allow others to connect
- Join existing games to test your evolved gladiators
- Real-time synchronization of combat states

## 📊 Performance Metrics

The game tracks several evolution metrics:
- Average kills per generation
- Population health percentage
- Genetic diversity measurements
- Special ability usage statistics

## 🎨 Technical Details

- Built with Pygame for rendering and input handling
- Custom neural network implementation with forward propagation
- Genetic algorithm with tournament selection, crossover, and mutation
- Physics-based movement system with collision detection
- Particle system for visual effects

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs and issues
- Suggest new features or improvements
- Submit pull requests for enhancements
- Create additional archetypes or abilities

## 📜 License

This project is open source and available under the MIT License.

## 🎪 Enjoy the Arena!

Witness the emergence of complex combat strategies as your gladiators evolve across generations. Who will become the ultimate champion of the Neural Arena?

---

*"In the arena of evolution, only the smartest survive."*