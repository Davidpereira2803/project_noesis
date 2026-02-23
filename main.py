import time
from datetime import datetime
import cv2

from noesis.world.schema import WorldState, Perception, InternalState
from noesis.world.updater import update_world_state
from noesis.interface.placeholders import execute_action
from noesis.cognition.llm_brain import think
from noesis.perception.camera import Camera
from noesis.perception.processor import analyze_frame
from noesis.memory.episodic import EpisodicMemory
from noesis.memory.semantic import SemanticMemory


def initialize_world():
    """
    Initialize world state with empty perception, goals, internal state, and memory.
    """
    return WorldState(
        timestamp=datetime.utcnow().isoformat(),
        perception=Perception(),
        goals=[],
        internal_state=InternalState(),
        episodic_memory=EpisodicMemory(),
        semantic_memory=SemanticMemory()
    )


def main_loop():
    world_state = initialize_world()
    camera = Camera(show_window=True)

    last_think_time = 0
    think_interval = 2  # seconds
    decision = None  # store last cognition output

    try:
        while True:
            # 1️⃣ Capture frame
            ret, frame = camera.cap.read()
            if not ret:
                continue

            # 2️⃣ Perception (fast)
            perception, tracked_people, tracked_objects = analyze_frame(frame)
            world_state = update_world_state(world_state, perception)

            # 3️⃣ Cognition (every think_interval seconds)
            current_time = time.time()
            if current_time - last_think_time > think_interval:
                decision = think(world_state)
                execute_action(decision)
                world_state.recent_actions.append(decision)
                last_think_time = current_time

            # 4️⃣ Memory recording **after cognition**
            # Episodic memory
            world_state.episodic_memory.remember_event(perception, decision)

            # Semantic memory: increment seen counts
            for obj in perception.objects:
                prev_count = world_state.semantic_memory.get_facts("object", obj).get("seen_count", 0)
                world_state.semantic_memory.remember_fact("object", obj, {"seen_count": prev_count + 1})

            for person in perception.people:
                prev_count = world_state.semantic_memory.get_facts("person", person).get("seen_count", 0)
                world_state.semantic_memory.remember_fact("person", person, {"seen_count": prev_count + 1})

            # 5️⃣ Overlay info
            # Prepare info for overlay
            objects_info = []
            for obj_id in perception.objects:
                count = world_state.semantic_memory.get_facts("object", obj_id).get("seen_count", 0)
                label, eid = obj_id.split(":")
                objects_info.append(f"{label}:{eid}({count})")

            people_info = []
            for person_id in perception.people:
                count = world_state.semantic_memory.get_facts("person", person_id).get("seen_count", 0)
                label, eid = person_id.split(":")
                people_info.append(f"{label}:{eid}({count})")

            overlay_lines = [
                f"Environment: {perception.environment_description}",
                f"Motion Detected: {'Yes' if getattr(perception, 'motion_detected', False) else 'No'}",
                f"People Detected: {', '.join(people_info) if people_info else 'None'}",
                f"Objects: {', '.join(objects_info) if objects_info else 'None'}"
            ]

            if decision:
                overlay_lines.append(f"Action: {decision['action']}")
                overlay_lines.append(f"Reason: {decision['reason']}")

            # Draw overlay text
            for idx, text in enumerate(overlay_lines):
                cv2.putText(
                    frame,
                    text,
                    (10, 30 + idx * 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

            # 6️⃣ Draw bounding boxes for tracked entities
            for tracked in tracked_people:
                x, y, w, h = tracked["bbox"]
                label = tracked["label"]
                eid = tracked["id"]
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
                cv2.putText(frame, f"{label}:{eid}", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            for tracked in tracked_objects:
                x, y, w, h = tracked["bbox"]
                label = tracked["label"]
                eid = tracked["id"]
                if (w, h) != (0, 0):  # only draw if bbox known
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                    cv2.putText(frame, f"{label}:{eid}", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

            # 7️⃣ Show frame
            cv2.imshow("Project Noesis - Vision", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        camera.release()


if __name__ == "__main__":
    main_loop()