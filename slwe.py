import numpy as np
import matplotlib.pyplot as plt

def simulate_slwe(true_probs, lambda_param, steps=1000):
    num_actions = len(true_probs)
    # Start blind: 50/50 probability
    p = np.ones(num_actions) / num_actions 
    history_action_0 = []
    
    for _ in range(steps):
        # 1. The Automaton chooses an action based on its current internal probabilities
        chosen_action = np.random.choice(num_actions, p=p)
        
        # 2. The Environment evaluates the choice (True = Reward, False = Inaction)
        reward = np.random.rand() < true_probs[chosen_action]
        
        # 3. The L_{R-I} Update Logic
        if reward:
            # Decay all actions
            p = p * (1 - lambda_param)
            # Boost the successful action
            p[chosen_action] += lambda_param
            
        # Track what the SLWE *believes* the probability of the good action is
        history_action_0.append(p[0])
        
    return history_action_0

# --- Setup the Environment ---
# Action 0 has an 80% win rate. Action 1 has a 20% win rate.
true_environment_probs = [0.8, 0.2]
total_steps = 1500

# --- Run the Engines ---
history_fast = simulate_slwe(true_environment_probs, lambda_param=0.1, steps=total_steps)
history_slow = simulate_slwe(true_environment_probs, lambda_param=0.01, steps=total_steps)

# --- Visualize the Results ---
plt.figure(figsize=(12, 6))

# Plot the Fast Learner
plt.plot(history_fast, label='Fast λ (0.1) - Volatile but Quick', alpha=0.6, color='#ff7f0e')

# Plot the Slow Learner
plt.plot(history_slow, label='Slow λ (0.01) - Smooth but Sluggish', linewidth=2.5, color='#1f77b4')

# Formatting the Graph
plt.title("SLWE: Fast vs. Slow Learning Rate (λ) Finding the Optimal Action", fontsize=14, fontweight='bold')
plt.xlabel("Time Steps / Iterations", fontsize=12)
plt.ylabel("Estimated Probability (P) of Action 0", fontsize=12)
plt.ylim(0, 1.05)
plt.axhline(y=1.0, color='black', linestyle='--', alpha=0.5, label='Absolute Certainty (1.0)')
plt.legend(loc='lower right', fontsize=11)
plt.grid(True, linestyle=':', alpha=0.7)
plt.tight_layout()

plt.show()