import numpy as np
import matplotlib.pyplot as plt

def simulate_non_stationary_slwe(lambda_param, steps=2000):
    num_actions = 3
    p = np.ones(num_actions) / num_actions # Start at 33% each
    
    # Tracking for the graph
    history = {0: [], 1: [], 2: []}
    
    for step in range(steps):
        # --- THE NON-STATIONARY ENVIRONMENT ---
        if step < 1000:
            true_probs = [0.90, 0.50, 0.10] # Phase 1: Server 0 is king
        else:
            true_probs = [0.20, 0.85, 0.10] # Phase 2: Server 1 takes over
            
        # 1. Automaton chooses
        chosen_action = np.random.choice(num_actions, p=p)
        
        # 2. Environment gives binary reward
        reward = np.random.rand() < true_probs[chosen_action]
        
        # 3. SLWE Math: P_i(t+1) = (1 - λ) * P_i(t) + λ
        if reward:
            p = p * (1 - lambda_param)
            p[chosen_action] += lambda_param
        else:
            # Penalty: Decay chosen, distribute to others to force exploration
            penalty_param = lambda_param # We can use the same rate
            p_chosen_old = p[chosen_action]
            
            # Boost all
            p = p * (1 - penalty_param) + (penalty_param / (num_actions - 1))
            # But aggressively decay the one that just failed
            p[chosen_action] = p_chosen_old * (1 - penalty_param)
        # Log it
        for i in range(num_actions):
            history[i].append(p[i])
            
    return history

# Run it with a balanced λ
history = simulate_non_stationary_slwe(lambda_param=0.05, steps=2000)

# --- Visualization ---
plt.figure(figsize=(12, 6))
plt.plot(history[0], label='Server 0 (Starts Good, Goes Bad)', color='green')
plt.plot(history[1], label='Server 1 (Starts Med, Goes Good)', color='blue')
plt.plot(history[2], label='Server 2 (Always Bad)', color='red')

plt.axvline(x=1000, color='black', linestyle='--', label='Environment Shift')
plt.title("SLWE in a Non-Stationary Environment (λ = 0.05)")
plt.xlabel("Time Steps")
plt.ylabel("Estimated Probability")
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()