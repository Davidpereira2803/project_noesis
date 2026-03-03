"""
Test script for Qwen 2.5:7b model with Project Noesis use case.
"""
import requests
import json
import time


def test_qwen_inference():
    """Test Qwen 2.5:7b with a realistic Project Noesis scenario."""
    
    print("=" * 60)
    print("🧠 Testing Qwen 2.5:7b for Project Noesis")
    print("=" * 60)
    
    # Realistic world state scenario
    test_prompt = """You are an autonomous agent observing your environment.

Current Perception:
- Environment: Indoor, well-lit room
- Motion Detected: Yes
- People: person:001 (seen 5 times), person:002 (seen 1 time - NEW!)
- Objects: laptop:001 (seen 12 times), cup:003 (seen 2 times)

Memory Context:
- person:001 is frequently seen (familiar)
- person:002 just appeared (new person detected)
- Motion detected in the frame

Internal State:
- Energy: 0.8
- Curiosity: 0.7
- Focus: 0.6
- Mood: neutral

Available Actions:
- observe_new_person: Focus on newly detected person
- inspect_new_object: Examine unfamiliar objects
- reobserve_person: Check on familiar person
- reinspect_object: Re-examine known objects
- focus_on_motion: Track detected motion
- increase_attention: Boost focus level
- explore: Look around for new stimuli
- idle: Conserve energy, passive observation

Based on this situation, decide what action to take. Respond ONLY with valid JSON in this exact format:
{
    "action": "action_name",
    "reason": "brief explanation of your decision",
    "priority": 0.85
}"""

    payload = {
        "model": "qwen2.5:7b",
        "prompt": test_prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.7,
            "top_p": 0.9
        }
    }
    
    print("\n⏳ Sending request to Ollama (Qwen 2.5:7b)...")
    print(f"📝 Prompt length: {len(test_prompt)} characters\n")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get("response", "").strip()
            
            print("✅ Response received!")
            print(f"⏱️  Response time: {elapsed:.2f}s")
            print("-" * 60)
            print("Raw Response:")
            print(response_text)
            print("-" * 60)
            
            # Parse and validate JSON
            try:
                decision = json.loads(response_text)
                
                print("\n✅ Valid JSON parsed!")
                print(f"   Action: {decision.get('action', 'MISSING')}")
                print(f"   Reason: {decision.get('reason', 'MISSING')}")
                print(f"   Priority: {decision.get('priority', 'MISSING')}")
                
                # Validate required fields
                required_fields = ['action', 'reason', 'priority']
                missing = [f for f in required_fields if f not in decision]
                
                if missing:
                    print(f"\n⚠️  Missing fields: {', '.join(missing)}")
                    return False
                
                # Validate action is reasonable
                valid_actions = [
                    'observe_new_person', 'inspect_new_object', 
                    'reobserve_person', 'reinspect_object',
                    'focus_on_motion', 'increase_attention', 
                    'explore', 'idle'
                ]
                
                if decision['action'] not in valid_actions:
                    print(f"\n⚠️  Action '{decision['action']}' not in valid action list")
                    print(f"   Valid actions: {', '.join(valid_actions)}")
                    return False
                
                print("\n" + "=" * 60)
                print("✅ TEST PASSED! Qwen 2.5:7b is ready for Project Noesis")
                print("=" * 60)
                print(f"   Model: qwen2.5:7b")
                print(f"   Response time: {elapsed:.2f}s")
                print(f"   Format: Valid JSON ✓")
                print(f"   Required fields: Complete ✓")
                print(f"   Action validity: Valid ✓")
                print("=" * 60)
                
                return True
                
            except json.JSONDecodeError as e:
                print(f"\n❌ JSON parsing failed: {e}")
                print("   The model didn't return valid JSON")
                return False
                
        else:
            print(f"❌ Request failed with status: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (30s)")
        print("   The model might be taking too long")
        return False
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama")
        print("   Make sure Ollama is running: ollama serve")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    success = test_qwen_inference()
    
    if success:
        print("\n💡 Next step: Integrate Qwen 2.5:7b into noesis/cognition/llm_brain.py")
    else:
        print("\n💡 Troubleshooting:")
        print("   1. Check if Ollama is running: ollama ps")
        print("   2. Try: ollama run qwen2.5:7b")
        print("   3. Test with: ollama run qwen2.5:7b 'respond with json: {\"test\": true}'")