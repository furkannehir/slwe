import numpy as np
import matplotlib.pyplot as plt

def test_first_order():
    lambda_param = 0.05
    num_states = 4 # Using indices 0, 1, 2, 3
    p = np.ones((num_states, num_states)) / num_states 
    
    # --- 1. CONSTRUCT THE DETERMINISTIC DATASET ---
    base_s1 = [1, 3, 1, 2]
    base_s2 = [1, 3, 1, 2, 1, 2, 1, 3, 1, 3, 1, 2]
    
    # 1000 steps of S1, followed by ~1000 steps of S2
    sequence = (base_s1 * 90) + (base_s2 * 30) 
    
    history_1_to_2 = []
    history_1_to_3 = []
    
    # --- 2. RUN THE 1ST-ORDER SLWE ---
    for i in range(len(sequence) - 1):
        current_state = sequence[i]
        next_state = sequence[i+1]
        
        # SLWE Update Rule
        p[current_state, :] *= (1 - lambda_param)
        p[current_state, next_state] += lambda_param
        
        # Log data only when sitting on State 1
        if current_state == 1:
            history_1_to_2.append(p[1, 2])
            history_1_to_3.append(p[1, 3])
            
    return history_1_to_2, history_1_to_3

# Run and Plot
h_12, h_13 = test_first_order()

plt.figure(figsize=(12, 6))
plt.plot(h_12, label='P(Go to 2 | Currently at 1)', color='blue', alpha=0.8)
plt.plot(h_13, label='P(Go to 3 | Currently at 1)', color='orange', alpha=0.8)

plt.axvline(x=200, color='black', linestyle='--', label='Dataset Shift (S1 -> S2)')
plt.title("1st-Order SLWE Failing to Learn Deterministic Sequences")
plt.xlabel("Occurrences of State 1")
plt.ylabel("Estimated Probability")
plt.ylim(0, 1)
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()