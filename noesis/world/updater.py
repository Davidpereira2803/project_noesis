from datetime import datetime
from .schema import WorldState


def update_world_state(world_state: WorldState, perception_data):
    world_state.timestamp = datetime.utcnow().isoformat()
    world_state.perception = perception_data

    # Example internal dynamics
    if perception_data.objects:
        world_state.internal_state.curiosity += 0.05
        world_state.internal_state.curiosity = min(
            world_state.internal_state.curiosity, 1.0
        )

    return world_state