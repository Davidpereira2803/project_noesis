import time
from collections import deque

class EpisodicMemory:
    """
    Stores recent events in a fixed-length memory buffer.
    Each event: {
        'timestamp': float,
        'perception': Perception,
        'action': dict
    }
    """
    def __init__(self, max_events=100):
        self.events = deque(maxlen=max_events)

    def remember_event(self, perception, action=None):
        event = {
            'timestamp': time.time(),
            'perception': perception,
            'action': action
        }
        self.events.append(event)

    def get_recent_events(self, limit=10):
        return list(self.events)[-limit:]