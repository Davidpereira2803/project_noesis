import time
import uuid

class EntityTracker:
    """
    Simple tracker for objects or people.
    Assigns unique IDs to detected entities.
    """
    def __init__(self, max_lost_time=2.0):
        # Stores entities: {entity_id: {"label": str, "last_seen": timestamp, "bbox": tuple}}
        self.entities = {}
        self.max_lost_time = max_lost_time  # seconds before forgetting

    def update(self, detections):
        """
        detections: list of dicts {"label": str, "bbox": (x, y, w, h)}
        Returns list of entities with IDs: [{"id": str, "label": str, "bbox": (x,y,w,h)}]
        """
        current_time = time.time()
        updated_entities = []

        # Remove entities not seen recently
        to_remove = []
        for eid, data in self.entities.items():
            if current_time - data["last_seen"] > self.max_lost_time:
                to_remove.append(eid)
        for eid in to_remove:
            del self.entities[eid]

        # Match new detections to existing entities (basic overlap)
        for det in detections:
            matched_id = None
            for eid, data in self.entities.items():
                if det["label"] == data["label"]:
                    # Simple IoU / overlap check could go here; for now we just match by label
                    matched_id = eid
                    break

            if matched_id:
                # Update existing entity
                self.entities[matched_id]["bbox"] = det["bbox"]
                self.entities[matched_id]["last_seen"] = current_time
                updated_entities.append({
                    "id": matched_id,
                    "label": det["label"],
                    "bbox": det["bbox"]
                })
            else:
                # Assign new ID
                eid = str(uuid.uuid4())[:8]
                self.entities[eid] = {
                    "label": det["label"],
                    "bbox": det["bbox"],
                    "last_seen": current_time
                }
                updated_entities.append({
                    "id": eid,
                    "label": det["label"],
                    "bbox": det["bbox"]
                })

        return updated_entities