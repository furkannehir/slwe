import numpy as np
from collections import deque

class KOrderSLWESkip:
    def __init__(self, num_states, order, lambda_param=0.05, lookback_window=10, threshold=0.1):
        self.num_states = num_states
        self.order = order
        self.lambda_param = lambda_param
        self.lookback_window = lookback_window
        self.threshold = threshold
        
        # P: The (k+1)-dimensional probability hypermatrix
        shape_P = tuple([num_states] * (order + 1))
        self.P = np.ones(shape_P) / num_states
        
        # M: The k-dimensional frequency hypermatrix tracking updates
        shape_M = tuple([num_states] * order)
        self.M = np.zeros(shape_M)
        
        # Snapshot of P from the start of the current tracking window
        self.P_past = np.copy(self.P)
        
        # Rolling buffer of P snapshots for change detection
        self.P_history = deque(maxlen=lookback_window)
        
        self.history = []

    def update(self, current_state):
        # 1. Standard SLWE Update
        if len(self.history) == self.order:
            context = tuple(self.history)
            
            # Decay all possibilities for this context
            self.P[context] *= (1 - self.lambda_param)
            
            # Reward the actual transition
            full_coordinate = context + (current_state,)
            self.P[full_coordinate] += self.lambda_param
            
            # Increment the frequency counter for this specific context
            self.M[context] += 1

        # Slide the history window
        self.history.append(current_state)
        if len(self.history) > self.order:
            self.history.pop(0)
            
        # 2. Adaptive Skipping — check the last lookback_window steps for change
        self.P_history.append(np.copy(self.P))
        
        if len(self.P_history) == self.lookback_window:
            # Compare current P with P from lookback_window steps ago
            P_old = self.P_history[0]
            max_change = np.max(np.abs(self.P - P_old))
            
            if max_change >= self.threshold:
                # Environment is changing — apply the skip
                self._apply_skip()
            
        return np.copy(self.P)

    def _apply_skip(self):
        # Calculate the delta since the last snapshot
        delta_P = self.P - self.P_past
        
        # Expand M from k-dimensions to (k+1)-dimensions using Phi operator
        M_expanded = np.expand_dims(self.M, axis=-1)
        
        # Calculate (1 - lambda)^M — the true SLWE decay factor after M steps
        decay_M = (1.0 - self.lambda_param) ** M_expanded
        
        divisor = 1.0 - decay_M
        
        # Calculate L_cmp only for elements that were updated to avoid division by zero
        # Use np.where to apply the mask properly across all dimensions via broadcasting
        divisor_safe = np.where(M_expanded > 0, divisor, 1.0)
        L_cmp = np.where(M_expanded > 0, delta_P / divisor_safe, 0)
        
        # Skip: set P to the estimated true distribution (P_past + L_cmp)
        self.P = self.P_past + L_cmp
        
        # 3. Selective Forgetting
        # Find contexts that were NEVER updated during this window
        mask_forgotten = (self.M == 0)
        
        # Reset unobserved contexts to a uniform distribution
        uniform_prob = 1.0 / self.num_states
        self.P[mask_forgotten, :] = uniform_prob
        
        # 4. Reset for the next window
        self._reset_window()

    def _reset_window(self):
        """Reset the tracking state for the next window."""
        self.M.fill(0)
        self.P_past = np.copy(self.P)
        self.P_history.clear()