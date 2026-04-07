
from slwe_skipping import KOrderSLWESkip
from kth_order_slwe import KOrderSLWE
import matplotlib.pyplot as plt
import numpy as np

def compare_skipping():
    num_states = 4
    order = 2
    lambda_param = 0.05
    epsilon = 12 
    
    # Initialize both versions
    slwe_standard = KOrderSLWE(num_states, order, lambda_param)
    slwe_skip = KOrderSLWESkip(num_states, order, lambda_param, epsilon)
    
    # Construct the non-stationary dataset
    base_s1 = [1, 3, 1, 2]
    base_s2 = [1, 3, 1, 2, 1, 2, 1, 3, 1, 3, 1, 2]
    sequence = (base_s1 * 250) + (base_s2 * 84) # Shift happens at step 1000
    
    history_standard = []
    history_skip = []
    
    # Run them side-by-side
    for state in sequence:
        p_std = slwe_standard.update(state)
        p_skip = slwe_skip.update(state)
        
        # Track the specific probability: P(Next is 2 | Context is [3, 1])
        history_standard.append(p_std[3, 1, 2])
        history_skip.append(p_skip[3, 1, 2])
        
    return history_standard, history_skip, sequence

# Execute the test
h_std, h_skip, seq = compare_skipping()

def calculate_transition_regret(h_std, h_skip, true_probs, shift_index=1000, window=100):
    # Isolate the data specifically during the turbulence of the shift
    window_end = shift_index + window
    
    std_transition = np.array(h_std[shift_index:window_end])
    skip_transition = np.array(h_skip[shift_index:window_end])
    true_transition = true_probs[shift_index:window_end]
    
    # Calculate the absolute error for both during this window
    std_error = np.abs(std_transition - true_transition)
    skip_error = np.abs(skip_transition - true_transition)
    
    # Sum it up to get the cumulative regret
    regret_std = np.sum(std_error)
    regret_skip = np.sum(skip_error)
    
    print(f"Standard SLWE Transition Regret: {regret_std:.4f}")
    print(f"Skipping SLWE Transition Regret: {regret_skip:.4f}")
    
    return regret_std, regret_skip

true_probs = np.concatenate([np.ones(1000), np.full(1008, 0.66)])

calculate_transition_regret(h_std, h_skip, true_probs)

# --- VISUALIZATION ---


valid_steps = range(len(seq))

plt.figure(figsize=(12, 6))

# Plot standard SLWE (smooth, slow curve)
plt.plot(valid_steps, h_std, label='Standard SLWE', color='blue', alpha=0.6, linewidth=2)

# Plot SLWE with Skipping (sharp teleports)
plt.plot(valid_steps, h_skip, label='SLWE with Skipping (\u03B5=12)', color='red', linestyle='--', linewidth=2)

# Mark the environment shift
plt.axvline(x=1000, color='black', linestyle=':', label='Environment Shift (S1 -> S2)')

plt.title("Head-to-Head: Standard SLWE vs. Skipping Mechanism")
plt.xlabel("Total Time Steps")
plt.ylabel("P(Next is 2 | Saw [3, 1])")
plt.ylim(-0.05, 1.05)
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()