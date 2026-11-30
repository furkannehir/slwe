import numpy as np
import matplotlib.pyplot as plt
from kth_order_slwe import KOrderSLWE

def test_k_order_graph():
    num_states = 4 
    # Initialize k=3
    slwe = KOrderSLWE(num_states=num_states, order=3, lambda_param=0.05)
    
    # --- 1. DATASET ---
    phase_1 = [0, 1, 2, 3, 0] * 200 # 1000 steps
    phase_2 = [0, 1, 2, 0, 0] * 200 # 1000 steps
    sequence = phase_1 + phase_2
    
    # Track the exact 1D probability array for the context [0, 1, 2]
    history_012_to_3 = []
    history_012_to_0 = []
    
    # --- 2. RUN SIMULATION ---
    for state in sequence:
        matrix = slwe.update(state)
        
        # Only log data when we are sitting on the context [0, 1, 2]
        if len(slwe.history) == 3 and tuple(slwe.history) == (0, 1, 2):
            history_012_to_3.append(matrix[0, 1, 2, 3])
            history_012_to_0.append(matrix[0, 1, 2, 0])
            
    return history_012_to_3, history_012_to_0

# Run and Plot
h_3, h_0 = test_k_order_graph()



plt.figure(figsize=(12, 6))
plt.plot(h_3, label='P(Next is 3 | Saw [0, 1, 2])', color='blue', linewidth=2)
plt.plot(h_0, label='P(Next is 0 | Saw [0, 1, 2])', color='orange', linewidth=2)

plt.axvline(x=200, color='black', linestyle='--', label='Dataset Shift (Phase 1 -> 2)')
plt.title("3rd-Order SLWE: Adapting to Deep Sequential Changes")
plt.xlabel("Occurrences of pattern [0, 1, 2]")
plt.ylabel("Estimated Probability")
plt.ylim(-0.05, 1.05)
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()