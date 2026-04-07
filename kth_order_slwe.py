import numpy as np

class KOrderSLWE:
    def __init__(self, num_states, order, lambda_param=0.05):
        self.num_states = num_states
        self.order = order
        self.lambda_param = lambda_param
        
        # Create a (k+1)-dimensional hypermatrix dynamically
        # E.g., if order=3, shape is (num_states, num_states, num_states, num_states)
        shape = tuple([num_states] * (order + 1))
        self.P = np.ones(shape) / num_states
        self.history = []

    def update(self, current_state):
        # Only update if our buffer is full enough to form a k-order context
        if len(self.history) == self.order:
            # Convert history list to a tuple so NumPy can use it as a coordinate
            context = tuple(self.history)
            
            # 1. Decay all possible next states for this specific historical context
            # self.P[context] accesses the 1D array of all possible next states
            self.P[context] *= (1 - self.lambda_param)
            
            # 2. Reward the transition that actually happened
            # We append the current state to the tuple to pinpoint the exact cell
            full_coordinate = context + (current_state,)
            self.P[full_coordinate] += self.lambda_param

        # Slide the history window forward
        self.history.append(current_state)
        if len(self.history) > self.order:
            self.history.pop(0)
            
        return np.copy(self.P)