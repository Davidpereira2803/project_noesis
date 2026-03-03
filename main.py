from datetime import datetime
import time
import cv2
import threading
from queue import Queue

from noesis.world.schema import WorldState, Perception, InternalState
from noesis.world.updater import update_world_state
from noesis.interface.placeholders import execute_action
from noesis.cognition.llm_brain import think
from noesis.perception.camera import Camera
from noesis.perception.processor import analyze_frame
from noesis.memory.episodic import EpisodicMemory
from noesis.memory.semantic import SemanticMemory


def initialize_world():
    """Initialize world state."""
    return WorldState(
        timestamp=datetime.utcnow().isoformat(),
        perception=Perception(),
        goals=[],
        internal_state=InternalState(),
        episodic_memory=EpisodicMemory(),
        semantic_memory=SemanticMemory()
    )


def cognition_worker(world_state, decision_queue, thinking_event):
    """
    Separate thread for LLM brain.
    Runs independently from video loop.
    """
    last_think_time = 0
    think_interval = 3  # Think every 3 seconds
    
    while True:
        current_time = time.time()
        
        # Only think if enough time has passed
        if current_time - last_think_time > think_interval:
            try:
                decision = think(world_state)
                execute_action(decision)
                
                # Put decision in queue for main thread
                decision_queue.put(decision)
                last_think_time = current_time
                
                # Signal that we're done thinking
                thinking_event.set()
            except Exception as e:
                print(f"Cognition error: {e}")
        
        # Don't busy-wait, sleep a bit
        time.sleep(0.5)


def main_loop():
    """
    Main loop for video perception.
    Runs independently from cognition.
    """
    world_state = initialize_world()
    camera = Camera(show_window=True)
    
    # Thread-safe communication
    decision_queue = Queue()
    thinking_event = threading.Event()
    
    # Start cognition thread
    cognition_thread = threading.Thread(
        target=cognition_worker,
        args=(world_state, decision_queue, thinking_event),
        daemon=True  # Die when main thread exits
    )
    cognition_thread.start()
    
    decision = None
    frame_count = 0
    fps_time = time.time()
    fps = 0

    try:
        while True:
            # 1️ PERCEPTION - Fast, every frame ⚡
            ret, frame = camera.cap.read()
            if not ret:
                print("Failed to capture frame")
                break

            frame_count += 1
            
            # Calculate FPS
            elapsed = time.time() - fps_time
            if elapsed > 1.0:
                fps = frame_count / elapsed
                frame_count = 0
                fps_time = time.time()

            # Analyze frame
            perception, tracked_people, tracked_objects = analyze_frame(frame)
            world_state = update_world_state(world_state, perception)

            # 2️ MEMORY - Record what we see
            world_state.episodic_memory.remember_event(perception, decision)

            # Update seen counts for objects
            for obj in perception.objects:
                key = f"object:{obj}"
                if key not in world_state.semantic_memory.facts:
                    world_state.semantic_memory.facts[key] = {}
                current_count = world_state.semantic_memory.facts[key].get("seen_count", 0)
                world_state.semantic_memory.facts[key]["seen_count"] = current_count + 1

            # Update seen counts for people
            for person in perception.people:
                key = f"person:{person}"
                if key not in world_state.semantic_memory.facts:
                    world_state.semantic_memory.facts[key] = {}
                current_count = world_state.semantic_memory.facts[key].get("seen_count", 0)
                world_state.semantic_memory.facts[key]["seen_count"] = current_count + 1

            # 3️ CHECK FOR NEW DECISIONS (from brain thread)
            try:
                # Non-blocking check for new decision
                decision = decision_queue.get_nowait()
            except:
                # No new decision yet, keep using old one
                pass

            # 4️ RENDER - Build overlay with current state
            objects_info = []
            for obj_id in perception.objects:
                key = f"object:{obj_id}"
                count = world_state.semantic_memory.facts.get(key, {}).get("seen_count", 0)
                objects_info.append(f"{obj_id} ({count}x)")

            people_info = []
            for person_id in perception.people:
                key = f"person:{person_id}"
                count = world_state.semantic_memory.facts.get(key, {}).get("seen_count", 0)
                people_info.append(f"{person_id} ({count}x)")

            overlay_lines = [
                f"FPS: {fps:.1f} ⚡",  # Show FPS
                f"Environment: {perception.environment_description}",
                f"Motion: {'Yes' if getattr(perception, 'motion_detected', False) else 'No'}",
                f"People: {', '.join(people_info) if people_info else 'None'}",
                f"Objects: {', '.join(objects_info) if objects_info else 'None'}"
            ]

            if decision:
                status = "Thinking..." if thinking_event.is_set() else "✅"
                overlay_lines.append(f"{status} Action: {decision.get('action', 'None')}")
                overlay_lines.append(f"   Reason: {decision.get('reason', 'N/A')}")

            # Draw overlay text
            for idx, text in enumerate(overlay_lines):
                y_position = 30 + (idx * 30)
                cv2.putText(frame, text, (10, y_position), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            # 5️ DRAW BOUNDING BOXES
            for tracked in tracked_people:
                x, y, w, h = tracked['bbox']
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                cv2.putText(frame, tracked['id'], (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

            for tracked in tracked_objects:
                x, y, w, h = tracked['bbox']
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 255), 2)
                label = f"{tracked['id']} ({tracked['label']})"
                cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

            # 6️ DISPLAY FRAME (smooth and fluent)
            cv2.imshow("Project Noesis - Vision", frame)
            
            # Press 'q' to quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\nShutting down...")
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    print("=" * 60)
    print("Project Noesis - Autonomous Agent")
    print("=" * 60)
    print("Starting main loop...")
    print("Press 'q' in the video window to quit\n")
    print("Video feed: Independent thread (smooth 24-30 FPS)")
    print("Brain: Independent thread (decisions every 3s)\n")
    main_loop()