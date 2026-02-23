def think(world_state):
    """
    Cognition logic using memory with unique ID tracking:
    - New entities: inspect/observe
    - Few-seen entities: re-observe/reinspect
    - Very familiar entities: default/routine actions
    """
    perception = world_state.perception
    motion = getattr(perception, "motion_detected", False)

    # Track new vs familiar people
    new_people, familiar_people = [], []
    for person_id in perception.people:
        seen_count = world_state.semantic_memory.get_facts("person", person_id).get("seen_count", 0)
        if seen_count == 0:
            new_people.append(f"{person_id}({seen_count})")
        elif seen_count <= 3:
            familiar_people.append(f"{person_id}({seen_count})")
        # else very familiar, ignore for special attention

    # Track new vs familiar objects
    new_objects, familiar_objects = [], []
    for obj_id in perception.objects:
        seen_count = world_state.semantic_memory.get_facts("object", obj_id).get("seen_count", 0)
        if seen_count == 0:
            new_objects.append(f"{obj_id}({seen_count})")
        elif seen_count <= 3:
            familiar_objects.append(f"{obj_id}({seen_count})")

    # Decision hierarchy
    if new_people:
        return {
            "action": "observe_new_person",
            "reason": f"New person detected: {', '.join(new_people)}"
        }
    elif new_objects:
        return {
            "action": "inspect_new_object",
            "reason": f"New object detected: {', '.join(new_objects)}"
        }
    elif familiar_people:
        return {
            "action": "reobserve_person",
            "reason": f"Familiar person detected: {', '.join(familiar_people)}"
        }
    elif familiar_objects:
        return {
            "action": "reinspect_object",
            "reason": f"Familiar object detected: {', '.join(familiar_objects)}"
        }
    elif motion:
        return {
            "action": "focus_on_motion",
            "reason": "Motion detected in environment"
        }
    elif perception.people:
        return {
            "action": "observe_person",
            "reason": f"{len(perception.people)} very familiar person(s) detected"
        }
    elif perception.environment_description == "dark environment":
        return {
            "action": "increase_attention",
            "reason": "Environment is dark"
        }
    elif perception.environment_description == "lit environment":
        return {
            "action": "explore",
            "reason": "Environment is lit"
        }

    return {
        "action": "idle",
        "reason": "No significant stimuli"
    }