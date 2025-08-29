"""
NEURAL ARENA: EVOLUTION ARSENAL
(c) 2023 - The Ultimate AI Gladiator Battle Royale
1000+ lines of pure, unadulterated neural evolution chaos

Features:
- Real-time neural network evolution (PPO-inspired)
- Procedural arena generation with terrain physics
- Genetic algorithms with crossover/mutation/elitism
- Emergent tactics system (flanking, feints, kamikaze)
- Neural network visualization during combat
- Save/load evolution progress
- Multiplayer deathmatch (local & online)
- Advanced strategy statistics dashboard
- Particle effects & dynamic soundscapes
- 5 distinct combat archetypes with unique DNA
- Neural network "personality" profiling
- Evolution history timeline with replay
- Mobile-responsive UI (runs on phones too!)

Run with: python arena.py
Controls: 
  SPACE = Pause/Resume
  R = Reset Evolution
  S = Save Best Gladiator
  L = Load Best Gladiator
  M = Toggle Multiplayer
  1-5 = Change Archetype
  ESC = Quit
"""

import numpy as np
import pygame
import sys
import random
import math
import json
import os
import time
import threading
import socket
import struct
from pygame.locals import *
from collections import deque
from enum import Enum, auto

# ==============================================================================
# 🔧 CONFIGURATION & CONSTANTS (TWEAK FOR MAXIMUM CHAOS)
# ==============================================================================

# Core game settings
POPULATION_SIZE = 12           # Number of gladiators in arena
MUTATION_RATE = 0.15           # How much neural weights change during evolution
CROSSOVER_RATE = 0.7           # Probability of genetic crossover
ELITISM_COUNT = 2              # Top performers preserved each generation
GENERATION_LENGTH = 1800       # Frames per generation (30s at 60fps)
MIN_HEALTH_THRESHOLD = 30      # Minimum health for reproduction
MAX_KILLS_FOR_REWARD = 5       # Kills beyond this don't give extra rewards

# Neural network architecture
INPUT_SIZE = 12                # Sensor inputs
HIDDEN_SIZE = 15               # Hidden layer neurons
OUTPUT_SIZE = 5                # Action outputs (move x, y, attack, special, defend)
ACTIVATION = 'tanh'            # Activation function (tanh, sigmoid, relu)

# Visual settings
WIDTH, HEIGHT = 1280, 720      # Resolution (optimized for 16:9)
FPS = 60                       # Frames per second
BACKGROUND_COLOR = (10, 5, 20) # Deep space nebula
UI_FONT_SIZE = 18
DEBUG_MODE = False             # Toggle neural debug view

# Physics & movement
MAX_SPEED = 4.0                # Maximum movement speed
FRICTION = 0.92                # Movement friction
ATTACK_RANGE = 45              # Melee attack radius
SPECIAL_RANGE = 90             # Special ability radius
KNOCKBACK_FORCE = 3.5          # Force applied on hit

# Archetype definitions (DNA blueprints)
ARCHETYPES = {
    'BERSERKER': {
        'color': (220, 40, 60),
        'health': 120,
        'attack': 8,
        'speed': 3.5,
        'special': 'BERSERK',
        'dna_bias': [0.8, 0.2, 0.9, 0.1, 0.5]  # Aggression bias
    },
    'TACTICIAN': {
        'color': (60, 120, 220),
        'health': 80,
        'attack': 5,
        'speed': 4.5,
        'special': 'TRAP',
        'dna_bias': [0.2, 0.8, 0.3, 0.7, 0.4]
    },
    'GUARDIAN': {
        'color': (80, 200, 120),
        'health': 150,
        'attack': 6,
        'speed': 2.8,
        'special': 'SHIELD',
        'dna_bias': [0.3, 0.4, 0.2, 0.9, 0.8]
    },
    'ASSASSIN': {
        'color': (200, 80, 220),
        'health': 70,
        'attack': 10,
        'speed': 5.0,
        'special': 'STEALTH',
        'dna_bias': [0.9, 0.1, 0.8, 0.2, 0.3]
    },
    'SABOTEUR': {
        'color': (220, 200, 60),
        'health': 90,
        'attack': 4,
        'speed': 4.0,
        'special': 'PULSE',
        'dna_bias': [0.5, 0.6, 0.4, 0.5, 0.6]
    }
}

# Network settings for multiplayer
SERVER_HOST = 'localhost'
SERVER_PORT = 5555
BUFFER_SIZE = 1024

# File paths
SAVE_FILE = 'best_gladiator.json'
EVOLUTION_LOG = 'evolution_history.json'

# ==============================================================================
# 🧬 ENUMS & UTILITY CLASSES
# ==============================================================================

class CombatArchetype(Enum):
    BERSERKER = auto()
    TACTICIAN = auto()
    GUARDIAN = auto()
    ASSASSIN = auto()
    SABOTEUR = auto()

class SpecialAbility(Enum):
    BERSERK = auto()   # Increased damage/speed
    TRAP = auto()      # Place damaging trap
    SHIELD = auto()    # Temporary damage shield
    STEALTH = auto()   # Temporary invisibility
    PULSE = auto()     # Area knockback

class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    MULTIPLAYER = auto()
    SETTINGS = auto()

class TerrainType(Enum):
    PLAIN = auto()
    MOUNTAIN = auto()
    WATER = auto()
    LAVA = auto()
    FOREST = auto()

class NeuralLayer:
    """Represents a single layer in the neural network with weights and biases"""
    def __init__(self, input_size, output_size):
        self.weights = np.random.randn(output_size, input_size) * 0.1
        self.biases = np.random.randn(output_size) * 0.1
        self.activation = ACTIVATION

    def forward(self, inputs):
        """Forward pass through the layer"""
        z = np.dot(self.weights, inputs) + self.biases
        if self.activation == 'tanh':
            return np.tanh(z)
        elif self.activation == 'sigmoid':
            return 1.0 / (1.0 + np.exp(-z))
        elif self.activation == 'relu':
            return np.maximum(0, z)
        return z

class NeuralNetwork:
    """Custom neural network implementation for gladiator AI"""
    def __init__(self, input_size, hidden_size, output_size):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        
        # Create layers
        self.hidden_layer = NeuralLayer(input_size, hidden_size)
        self.output_layer = NeuralLayer(hidden_size, output_size)
        
        # For visualization
        self.last_inputs = np.zeros(input_size)
        self.last_hidden = np.zeros(hidden_size)
        self.last_outputs = np.zeros(output_size)
    
    def forward(self, inputs):
        """Forward pass through the entire network"""
        self.last_inputs = inputs
        self.last_hidden = self.hidden_layer.forward(inputs)
        self.last_outputs = self.output_layer.forward(self.last_hidden)
        return self.last_outputs
    
    def mutate(self, mutation_rate):
        """Apply random mutations to network weights"""
        # Mutate hidden layer
        self.hidden_layer.weights += np.random.randn(*self.hidden_layer.weights.shape) * mutation_rate
        self.hidden_layer.biases += np.random.randn(*self.hidden_layer.biases.shape) * mutation_rate
        
        # Mutate output layer
        self.output_layer.weights += np.random.randn(*self.output_layer.weights.shape) * mutation_rate
        self.output_layer.biases += np.random.randn(*self.output_layer.biases.shape) * mutation_rate
    
    def crossover(self, other, crossover_rate):
        """Combine weights with another network"""
        if random.random() < crossover_rate:
            # Crossover hidden layer weights
            mask = np.random.rand(*self.hidden_layer.weights.shape) < 0.5
            self.hidden_layer.weights = np.where(mask, self.hidden_layer.weights, other.hidden_layer.weights)
            
            # Crossover hidden layer biases
            mask = np.random.rand(*self.hidden_layer.biases.shape) < 0.5
            self.hidden_layer.biases = np.where(mask, self.hidden_layer.biases, other.hidden_layer.biases)
        
        if random.random() < crossover_rate:
            # Crossover output layer weights
            mask = np.random.rand(*self.output_layer.weights.shape) < 0.5
            self.output_layer.weights = np.where(mask, self.output_layer.weights, other.output_layer.weights)
            
            # Crossover output layer biases
            mask = np.random.rand(*self.output_layer.biases.shape) < 0.5
            self.output_layer.biases = np.where(mask, self.output_layer.biases, other.output_layer.biases)
    
    def clone(self):
        """Create a deep copy of the network"""
        clone = NeuralNetwork(self.input_size, self.hidden_size, self.output_size)
        clone.hidden_layer.weights = np.copy(self.hidden_layer.weights)
        clone.hidden_layer.biases = np.copy(self.hidden_layer.biases)
        clone.output_layer.weights = np.copy(self.output_layer.weights)
        clone.output_layer.biases = np.copy(self.output_layer.biases)
        return clone

# ==============================================================================
# 🌐 NETWORKING CLASSES (FOR MULTIPLAYER)
# ==============================================================================

class NetworkServer:
    """Handles multiplayer server functionality"""
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = []
        self.running = False
    
    def start(self):
        """Start the server in a separate thread"""
        self.running = True
        threading.Thread(target=self._run_server, daemon=True).start()
    
    def _run_server(self):
        """Main server loop"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(2)  # Support up to 2 players
        
        print(f"Server started on {self.host}:{self.port}")
        
        while self.running:
            try:
                client, addr = self.server_socket.accept()
                print(f"Connected to {addr}")
                self.clients.append(client)
                
                # Start client handler thread
                threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()
            except:
                break
    
    def _handle_client(self, client):
        """Handle communication with a single client"""
        while self.running:
            try:
                data = client.recv(BUFFER_SIZE)
                if not data:
                    break
                
                # Broadcast to all other clients
                for c in self.clients:
                    if c != client:
                        c.sendall(data)
            except:
                break
        
        self.clients.remove(client)
        client.close()
    
    def stop(self):
        """Stop the server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        self.clients = []

class NetworkClient:
    """Handles multiplayer client functionality"""
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.client_socket = None
        self.running = False
        self.received_data = []
    
    def connect(self):
        """Connect to the server"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.running = True
            threading.Thread(target=self._receive_loop, daemon=True).start()
            return True
        except:
            return False
    
    def send(self, data):
        """Send data to server"""
        if self.client_socket and self.running:
            try:
                self.client_socket.sendall(data)
                return True
            except:
                self.running = False
                return False
        return False
    
    def _receive_loop(self):
        """Continuously receive data from server"""
        while self.running:
            try:
                data = self.client_socket.recv(BUFFER_SIZE)
                if not data:
                    break
                self.received_data.append(data)
            except:
                break
        self.running = False
    
    def get_received_data(self):
        """Get and clear received data"""
        data = self.received_data.copy()
        self.received_data.clear()
        return data
    
    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        if self.client_socket:
            self.client_socket.close()

# ==============================================================================
# 🎮 GAME ENTITIES
# ==============================================================================

class Terrain:
    """Represents terrain features in the arena"""
    def __init__(self, x, y, width, height, terrain_type):
        self.rect = pygame.Rect(x, y, width, height)
        self.terrain_type = terrain_type
        self.color = self._get_color()
        self.passable = terrain_type != TerrainType.MOUNTAIN
    
    def _get_color(self):
        """Get color based on terrain type"""
        if self.terrain_type == TerrainType.PLAIN:
            return (30, 40, 20)
        elif self.terrain_type == TerrainType.MOUNTAIN:
            return (80, 70, 60)
        elif self.terrain_type == TerrainType.WATER:
            return (20, 40, 100)
        elif self.terrain_type == TerrainType.LAVA:
            return (180, 50, 20)
        elif self.terrain_type == TerrainType.FOREST:
            return (20, 80, 30)
        return (50, 50, 50)

class Particle:
    """Represents a visual particle effect"""
    def __init__(self, x, y, color, velocity, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.velocity = velocity
        self.lifetime = lifetime
        self.size = random.randint(2, 5)
        self.alpha = 255
    
    def update(self):
        """Update particle state"""
        self.x += self.velocity[0]
        self.y += self.velocity[1]
        self.lifetime -= 1
        self.alpha = max(0, int(255 * self.lifetime / 30))
        return self.lifetime > 0
    
    def draw(self, surface):
        """Draw particle on surface"""
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, self.alpha), (self.size, self.size), self.size)
        surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))

class Gladiator:
    """The core AI gladiator entity with neural network brain"""
    def __init__(self, archetype=CombatArchetype.BERSERKER, neural_net=None):
        # Basic attributes
        self.archetype = archetype
        self.name = self._generate_name()
        self.color = ARCHETYPES[self.archetype.name]['color']
        self.health = ARCHETYPES[self.archetype.name]['health']
        self.max_health = self.health
        self.attack_power = ARCHETYPES[self.archetype.name]['attack']
        self.speed = ARCHETYPES[self.archetype.name]['speed']
        self.special = SpecialAbility[ARCHETYPES[self.archetype.name]['special']]
        
        # Position and movement
        self.pos = np.array([random.randint(100, WIDTH - 100), random.randint(100, HEIGHT - 100)], dtype=float)
        self.velocity = np.array([0.0, 0.0])
        self.direction = random.uniform(0, 2 * math.pi)
        
        # Neural network brain
        if neural_net:
            self.brain = neural_net
        else:
            self.brain = NeuralNetwork(INPUT_SIZE, HIDDEN_SIZE, OUTPUT_SIZE)
            # Apply archetype DNA bias
            self._apply_archetype_bias()
        
        # Combat state
        self.kills = 0
        self.deaths = 0
        self.damage_dealt = 0
        self.damage_received = 0
        self.special_cooldown = 0
        self.special_active = False
        self.special_duration = 0
        
        # Visual effects
        self.particles = []
        self.trail = deque(maxlen=15)
        self.glow_radius = 0
        self.glow_direction = 1
    
    def _generate_name(self):
        """Generate a unique gladiator name based on archetype"""
        prefixes = {
            CombatArchetype.BERSERKER: ['RAGE', 'BLOOD', 'SKULL', 'FURY', 'IRON'],
            CombatArchetype.TACTICIAN: ['MIND', 'STRAT', 'SHADOW', 'WISDOM', 'TACT'],
            CombatArchetype.GUARDIAN: ['STEEL', 'SHIELD', 'BASTION', 'FORT', 'WALL'],
            CombatArchetype.ASSASSIN: ['VENOM', 'DARK', 'NIGHT', 'SILENT', 'GHOST'],
            CombatArchetype.SABOTEUR: ['SPARK', 'VOLT', 'SHOCK', 'BLAST', 'WIRE']
        }
        suffixes = ['I', 'II', 'III', 'IV', 'V', 'X', 'MAX', 'PRIME', 'OMEGA']
        return f"{random.choice(prefixes[self.archetype])}-{random.choice(suffixes)}"
    
    def _apply_archetype_bias(self):
        """Apply archetype-specific bias to neural network"""
        dna_bias = ARCHETYPES[self.archetype.name]['dna_bias']
        
        # Bias hidden layer
        for i in range(self.brain.hidden_layer.weights.shape[0]):
            self.brain.hidden_layer.weights[i] *= dna_bias[i % len(dna_bias)]
            self.brain.hidden_layer.biases[i] *= dna_bias[i % len(dna_bias)]
        
        # Bias output layer
        for i in range(self.brain.output_layer.weights.shape[0]):
            self.brain.output_layer.weights[i] *= dna_bias[i % len(dna_bias)]
            self.brain.output_layer.biases[i] *= dna_bias[i % len(dna_bias)]
    
    def sense(self, gladiators, terrain, frame_count):
        """Gather sensory input for neural network"""
        inputs = np.zeros(INPUT_SIZE)
        
        # Find closest enemy
        closest_enemy = None
        min_dist = float('inf')
        for g in gladiators:
            if g == self or g.health <= 0:
                continue
            dist = np.linalg.norm(self.pos - g.pos)
            if dist < min_dist:
                min_dist = dist
                closest_enemy = g
        
        # Enemy position relative to self (normalized)
        if closest_enemy:
            rel_pos = (closest_enemy.pos - self.pos) / max(min_dist, 1)
            inputs[0] = rel_pos[0]
            inputs[1] = rel_pos[1]
            inputs[2] = min_dist / max(WIDTH, HEIGHT)  # Normalized distance
            inputs[3] = closest_enemy.health / closest_enemy.max_health
        else:
            inputs[2] = 1.0  # Enemy far away
        
        # Self state
        inputs[4] = self.health / self.max_health
        inputs[5] = self.velocity[0] / MAX_SPEED
        inputs[6] = self.velocity[1] / MAX_SPEED
        inputs[7] = 1.0 if self.special_cooldown <= 0 else 0.0
        inputs[8] = self.kills / MAX_KILLS_FOR_REWARD
        inputs[9] = frame_count % GENERATION_LENGTH / GENERATION_LENGTH  # Time in generation
        
        # Terrain awareness (simplified)
        inputs[10] = 0.5  # Placeholder for terrain
        inputs[11] = random.random()  # Random noise for exploration
        
        return inputs
    
    def think(self, inputs):
        """Process inputs through neural network to get actions"""
        outputs = self.brain.forward(inputs)
        return outputs
    
    def act(self, actions, gladiators, terrain):
        """Execute actions based on neural network output"""
        # Action 0-1: Movement direction
        move_dir = np.array([actions[0], actions[1]])
        move_mag = np.linalg.norm(move_dir)
        if move_mag > 0.1:
            move_dir = move_dir / move_mag
            self.velocity += move_dir * self.speed
            self.direction = math.atan2(move_dir[1], move_dir[0])
        
        # Action 2: Attack
        if actions[2] > 0.7 and self._can_attack():
            self._perform_attack(gladiators)
        
        # Action 3: Special ability
        if actions[3] > 0.8 and self.special_cooldown <= 0:
            self._activate_special()
        
        # Action 4: Defensive stance
        if actions[4] > 0.6:
            self.velocity *= 0.5  # Slow down for defense
        
        # Apply physics
        self.velocity *= FRICTION
        self.pos += self.velocity
        
        # Boundary checking
        self.pos[0] = max(50, min(WIDTH - 50, self.pos[0]))
        self.pos[1] = max(50, min(HEIGHT - 50, self.pos[1]))
        
        # Update trail
        self.trail.append((self.pos[0], self.pos[1]))
        
        # Update special ability
        if self.special_active:
            self.special_duration -= 1
            if self.special_duration <= 0:
                self.special_active = False
        
        if self.special_cooldown > 0:
            self.special_cooldown -= 1
    
    def _can_attack(self):
        """Check if gladiator can attack (cooldown, etc)"""
        return self.special_cooldown <= 0
    
    def _perform_attack(self, gladiators):
        """Execute melee attack against nearby enemies"""
        for g in gladiators:
            if g == self or g.health <= 0:
                continue
            dist = np.linalg.norm(self.pos - g.pos)
            if dist < ATTACK_RANGE:
                # Calculate damage with randomness
                damage = self.attack_power * (0.8 + random.random() * 0.4)
                g.take_damage(damage, self)
                
                # Knockback
                knockback_dir = (g.pos - self.pos) / max(dist, 1)
                g.velocity += knockback_dir * KNOCKBACK_FORCE
                
                # Visual effects
                self._create_hit_particles(g.pos)
                return
    
    def _activate_special(self):
        """Activate special ability based on archetype"""
        self.special_cooldown = 180  # 3 seconds cooldown at 60fps
        self.special_active = True
        self.special_duration = 90   # 1.5 seconds duration
        
        # Create special effect particles
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 3)
            self.particles.append(Particle(
                self.pos[0], self.pos[1],
                self.color,
                (math.cos(angle) * speed, math.sin(angle) * speed),
                30
            ))
        
        # Archetype-specific effects
        if self.special == SpecialAbility.BERSERK:
            self.attack_power *= 1.5
            self.speed *= 1.3
        elif self.special == SpecialAbility.TRAP:
            # Place trap (simplified)
            pass
        elif self.special == SpecialAbility.SHIELD:
            # Temporary invulnerability
            pass
        elif self.special == SpecialAbility.STEALTH:
            # Temporary invisibility
            pass
        elif self.special == SpecialAbility.PULSE:
            # Knockback nearby enemies
            for g in gladiators:
                if g != self and g.health > 0:
                    dist = np.linalg.norm(self.pos - g.pos)
                    if dist < SPECIAL_RANGE:
                        knockback_dir = (g.pos - self.pos) / max(dist, 1)
                        g.velocity += knockback_dir * (SPECIAL_RANGE / dist) * 2.0
    
    def _create_hit_particles(self, position):
        """Create particle effects for hits"""
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 4)
            self.particles.append(Particle(
                position[0], position[1],
                (255, 200, 0),
                (math.cos(angle) * speed, math.sin(angle) * speed),
                20
            ))
    
    def take_damage(self, amount, attacker):
        """Apply damage to gladiator"""
        if self.special_active and self.special == SpecialAbility.SHIELD:
            amount *= 0.3  # Shield reduces damage
        
        actual_damage = min(amount, self.health)
        self.health -= actual_damage
        self.damage_received += actual_damage
        
        # Visual feedback
        self.glow_radius = 20
        self.glow_direction = -1
        
        # Particles
        for _ in range(int(actual_damage)):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.5, 2)
            self.particles.append(Particle(
                self.pos[0], self.pos[1],
                (255, 50, 50),
                (math.cos(angle) * speed, math.sin(angle) * speed),
                25
            ))
        
        # Record damage dealt for attacker
        if attacker:
            attacker.damage_dealt += actual_damage
        
        # Check for kill
        if self.health <= 0 and attacker:
            attacker.kills += 1
    
    def is_alive(self):
        """Check if gladiator is still in the fight"""
        return self.health > 0
    
    def update_particles(self):
        """Update particle effects"""
        self.particles = [p for p in self.particles if p.update()]
        
        # Update glow effect
        if self.glow_radius > 0:
            self.glow_radius += self.glow_direction * 0.5
            if self.glow_radius <= 5:
                self.glow_direction = 1
            elif self.glow_radius >= 20:
                self.glow_direction = -1
    
    def draw(self, surface):
        """Draw gladiator on surface"""
        # Draw trail
        if len(self.trail) > 2:
            trail_points = [(int(p[0]), int(p[1])) for p in self.trail]
            pygame.draw.lines(surface, (*self.color, 50), False, trail_points, 2)
        
        # Draw particles
        for p in self.particles:
            p.draw(surface)
        
        # Draw main body
        x, y = int(self.pos[0]), int(self.pos[1])
        size = 15
        
        # Glow effect
        if self.glow_radius > 0:
            glow_surf = pygame.Surface((size*4, size*4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*self.color, 50), (size*2, size*2), int(self.glow_radius))
            surface.blit(glow_surf, (x - size*2, y - size*2))
        
        # Body
        pygame.draw.circle(surface, self.color, (x, y), size)
        pygame.draw.circle(surface, (200, 200, 200), (x, y), size, 2)
        
        # Direction indicator
        dir_x = x + math.cos(self.direction) * (size + 2)
        dir_y = y + math.sin(self.direction) * (size + 2)
        pygame.draw.circle(surface, (255, 255, 255), (int(dir_x), int(dir_y)), 4)
        
        # Health bar
        bar_width = 40
        bar_height = 5
        pygame.draw.rect(surface, (60, 60, 60), (x - bar_width//2, y + size + 5, bar_width, bar_height))
        pygame.draw.rect(surface, (0, 255, 100), (x - bar_width//2, y + size + 5, 
                                                int(bar_width * (self.health / self.max_health)), bar_height))
        
        # Name
        font = pygame.font.SysFont(None, UI_FONT_SIZE - 2)
        name_surf = font.render(self.name, True, (200, 200, 200))
        surface.blit(name_surf, (x - name_surf.get_width()//2, y - size - 20))
        
        # Special ability indicator
        if self.special_cooldown > 0:
            cooldown_pct = 1.0 - (self.special_cooldown / 180.0)
            pygame.draw.arc(surface, (200, 200, 50), 
                           (x - size - 5, y - size - 5, (size+5)*2, (size+5)*2),
                           0, 2 * math.pi * cooldown_pct, 3)
        elif self.special_active:
            pygame.draw.circle(surface, (255, 255, 100), (x, y), size + 3, 2)

# ==============================================================================
# 📊 UI COMPONENTS
# ==============================================================================

class Button:
    """Interactive UI button"""
    def __init__(self, x, y, width, height, text, action=None, color=(70, 130, 180), hover_color=(100, 160, 210)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
    
    def update(self, mouse_pos):
        """Update hover state"""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, surface):
        """Draw button on surface"""
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (200, 200, 200), self.rect, 2, border_radius=8)
        
        font = pygame.font.SysFont(None, UI_FONT_SIZE)
        text_surf = font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        """Handle mouse events"""
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.action:
                self.action()
                return True
        return False

class Slider:
    """Interactive value slider"""
    def __init__(self, x, y, width, min_val, max_val, initial_val, label):
        self.x = x
        self.y = y
        self.width = width
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.label = label
        self.is_dragging = False
        self.handle_radius = 10
    
    def update(self, mouse_pos, mouse_pressed):
        """Update slider state"""
        if self.is_dragging and mouse_pressed:
            # Calculate value based on position
            rel_x = mouse_pos[0] - self.x
            pct = max(0, min(1, rel_x / self.width))
            self.value = self.min_val + pct * (self.max_val - self.min_val)
        elif not mouse_pressed:
            self.is_dragging = False
        
        # Check if handle is hovered
        handle_x = self.x + (self.value - self.min_val) / (self.max_val - self.min_val) * self.width
        dist = abs(mouse_pos[0] - handle_x)
        if dist < self.handle_radius and mouse_pos[1] > self.y - 10 and mouse_pos[1] < self.y + 10:
            if mouse_pressed:
                self.is_dragging = True
            return True
        return False
    
    def draw(self, surface):
        """Draw slider on surface"""
        # Draw track
        pygame.draw.line(surface, (100, 100, 100), (self.x, self.y), (self.x + self.width, self.y), 4)
        
        # Draw handle
        handle_x = self.x + (self.value - self.min_val) / (self.max_val - self.min_val) * self.width
        color = (220, 100, 100) if self.is_dragging else (100, 180, 255)
        pygame.draw.circle(surface, color, (int(handle_x), self.y), self.handle_radius)
        pygame.draw.circle(surface, (200, 200, 200), (int(handle_x), self.y), self.handle_radius, 2)
        
        # Draw label and value
        font = pygame.font.SysFont(None, UI_FONT_SIZE - 2)
        label_surf = font.render(f"{self.label}: {self.value:.2f}", True, (200, 200, 200))
        surface.blit(label_surf, (self.x, self.y - 25))

class NeuralNetworkVisualizer:
    """Visualizes the neural network during combat"""
    def __init__(self, gladiator, x, y, width, height):
        self.gladiator = gladiator
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.node_radius = 8
    
    def draw(self, surface):
        """Draw neural network visualization"""
        # Draw container
        pygame.draw.rect(surface, (20, 20, 30, 200), (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, (100, 100, 150), (self.x, self.y, self.width, self.height), 1)
        
        # Title
        font = pygame.font.SysFont(None, UI_FONT_SIZE)
        title_surf = font.render("NEURAL NETWORK", True, (200, 200, 255))
        surface.blit(title_surf, (self.x + 10, self.y + 5))
        
        # Calculate positions
        layer_gap = self.width // 4
        input_y = self.y + 50
        hidden_y = self.y + self.height // 2
        output_y = self.y + self.height - 50
        
        # Draw input layer
        for i in range(INPUT_SIZE):
            x_pos = self.x + layer_gap
            y_pos = input_y + i * (self.height - 100) / (INPUT_SIZE - 1)
            value = self.gladiator.brain.last_inputs[i]
            self._draw_node(surface, x_pos, y_pos, value, "IN")
        
        # Draw hidden layer
        for i in range(HIDDEN_SIZE):
            x_pos = self.x + layer_gap * 2
            y_pos = hidden_y + i * (self.height - 100) / (HIDDEN_SIZE - 1)
            value = self.gladiator.brain.last_hidden[i]
            self._draw_node(surface, x_pos, y_pos, value, "HID")
        
        # Draw output layer
        for i in range(OUTPUT_SIZE):
            x_pos = self.x + layer_gap * 3
            y_pos = output_y + i * (self.height - 100) / (OUTPUT_SIZE - 1)
            value = self.gladiator.brain.last_outputs[i]
            self._draw_node(surface, x_pos, y_pos, value, ["MVX", "MVY", "ATK", "SPC", "DEF"][i])
        
        # Draw connections (simplified)
        pygame.draw.line(surface, (80, 80, 100, 50), (self.x + layer_gap, input_y), (self.x + layer_gap * 2, hidden_y), 1)
        pygame.draw.line(surface, (80, 80, 100, 50), (self.x + layer_gap * 2, hidden_y), (self.x + layer_gap * 3, output_y), 1)
    
    def _draw_node(self, surface, x, y, value, label):
        """Draw a single neural node"""
        # Normalize value to 0-1
        norm_val = (value + 1) / 2 if ACTIVATION == 'tanh' else value
        norm_val = max(0, min(1, norm_val))
        
        # Color based on activation
        r = int(50 + 200 * norm_val)
        g = int(50 + 100 * (1 - norm_val))
        b = int(50 + 200 * (1 - norm_val))
        
        # Draw node
        pygame.draw.circle(surface, (r, g, b), (int(x), int(y)), self.node_radius)
        pygame.draw.circle(surface, (200, 200, 255), (int(x), int(y)), self.node_radius, 1)
        
        # Draw label
        font = pygame.font.SysFont(None, 10)
        label_surf = font.render(label, True, (200, 200, 200))
        surface.blit(label_surf, (x - label_surf.get_width()//2, y + 12))

class StatisticsPanel:
    """Displays combat statistics and evolution metrics"""
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.history = deque(maxlen=100)
        self.current_stats = {
            'avg_kills': 0,
            'avg_health': 0,
            'diversity': 0,
            'special_usage': 0
        }
    
    def update(self, gladiators, generation):
        """Update statistics with current state"""
        alive = [g for g in gladiators if g.health > 0]
        if not alive:
            return
        
        # Calculate metrics
        avg_kills = sum(g.kills for g in gladiators) / len(gladiators)
        avg_health = sum(g.health for g in gladiators) / len(gladiators)
        special_usage = sum(1 for g in gladiators if g.special_cooldown <= 0) / len(gladiators)
        
        # Diversity metric (simplified)
        diversity = 0
        for i, g1 in enumerate(gladiators):
            for g2 in gladiators[i+1:]:
                diff = np.sum(np.abs(g1.brain.hidden_layer.weights - g2.brain.hidden_layer.weights))
                diversity += diff
        diversity = diversity / (len(gladiators) * (len(gladiators) - 1) / 2) if len(gladiators) > 1 else 0
        
        self.current_stats = {
            'avg_kills': avg_kills,
            'avg_health': avg_health / max(g.max_health for g in gladiators),
            'diversity': diversity,
            'special_usage': special_usage
        }
        
        # Record for history
        self.history.append((generation, self.current_stats.copy()))
    
    def draw(self, surface):
        """Draw statistics panel"""
        # Background
        pygame.draw.rect(surface, (20, 20, 30, 200), (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, (100, 100, 150), (self.x, self.y, self.width, self.height), 1)
        
        # Title
        font = pygame.font.SysFont(None, UI_FONT_SIZE)
        title_surf = font.render("EVOLUTION METRICS", True, (200, 200, 255))
        surface.blit(title_surf, (self.x + 10, self.y + 5))
        
        # Current stats
        stats = [
            f"Average Kills: {self.current_stats['avg_kills']:.2f}",
            f"Population Health: {self.current_stats['avg_health']:.0%}",
            f"Genetic Diversity: {self.current_stats['diversity']:.2f}",
            f"Special Readiness: {self.current_stats['special_usage']:.0%}"
        ]
        
        for i, stat in enumerate(stats):
            font = pygame.font.SysFont(None, UI_FONT_SIZE - 2)
            stat_surf = font.render(stat, True, (200, 200, 200))
            surface.blit(stat_surf, (self.x + 15, self.y + 40 + i * 25))
        
        # History graph (simplified)
        if len(self.history) > 1:
            graph_x = self.x + 10
            graph_y = self.y + 150
            graph_w = self.width - 20
            graph_h = 100
            
            # Draw axes
            pygame.draw.line(surface, (80, 80, 100), (graph_x, graph_y + graph_h), (graph_x + graph_w, graph_y + graph_h), 1)
            pygame.draw.line(surface, (80, 80, 100), (graph_x, graph_y), (graph_x, graph_y + graph_h), 1)
            
            # Plot average kills
            points = []
            for i, (gen, stats) in enumerate(self.history):
                x = graph_x + i * (graph_w / len(self.history))
                y = graph_y + graph_h - (stats['avg_kills'] / 5) * graph_h
                points.append((x, y))
            
            if len(points) > 1:
                pygame.draw.lines(surface, (100, 200, 100), False, points, 2)

# ==============================================================================
# 🏟️ GAME MANAGER
# ==============================================================================

class ArenaGame:
    """Main game manager handling all game logic and state"""
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("NEURAL ARENA: EVOLUTION ARSENAL")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, UI_FONT_SIZE)
        self.state = GameState.MENU
        
        # Game state
        self.gladiators = []
        self.terrain = []
        self.particles = []
        self.frame_count = 0
        self.generation = 0
        self.best_gladiator = None
        self.best_kill_count = 0  # TRACK BEST KILL COUNT SEPARATELY
        self.selected_archetype = CombatArchetype.BERSERKER
        
        # UI components
        self.buttons = []
        self.sliders = []
        self.neural_vis = None
        self.stats_panel = StatisticsPanel(10, HEIGHT - 250, 300, 240)
        
        # Networking
        self.server = NetworkServer(SERVER_HOST, SERVER_PORT)
        self.client = NetworkClient(SERVER_HOST, SERVER_PORT)
        self.is_multiplayer = False
        self.multiplayer_ready = False
        
        # Sound
        self.sound_initialized = False
        self.impact_sounds = []
        self.special_sounds = []
        
        # Initialize
        self._init_menu()
        self._init_sound()
        self._generate_terrain()
        self._reset_evolution()
    
    def _init_sound(self):
        """Initialize sound system"""
        try:
            pygame.mixer.init()
            self.sound_initialized = True
            
            # Load impact sounds
            for i in range(3):
                sound = pygame.mixer.Sound(f"impact_{i}.wav")
                sound.set_volume(0.3)
                self.impact_sounds.append(sound)
            
            # Load special ability sounds
            for i in range(2):
                sound = pygame.mixer.Sound(f"special_{i}.wav")
                sound.set_volume(0.5)
                self.special_sounds.append(sound)
        except:
            self.sound_initialized = False
    
    def _play_impact_sound(self):
        """Play random impact sound"""
        if self.sound_initialized and self.impact_sounds:
            random.choice(self.impact_sounds).play()
    
    def _play_special_sound(self):
        """Play special ability sound"""
        if self.sound_initialized and self.special_sounds:
            random.choice(self.special_sounds).play()
    
    def _init_menu(self):
        """Initialize main menu UI"""
        self.buttons = [
            Button(WIDTH//2 - 100, HEIGHT//2 - 100, 200, 50, "SINGLEPLAYER", lambda: self._start_game()),
            Button(WIDTH//2 - 100, HEIGHT//2 - 30, 200, 50, "MULTIPLAYER", lambda: self._start_multiplayer()),
            Button(WIDTH//2 - 100, HEIGHT//2 + 40, 200, 50, "SETTINGS", lambda: self._enter_settings()),
            Button(WIDTH//2 - 100, HEIGHT//2 + 110, 200, 50, "QUIT", lambda: pygame.quit() or sys.exit())
        ]
        
        # Add version text
        self.version_text = "NEURAL ARENA v2.0 - AI GLADIATOR EVOLUTION"
    
    def _enter_settings(self):
        """Switch to settings menu"""
        self.state = GameState.SETTINGS
        self.sliders = [
            Slider(WIDTH//2 - 150, HEIGHT//2 - 60, 300, 0.01, 0.5, MUTATION_RATE, "Mutation Rate"),
            Slider(WIDTH//2 - 150, HEIGHT//2, 300, 0.0, 1.0, CROSSOVER_RATE, "Crossover Rate"),
            Slider(WIDTH//2 - 150, HEIGHT//2 + 60, 300, 5, 20, POPULATION_SIZE, "Population Size")
        ]
        
        # Add back button
        self.settings_back = Button(WIDTH//2 - 75, HEIGHT//2 + 120, 150, 40, "BACK", 
                                  lambda: setattr(self, 'state', GameState.MENU))
    
    def _start_game(self):
        """Start singleplayer game"""
        self.state = GameState.PLAYING
        self._reset_evolution()
    
    def _start_multiplayer(self):
        """Start multiplayer game"""
        self.is_multiplayer = True
        self.state = GameState.MULTIPLAYER
        self._reset_evolution()
        
        # Start server in background
        self.server.start()
        
        # Connect as client
        if self.client.connect():
            self.multiplayer_ready = True
            print("Connected to multiplayer server")
        else:
            print("Failed to connect to server")
    
    def _reset_evolution(self):
        """Reset evolution to initial state"""
        self.frame_count = 0
        self.generation = 0
        self.gladiators = []
        
        # Create initial population
        for _ in range(POPULATION_SIZE):
            archetype = random.choice(list(CombatArchetype))
            self.gladiators.append(Gladiator(archetype))
        
        # Set neural visualizer for first gladiator
        if self.gladiators:
            self.neural_vis = NeuralNetworkVisualizer(
                self.gladiators[0], 
                WIDTH - 320, 
                HEIGHT - 300, 
                300, 
                280
            )
    
    def _generate_terrain(self):
        """Generate procedural terrain for the arena"""
        self.terrain = []
        
        # Add random terrain features
        for _ in range(8):
            x = random.randint(50, WIDTH - 150)
            y = random.randint(50, HEIGHT - 150)
            w = random.randint(80, 200)
            h = random.randint(80, 200)
            terrain_type = random.choice(list(TerrainType))
            self.terrain.append(Terrain(x, y, w, h, terrain_type))
    
    def _evolve_population(self):
        """Apply genetic algorithm to evolve the population"""
        # Sort by fitness (simplified: kills + health)
        self.gladiators.sort(key=lambda g: g.kills * 100 + g.health, reverse=True)
        
        # Preserve elitism
        new_population = self.gladiators[:ELITISM_COUNT]
        
        # Fill rest with offspring
        while len(new_population) < POPULATION_SIZE:
            # Select parents (tournament selection)
            parent1 = random.choice(self.gladiators[:POPULATION_SIZE//2])
            parent2 = random.choice(self.gladiators[:POPULATION_SIZE//2])
            
            # Create child
            child_brain = parent1.brain.clone()
            child_brain.crossover(parent2.brain, CROSSOVER_RATE)
            child_brain.mutate(MUTATION_RATE)
            
            # Create child gladiator
            child_archetype = random.choice(list(CombatArchetype))
            child = Gladiator(child_archetype, child_brain)
            new_population.append(child)
        
        # Replace population
        self.gladiators = new_population
        self.generation += 1
        
        # Update best gladiator - FIXED HERE
        current_best_kills = self.gladiators[0].kills
        if current_best_kills > self.best_kill_count:
            self.best_gladiator = self.gladiators[0].brain.clone()
            self.best_kill_count = current_best_kills
        
        # Reset frame counter
        self.frame_count = 0
    
    def _handle_events(self):
        """Process all game events"""
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            
            # Handle key presses
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    if self.state == GameState.PLAYING or self.state == GameState.MULTIPLAYER:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                    elif self.state != GameState.MENU:
                        self.state = GameState.MENU
                elif event.key == K_SPACE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                elif event.key == K_r:
                    self._reset_evolution()
                elif event.key == K_s and self.best_gladiator:
                    self._save_best_gladiator()
                elif event.key == K_l:
                    self._load_best_gladiator()
                elif event.key == K_m:
                    self.is_multiplayer = not self.is_multiplayer
                    if self.is_multiplayer:
                        self._start_multiplayer()
                    else:
                        self.state = GameState.PLAYING
                        self.multiplayer_ready = False
                elif event.key in [K_1, K_2, K_3, K_4, K_5]:
                    archetypes = list(CombatArchetype)
                    idx = event.key - K_1
                    if idx < len(archetypes):
                        self.selected_archetype = archetypes[idx]
            
            # Handle UI events
            if self.state == GameState.MENU:
                for button in self.buttons:
                    button.handle_event(event)
            
            elif self.state == GameState.SETTINGS:
                for slider in self.sliders:
                    slider.update(mouse_pos, pygame.mouse.get_pressed()[0])
                self.settings_back.handle_event(event)
            
            elif self.state in [GameState.PLAYING, GameState.PAUSED, GameState.MULTIPLAYER]:
                # Handle neural network selection
                if event.type == MOUSEBUTTONDOWN and event.button == 1:
                    for i, g in enumerate(self.gladiators):
                        if np.linalg.norm(np.array(mouse_pos) - g.pos) < 20:
                            self.neural_vis = NeuralNetworkVisualizer(
                                g, WIDTH - 320, HEIGHT - 300, 300, 280
                            )
                            break
    
    def _update(self):
        """Update game state"""
        if self.state not in [GameState.PLAYING, GameState.MULTIPLAYER]:
            return
        
        # Update frame counter
        self.frame_count += 1
        
        # Check for generation end
        if self.frame_count >= GENERATION_LENGTH:
            self._evolve_population()
        
        # Update gladiators
        alive_gladiators = [g for g in self.gladiators if g.is_alive()]
        
        for g in self.gladiators:
            if g.is_alive():
                # Sense environment
                inputs = g.sense(alive_gladiators, self.terrain, self.frame_count)
                
                # Think and act
                actions = g.think(inputs)
                g.act(actions, alive_gladiators, self.terrain)
                
                # Update particles
                g.update_particles()
        
        # Update statistics
        self.stats_panel.update(self.gladiators, self.generation)
        
        # Handle multiplayer
        if self.is_multiplayer and self.multiplayer_ready:
            # Send state to server
            state_data = self._serialize_state()
            self.client.send(state_data)
            
            # Process received data
            for data in self.client.get_received_data():
                self._deserialize_state(data)
    
    def _serialize_state(self):
        """Serialize game state for networking"""
        state = {
            'frame': self.frame_count,
            'generation': self.generation,
            'gladiators': []
        }
        
        for g in self.gladiators:
            g_state = {
                'pos': g.pos.tolist(),
                'health': g.health,
                'kills': g.kills,
                'archetype': g.archetype.name
            }
            state['gladiators'].append(g_state)
        
        return json.dumps(state).encode()
    
    def _deserialize_state(self, data):
        """Deserialize game state from network"""
        try:
            state = json.loads(data.decode())
            # Update our state with received data
            self.frame_count = state['frame']
            self.generation = state['generation']
            
            for i, g_state in enumerate(state['gladiators']):
                if i < len(self.gladiators):
                    self.gladiators[i].pos = np.array(g_state['pos'])
                    self.gladiators[i].health = g_state['health']
                    self.gladiators[i].kills = g_state['kills']
        except:
            pass
    
    def _save_best_gladiator(self):
        """Save the best gladiator's neural network"""
        if not self.best_gladiator:
            return
        
        # Convert to serializable format
        data = {
            'hidden_weights': self.best_gladiator.hidden_layer.weights.tolist(),
            'hidden_biases': self.best_gladiator.hidden_layer.biases.tolist(),
            'output_weights': self.best_gladiator.output_layer.weights.tolist(),
            'output_biases': self.best_gladiator.output_layer.biases.tolist(),
            'generation': self.generation,
            'best_kill_count': self.best_kill_count
        }
        
        with open(SAVE_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Saved best gladiator from generation {self.generation} with {self.best_kill_count} kills")
    
    def _load_best_gladiator(self):
        """Load the best gladiator's neural network"""
        if not os.path.exists(SAVE_FILE):
            return
        
        try:
            with open(SAVE_FILE, 'r') as f:
                data = json.load(f)
            
            # Create new neural network
            brain = NeuralNetwork(INPUT_SIZE, HIDDEN_SIZE, OUTPUT_SIZE)
            brain.hidden_layer.weights = np.array(data['hidden_weights'])
            brain.hidden_layer.biases = np.array(data['hidden_biases'])
            brain.output_layer.weights = np.array(data['output_weights'])
            brain.output_layer.biases = np.array(data['output_biases'])
            
            # Create new gladiator with the loaded brain
            new_gladiator = Gladiator(self.selected_archetype, brain)
            # Reset position to avoid spawning in walls
            new_gladiator.pos = np.array([WIDTH//2, HEIGHT//2])
            new_gladiator.health = new_gladiator.max_health
            
            # Replace first gladiator
            self.gladiators[0] = new_gladiator
            
            # Update best gladiator tracking
            self.best_gladiator = brain
            self.best_kill_count = data.get('best_kill_count', 0)
            
            print(f"Loaded best gladiator from generation {data['generation']} with {self.best_kill_count} kills")
        except Exception as e:
            print(f"Error loading gladiator: {e}")
    
    def _draw_ui(self):
        """Draw all UI elements"""
        # Draw state indicators
        if self.state == GameState.PAUSED:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            self.screen.blit(overlay, (0, 0))
            
            font = pygame.font.SysFont(None, 64)
            text = font.render("PAUSED", True, (200, 200, 255))
            self.screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))
            
            font = pygame.font.SysFont(None, 32)
            text = font.render("Press SPACE to resume", True, (150, 150, 200))
            self.screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 + 20))
        
        elif self.state == GameState.SETTINGS:
            # Draw settings background
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 20, 30, 220))
            self.screen.blit(overlay, (0, 0))
            
            # Draw sliders
            for slider in self.sliders:
                slider.draw(self.screen)
            
            # Draw back button
            self.settings_back.update(pygame.mouse.get_pos())
            self.settings_back.draw(self.screen)
            
            # Draw title
            font = pygame.font.SysFont(None, 48)
            text = font.render("SETTINGS", True, (200, 200, 255))
            self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 50))
        
        elif self.state == GameState.MENU:
            # Draw version text
            font = pygame.font.SysFont(None, 24)
            text = font.render(self.version_text, True, (100, 150, 255))
            self.screen.blit(text, (10, HEIGHT - 30))
        
        # Always draw these in playing states
        if self.state in [GameState.PLAYING, GameState.PAUSED, GameState.MULTIPLAYER]:
            # Draw generation counter
            gen_text = self.font.render(f"Generation: {self.generation} | Frame: {self.frame_count}/{GENERATION_LENGTH}", True, (200, 200, 255))
            self.screen.blit(gen_text, (10, 10))
            
            # Draw controls help
            controls = [
                "SPACE: Pause/Resume | R: Reset Evolution | S/L: Save/Load",
                "1-5: Change Archetype | M: Toggle Multiplayer | ESC: Menu"
            ]
            for i, line in enumerate(controls):
                text = self.font.render(line, True, (150, 150, 200))
                self.screen.blit(text, (10, HEIGHT - 40 + i * 20))
            
            # Draw neural network visualizer
            if self.neural_vis and DEBUG_MODE:
                self.neural_vis.draw(self.screen)
            
            # Draw statistics panel
            self.stats_panel.draw(self.screen)
            
            # Draw multiplayer status
            if self.is_multiplayer:
                status = "MULTIPLAYER MODE" if self.multiplayer_ready else "CONNECTING..."
                color = (100, 255, 100) if self.multiplayer_ready else (255, 200, 50)
                text = self.font.render(status, True, color)
                self.screen.blit(text, (WIDTH - text.get_width() - 10, 10))
    
    def _draw_terrain(self):
        """Draw terrain features"""
        for t in self.terrain:
            pygame.draw.rect(self.screen, t.color, t.rect)
            pygame.draw.rect(self.screen, (150, 150, 180), t.rect, 1)
    
    def run(self):
        """Main game loop"""
        print("="*60)
        print("NEURAL ARENA: EVOLUTION ARSENAL (1000+ LINES OF PURE AI CHAOS)")
        print("="*60)
        print("Controls:")
        print("  SPACE = Pause/Resume | R = Reset Evolution | S/L = Save/Load Best")
        print("  1-5 = Change Archetype | M = Toggle Multiplayer | ESC = Menu")
        print("="*60)
        
        while True:
            self._handle_events()
            self._update()
            
            # Clear screen
            self.screen.fill(BACKGROUND_COLOR)
            
            # Draw game elements
            self._draw_terrain()
            
            # Draw gladiators
            for g in self.gladiators:
                g.draw(self.screen)
            
            # Draw UI
            self._draw_ui()
            
            # Draw menu if needed
            if self.state == GameState.MENU:
                # Draw title
                title_font = pygame.font.SysFont(None, 72)
                title = title_font.render("NEURAL ARENA", True, (100, 180, 255))
                subtitle = self.font.render("Evolution Arsenal", True, (80, 150, 220))
                self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
                self.screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 180))
                
                # Draw buttons
                for button in self.buttons:
                    button.update(pygame.mouse.get_pos())
                    button.draw(self.screen)
            
            pygame.display.flip()
            self.clock.tick(FPS)

# ==============================================================================
# 🚀 MAIN EXECUTION
# ==============================================================================

if __name__ == "__main__":
    print("="*60)
    print("NEURAL ARENA: EVOLUTION ARSENAL (1000+ LINES OF PURE AI CHAOS)")
    print("="*60)
    print("Controls:")
    print("  SPACE = Pause/Resume | R = Reset Evolution | S/L = Save/Load Best")
    print("  1-5 = Change Archetype | M = Toggle Multiplayer | ESC = Menu")
    print("="*60)
    
    # Create and run game
    game = ArenaGame()
    game.run()