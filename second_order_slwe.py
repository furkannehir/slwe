import numpy as np
import matplotlib.pyplot as plt

class SecondOrderSLWE:
    def __init__(self, num_states, lambda_param=0.05):
        self.num_states = num_states
        self.lambda_param = lambda_param
        # 3D Tensor: P[state_{t-2}, state_{t-1}, state_t]
        self.P = np.ones((num_states, num_states, num_states)) / num_states
        self.history = []

    def update(self, current_state):
        # Only update if we have enough history to form a 2nd-order context
        if len(self.history) == 2:
            s_t2, s_t1 = self.history
            
            # SLWE Math: Decay all, reward the chosen
            self.P[s_t2, s_t1, :] *= (1 - self.lambda_param)
            self.P[s_t2, s_t1, current_state] += self.lambda_param

        # Slide the history window forward
        self.history.append(current_state)
        if len(self.history) > 2:
            self.history.pop(0)
            
        # Return a full, independent copy of the tensor for perfect tracking
        return np.copy(self.P)

def run_and_track_test():
    num_states = 4 
    slwe = SecondOrderSLWE(num_states=num_states, lambda_param=0.05)
    
    # Generate the dataset
    base_s1 = [1, 3, 1, 2]
    base_s2 = [1, 3, 1, 2, 1, 2, 1, 3, 1, 3, 1, 2]
    sequence = (base_s1 * 250) + (base_s2 * 84)
    
    full_history = []
    
    # Run the simulation
    for state in sequence:
        full_history.append(slwe.update(state))
        
    # FIX: Return the sequence alongside the history
    return full_history, sequence 

# Run the test and unpack both variables
history, sequence = run_and_track_test()

# --- VISUALIZATION ---
# Filter out the first two 'None' returns while the buffer was filling
history_31_to_1 = [matrix[3, 1, 1] for matrix in history]
history_31_to_2 = [matrix[3, 1, 2] for matrix in history]
history_31_to_3 = [matrix[3, 1, 3] for matrix in history]

# x-axis matches the exact length of the sequence (2008 steps)
valid_steps = range(len(sequence)) 

plt.figure(figsize=(12, 6))
plt.plot(valid_steps, history_31_to_1, label='P(Next is 1 | Saw [3, 1])', color='gray', linestyle='-.')
plt.plot(valid_steps, history_31_to_2, label='P(Next is 2 | Saw [3, 1])', color='green', linewidth=2)
plt.plot(valid_steps, history_31_to_3, label='P(Next is 3 | Saw [3, 1])', color='red', linewidth=2)

# The S1 sequence ends at step 1000 (250 repetitions of 4 steps)
plt.axvline(x=1000, color='black', linestyle='--', label='Dataset Shift (S1 -> S2)')
plt.title("2nd-Order SLWE Tracking All States (Extracted Context: [3, 1])")
plt.xlabel("Total Time Steps")
plt.ylabel("Estimated Probability")
plt.ylim(-0.05, 1.05)
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)
plt.show()