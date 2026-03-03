"""
LLM-based cognition using Ollama (llama3.2:1b - Ultra Fast)
"""
import json
import requests
import yaml
import time
import re
from pathlib import Path
from typing import Dict, Any


# Load LLM configuration
config_path = Path(__file__).parent.parent.parent / "config" / "llm_config.yaml"
try:
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    OLLAMA_URL = config['ollama']['url']
    MODEL_NAME = config['ollama']['model']
    TIMEOUT = config['ollama']['timeout']
    MODEL_OPTIONS = config['ollama']['options']
    LOG_RESPONSES = config['logging']['log_responses']
    LOG_TIMING = config['logging']['log_timing']
    LOG_PROMPTS = config['logging']['log_prompts']
except Exception as e:
    print(f"Failed to load llm_config.yaml: {e}")
    OLLAMA_URL = "http://localhost:11434/api/generate"
    MODEL_NAME = "llama3.2:1b"
    TIMEOUT = 5
    MODEL_OPTIONS = {"temperature": 0.1, "top_p": 0.9, "num_predict": 40}
    LOG_RESPONSES = False
    LOG_TIMING = False
    LOG_PROMPTS = False


def extract_json_from_response(response_text: str) -> Dict[str, Any]:
    """Extract and parse JSON from LLM response."""
    response_text = response_text.strip()
    
    if LOG_RESPONSES:
        print(f"📝 Raw response: {response_text}")
    
    # Try direct parsing
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass
    
    # Extract JSON object {...}
    json_match = re.search(r'\{[^{}]*\}', response_text)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
    
    # Remove markdown
    cleaned = re.sub(r'```json\n?', '', response_text)
    cleaned = re.sub(r'```\n?', '', cleaned)
    
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    
    raise json.JSONDecodeError("Could not extract JSON", response_text, 0)


def think(world_state) -> Dict[str, Any]:
    """
    Fast decision making using llama3.2:1b.
    Minimal prompt for maximum speed.
    """
    start_time = time.time() if LOG_TIMING else None
    
    try:
        perception = world_state.perception
        
        # Categorize entities as new or known
        new_people = []
        known_people = 0
        for person_id in perception.people:
            key = f"person:{person_id}"
            seen = world_state.semantic_memory.facts.get(key, {}).get("seen_count", 0)
            if seen <= 1:
                new_people.append(person_id)
            else:
                known_people += 1
        
        new_objects = []
        known_objects = 0
        for obj_id in perception.objects:
            key = f"object:{obj_id}"
            seen = world_state.semantic_memory.facts.get(key, {}).get("seen_count", 0)
            if seen <= 1:
                new_objects.append(obj_id)
            else:
                known_objects += 1
        
        motion = getattr(perception, 'motion_detected', False)
        
        # Build context string
        context = f"New people: {len(new_people)}, Known: {known_people}, New objects: {len(new_objects)}, Known: {known_objects}, Motion: {motion}"
        
        # Simple, explicit prompt
        prompt = f"""You must output ONLY valid JSON.

Context: {context}

Output one of these actions:
- idle (nothing interesting)
- observe_new_person (there are new people)
- inspect_new_object (there are new objects)
- focus_on_motion (motion detected)

Respond with ONLY this JSON format:
{{"action":"idle","reason":"test","priority":0.5}}

Now decide based on context:
{{"action":"<action>","reason":"<short reason>","priority":<number>}}"""

        if LOG_PROMPTS:
            print(f"\nThinking with: {context}")

        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": MODEL_OPTIONS
        }
        
        response = requests.post(OLLAMA_URL, json=payload, timeout=TIMEOUT)
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get("response", "").strip()
            
            if LOG_RESPONSES:
                print(f"LLM raw: {response_text}")
            
            # Parse JSON
            decision = extract_json_from_response(response_text)
            
            # Validate required fields
            if not all(k in decision for k in ["action", "reason", "priority"]):
                if LOG_RESPONSES:
                    print("Missing required fields")
                return fallback_decision(world_state)
            
            # Ensure priority is float
            try:
                decision["priority"] = float(decision["priority"])
            except (TypeError, ValueError):
                if LOG_RESPONSES:
                    print("Invalid priority value")
                return fallback_decision(world_state)
            
            # Validate action
            valid_actions = ['idle', 'observe_new_person', 'inspect_new_object', 
                           'reobserve_person', 'reinspect_object', 'focus_on_motion', 
                           'increase_attention', 'explore']
            if decision["action"] not in valid_actions:
                if LOG_RESPONSES:
                    print(f"Invalid action: {decision['action']}")
                return fallback_decision(world_state)
            
            if LOG_TIMING:
                elapsed = time.time() - start_time
                print(f"{elapsed:.3f}s | {decision['action']}: {decision['reason']}")
            
            return decision
            
        else:
            if LOG_RESPONSES:
                print(f"HTTP {response.status_code}")
            return fallback_decision(world_state)
            
    except Exception as e:
        if LOG_RESPONSES:
            print(f"Exception: {type(e).__name__}: {str(e)}")
        return fallback_decision(world_state)


def fallback_decision(world_state) -> Dict[str, Any]:
    """Fast rule-based fallback logic."""
    perception = world_state.perception
    
    # Priority 1: New people
    for person_id in perception.people:
        key = f"person:{person_id}"
        seen = world_state.semantic_memory.facts.get(key, {}).get("seen_count", 0)
        if seen <= 1:
            return {
                "action": "observe_new_person",
                "reason": f"New person detected",
                "priority": 0.95
            }
    
    # Priority 2: New objects
    for obj_id in perception.objects:
        key = f"object:{obj_id}"
        seen = world_state.semantic_memory.facts.get(key, {}).get("seen_count", 0)
        if seen <= 1:
            return {
                "action": "inspect_new_object",
                "reason": f"New object detected",
                "priority": 0.85
            }
    
    # Priority 3: Motion
    if getattr(perception, 'motion_detected', False):
        return {
            "action": "focus_on_motion",
            "reason": "Motion detected",
            "priority": 0.7
        }
    
    # Default: Idle
    return {
        "action": "idle",
        "reason": "All quiet",
        "priority": 0.2
    }