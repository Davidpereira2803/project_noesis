from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime

# Existing internal structures
@dataclass
class InternalState:
    energy: float = 1.0
    curiosity: float = 0.5
    focus: str = "idle"
    mood: str = "neutral"

@dataclass
class Goal:
    description: str
    priority: float
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    status: str = "active"

@dataclass
class Perception:
    objects: List[str] = field(default_factory=list)
    people: List[str] = field(default_factory=list)
    speech: str = ""
    environment_description: str = ""
    motion_detected: bool = False  # Add motion flag

@dataclass
class WorldState:
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    perception: Perception = field(default_factory=Perception)
    goals: List[Goal] = field(default_factory=list)
    internal_state: InternalState = field(default_factory=InternalState)
    recent_actions: List[Dict[str, Any]] = field(default_factory=list)

    # Memory placeholders
    episodic_memory: Optional[Any] = None
    semantic_memory: Optional[Any] = None