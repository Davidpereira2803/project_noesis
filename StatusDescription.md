---

# **Project Noesis – Autonomous Cognitive Infrastructure for Embodied Agents**

## **Project Overview**

**Project Noesis** is a hybrid cognitive framework designed to simulate autonomous decision-making in embodied agents (robots) using structured perception, internal world modeling, and reasoning powered by language models.

The goal is to create **a hardware-agnostic "robot brain"** that can:

1. Take input from sensors (camera, microphone, other sensors)
2. Build a structured internal representation of the environment (world state)
3. Maintain internal drives, goals, and memory
4. Reason autonomously using a hybrid architecture:
   * LLM acts as the high-level strategist (running in a separate thread)
   * Deterministic executive ensures safety and validates actions
5. Output abstract actions, which can later be mapped to real motors or actuators

The project is **simulation-first** and **multi-threaded**, meaning it can run entirely on a standard computer with:
- **Smooth video perception** (24-30 FPS) running continuously
- **Independent cognitive loop** (LLM decisions every 3 seconds) running in a separate thread
- Placeholders for sensors and actuators before physical deployment

---

## **Key Features**

* **Structured World State**:
  * Maintains perception, objects, people, goals, internal drives, and action history
  * Extendable schema to include spatial maps, belief states, battery, or energy levels

* **Hybrid Cognitive Loop (Multi-threaded)**:
  * **Main Thread**: Continuous video perception and memory updates (smooth 24-30 FPS)
  * **Cognition Thread**: Independent LLM-based decision making (0.3-0.5s per decision)
  * High-level reasoning handled by LLM (strategist)
  * Deterministic executive validates and executes safe actions (controller)
  * Supports internal drives like curiosity, focus, and mood

* **Modular Perception Pipeline**:
  * Webcam input processed into structured semantic data
  * Real-time **object detection** with YOLOv8 and bounding boxes
  * Face detection with Haar cascades for unique ID tracking
  * Motion and environment brightness detection
  * Optional microphone input for speech and audio perception
  * **Non-blocking video rendering** - perception runs independent of LLM speed

* **Action Abstraction**:
  * LLM chooses from: `idle`, `observe_new_person`, `inspect_new_object`, `reobserve_person`, `reinspect_object`, `focus_on_motion`, `increase_attention`, `explore`
  * Currently prints decisions as placeholders
  * Designed to connect to real-world robot actuators in the future

* **Memory Subsystem**:
  * **Episodic memory**: logs events and actions over time
  * **Semantic memory**: tracks objects and people with unique IDs and familiarity counts
  * Tracks "seen_count" for each entity to identify new vs. familiar entities

* **Simulation-Ready**:
  * All sensor input, world state, and reasoning loops can run on a standard PC
  * Modular design allows easy swap-in of real sensors and actuators
  * Thread-safe queue system for communication between perception and cognition threads

* **Fast LLM Inference**:
  * Uses **llama3.2:1b** (1 billion parameter model) for ultra-fast decisions
  * 0.3-0.5 second decision latency
  * Minimal prompts optimized for speed and JSON output consistency
  * Automatic fallback to rule-based logic if LLM unavailable

---

## **Architecture**

```
MAIN THREAD (Perception - 24-30 FPS)    COGNITION THREAD (Brain - Every 3s)
┌─────────────────────────────────┐     ┌─────────────────────────────────┐
│                                 │     │                                 │
│  ┌──────────────┐               │     │  ┌──────────────────────────┐   │
│  │   Sensors    │               │     │  │  World State (Shared)    │   │
│  │   (Camera)   │               │     │  │  - Perception            │   │
│  └──────┬───────┘               │     │  │  - Memory                │   │
│         │                       │     │  └──────┬───────────────────┘   │
│         v                       │     │         ^                       │
│  ┌──────────────────────────┐   │     │  ┌──────┴─────────────────────┐ │
│  │ Perception Layer         │   │     │  │  LLM Brain (llama3.2:1b)  │ │
│  │ - YOLO Detection         │   │     │  │  - Analyze context        │ │
│  │ - Face Detection         │   │     │  │  - Generate decision JSON │ │
│  │ - Motion Detection       │   │     │  │  - Fallback logic         │ │
│  │ - Entity Tracking        │   │     │  └──────┬───────────────────┘ │
│  └──────┬───────────────────┘   │     │         │                     │
│         │                       │     │         v                     │
│         v                       │     │  ┌──────────────────────────┐ │
│  ┌──────────────────────────┐   │     │  │  Decision Queue (thread- │ │
│  │  World Model Update      │   │     │  │  safe communication)     │ │
│  │  - Update perception     │   │     │  └──────────────────────────┘ │
│  │  - Update memory         │   │     │                               │
│  │  - Record episodic event │   │     │                               │
│  └──────┬───────────────────┘   │     └──────────────────────────────┘
│         │                       │           (Independent execution)
│         v                       │
│  ┌──────────────────────────┐   │
│  │  Render & Display        │   │
│  │  - Draw bounding boxes   │   │
│  │  - Overlay perception    │   │
│  │  - Show FPS counter      │   │
│  │  - Show current decision │   │
│  │  - Show "thinking" state │   │
│  └──────────────────────────┘   │
│         │                       │
│         v                       │
│  ┌──────────────────────────┐   │
│  │  Video Output (Smooth!)  │   │
│  │  24-30 FPS, No drops     │   │
│  └──────────────────────────┘   │
│                                 │
└─────────────────────────────────┘
```

---

### **Perception Pipeline: YOLO + Face Detection + Tracking**

```
+---------------------------+
|       Webcam Frame        |
+-----------+---------------+
            |
            v
+---------------------------+
|    Preprocessing Layer    |
| - Convert to grayscale    |
| - Resize for YOLO         |
+-----------+---------------+
            |
            v
+---------------------------+
|       Face Detection      |
| - Haar cascade detects    |
|   faces                   |
| - Returns bounding boxes  |
+-----------+---------------+
            |
            v
+---------------------------+
|        YOLO Detection     |
| - Detects objects & full  |
|   person bounding boxes   |
| - Returns labels, bboxes  |
|   and confidence          |
+-----------+---------------+
            |
            v
+---------------------------+
|     Entity Tracking       |
| - Track detected faces &  |
|   objects across frames   |
| - Assign unique IDs       |
| - Update positions/bboxes |
+-----------+---------------+
            |
            v
+---------------------------+
|     Perception Output     |
| - People: person:id       |
| - Objects: label:id       |
| - Motion info             |
| - Environment description |
+---------------------------+
            |
            v
+---------------------------+
|       World Model         |
| - Update semantic memory  |
| - Increment seen_count    |
| - Update episodic memory  |
| - Pass to cognition thread|
+---------------------------+
```

---

### **Cognition Loop: LLM Decision Making (Separate Thread)**

```
Every 3 seconds:

+---------------------------+
|   Read World State        |
| - Perception data         |
| - Memory (seen_counts)    |
| - Internal state          |
+-----------+---------------+
            |
            v
+---------------------------+
|   Build Context           |
| - New people count        |
| - Known people count      |
| - New objects count       |
| - Motion status           |
+-----------+---------------+
            |
            v
+---------------------------+
|   Call LLM (llama3.2:1b)  |
| - Send minimal prompt     |
| - Wait 0.3-0.5s           |
| - Receive JSON response   |
+-----------+---------------+
            |
            v
+---------------------------+
|   Parse & Validate        |
| - Extract JSON            |
| - Check required fields   |
| - Validate action name    |
+-----------+---------------+
            |
            v
+---------------------------+
|   Put Decision in Queue   |
| - Thread-safe queue push  |
| - Main thread picks up    |
+---------------------------+
            |
            v
+---------------------------+
|  Execute Action           |
| - Print decision          |
| - Update overlay          |
+---------------------------+
```

---

## **Current Implementation Status**

* **Camera Input**: Webcam feed captured and displayed in real time at 24-30 FPS
* **Structured Perception**:
  * Motion detection
  * Environment brightness classification (dark/lit)
  * Face detection with unique IDs
  * Real-time YOLO object detection with proper bounding boxes and IDs
* **World State**: Internal structured representation updated continuously with perception
* **Multi-threaded Architecture**:
  * Main thread: Smooth video perception (never blocked)
  * Cognition thread: Independent LLM reasoning
  * Thread-safe queue for decision communication
* **Cognition**: LLM (llama3.2:1b) outputs JSON decisions based on world state and memory
* **Executive**: Validates decisions and executes actions safely
* **Action Interface**: Prints decisions and displays visual feedback
* **Memory**:
  * Episodic memory stores events with timestamps
  * Semantic memory tracks objects and people with unique IDs and seen counts
  * New vs. familiar entity detection based on seen_count
* **Loop Architecture (MULTI-THREADED)**:
  * Main thread: Perception runs **continuously** (24-30 FPS)
  * Cognition thread: LLM reasoning runs **every 3 seconds** (0.3-0.5s per decision)
  * **Independent execution** - video never waits for brain
* **Visual Feedback**:
  * FPS counter (shows real-time performance)
  * Current decision and reason displayed on overlay
  * "🧠 Thinking..." indicator when brain is processing
  * Bounding boxes around detected people (blue) and objects (yellow)

---

## **Technology Stack**

* **Programming Language**: Python 3.11+
* **Libraries**:
  * `OpenCV` – camera capture, display, drawing overlays
  * `ultralytics` – YOLOv8 object detection
  * `requests` – HTTP calls to Ollama
  * `dataclasses`, `typing` – structured world state
  * `threading`, `queue` – multi-threaded architecture
  * `pyyaml` – configuration management
* **LLM Backend**:
  * **Ollama** – local LLM inference
  * **llama3.2:1b** – ultra-fast language model (1B parameters, 0.3-0.5s per decision)
* **Configuration**:
  * `config/llm_config.yaml` – LLM settings (model, timeout, temperature)
  * `config/settings.yaml` – general agent settings
* **Future Upgrades**:
  * Pose estimation, semantic scene understanding
  * Speech recognition with Whisper or similar
  * Memory storage with vector DB or persistent JSON
  * Actuator interface (ROS2, Arduino, GPIO)

---

## **Folder Structure**

```
project_noesis/
│
├── main.py                  # Multi-threaded main loop
│                            # - Main thread: perception & rendering
│                            # - Cognition thread: LLM reasoning
├── config/                  # Configuration files
│   ├── llm_config.yaml      # LLM settings (model, speed, logging)
│   ├── settings.yaml        # General agent settings
│   └── prompts.yaml         # Future: prompt templates
│
├── noesis/
│   ├── perception/
│   │   ├── __init__.py
│   │   ├── camera.py        # Webcam capture
│   │   ├── processor.py     # Frame analysis & tracking
│   │   ├── yolo_detector.py # YOLO object detection
│   │   └── tracker.py       # Entity tracking with unique IDs
│   │
│   ├── world/
│   │   ├── __init__.py
│   │   ├── schema.py        # Structured world state definitions
│   │   └── updater.py       # World state updates
│   │
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── episodic.py      # Event logging over time
│   │   ├── semantic.py      # Object/person familiarity tracking
│   │   └── retrieval.py     # Memory queries
│   │
│   ├── cognition/
│   │   ├── __init__.py
│   │   ├── llm_brain.py     # LLM decision maker (llama3.2:1b)
│   │   ├── planner.py       # Goal planning
│   │   ├── goal_manager.py  # Internal drive management
│   │   └── self_reflection.py # Future: self-awareness
│   │
│   ├── executive/
│   │   ├── __init__.py
│   │   ├── validator.py     # Safety checks
│   │   └── policy.py        # Action policies
│   │
│   ├── interface/
│   │   ├── __init__.py
│   │   ├── action_interface.py
│   │   └── placeholders.py  # Action execution placeholders
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py        # Logging utilities
│       └── timers.py        # Performance tracking
│
└── tests/
```

---

## **Performance Metrics**

| Metric | Value | Status |
|--------|-------|--------|
| Video FPS | 24-30 FPS | ✅ Smooth & fluent |
| LLM Response Time | 0.3-0.5s | ✅ Fast (llama3.2:1b) |
| Cognition Frequency | Every 3 seconds | ✅ Non-blocking |
| Total Memory Footprint | ~1GB (llama3.2:1b) | ✅ Efficient |
| Video Thread Blocking | 0ms | ✅ Independent |

---

## **Key Design Decisions**

1. **Multi-threaded Architecture**: 
   - Main thread handles perception & rendering (must be smooth)
   - Cognition thread handles LLM reasoning (can be slower)
   - Thread-safe queue for communication
   - Result: 24-30 FPS video, 0.3-0.5s LLM latency

2. **Fast LLM Model**:
   - llama3.2:1b instead of larger models
   - Minimal, context-focused prompts
   - Automatic fallback to rule-based logic
   - Result: Fast decisions with high reliability

3. **Semantic Memory with Seen Counts**:
   - Each entity tracked with "seen_count"
   - New entities (seen_count ≤ 1) trigger focused attention
   - Familiar entities (high seen_count) receive less attention
   - Result: Realistic curiosity-driven behavior

4. **Separation of Concerns**:
   - Perception is fast and independent
   - Cognition is slower but doesn't block perception
   - Executive validates and executes actions
   - Result: Modular, maintainable system

---

## **Planned Next Steps**

1. **Perception Enhancements**:
   * Pose estimation, semantic scene understanding
   * Merge face and YOLO person detections for unified IDs
   * Sound/audio perception integration

2. **LLM Improvements**:
   * Memory-aware decision making (leverage episodic memory)
   * Goal-oriented reasoning
   * Self-reflection on past decisions

3. **Memory System Enhancements**:
   * Long-term persistence (database storage)
   * Forgetting mechanisms (temporal decay)
   * Relationships between entities

4. **Reactive Behaviors**:
   * Automatic strong reactions to sudden motion
   * Startle response logic
   * Attention-grabbing behavior

5. **Visualization & Debugging**:
   * Overlay internal drives on video
   * Memory introspection view
   * Decision tree explanation

6. **Hardware Integration (Future)**:
   * Motor controllers via ROS2 or GPIO
   * Servo control for camera pan/tilt
   * Audio output for speech responses
   * LED feedback for internal state

---

## **Design Philosophy**

* **Separation of Concerns**: Sensors, cognition, executive, and actuators are fully modular
* **Hybrid Intelligence**: LLM acts as strategist, not direct controller
* **Non-blocking Architecture**: Perception never waits for cognition
* **Simulation-First**: Full system runs on PC before any hardware
* **Extensibility**: Easy to add new sensors, memory types, or actuators
* **Autonomy by Design**: Internal drives, world model, and reasoning loop enable self-driven behavior
* **Speed Over Perfection**: Fast decisions using small models over perfect decisions with large models

---

## **How to Run**

```bash
# 1. Install llama3.2:1b
ollama pull llama3.2:1b

# 2. Start Ollama (if not already running)
ollama serve

# 3. Run Project Noesis
python main.py
```

**Expected output:**
- Smooth 24-30 FPS video with real-time perception
- LLM decisions every 3 seconds (showing action and reason)
- Blue boxes around detected people
- Yellow boxes around detected objects
- FPS counter showing actual performance
- "🧠 Thinking..." indicator when brain is active

Press `q` in the video window to quit.

---

## **System Requirements**

* **RAM**: 4GB minimum (8GB recommended)
* **GPU**: Optional (improves perception speed, not required for llama3.2:1b)
* **Disk**: ~2GB for llama3.2:1b model + dependencies
* **OS**: Windows, macOS, Linux
* **Camera**: Webcam or compatible USB camera

---

## **Configuration**

### **LLM Configuration** (`config/llm_config.yaml`)

```yaml
ollama:
  url: "http://localhost:11434/api/generate"
  model: "llama3.2:1b"  # Ultra-fast model
  timeout: 5            # Reduced timeout
  
  options:
    temperature: 0.1    # Very predictable/strict responses
    top_p: 0.9
    num_predict: 40     # Short responses only

logging:
  log_prompts: false    # Disable to reduce overhead
  log_responses: false
  log_timing: false
```

**Tuning Tips:**
- **Lower `temperature`** (0.0-0.3): More predictable, consistent decisions
- **Higher `temperature`** (0.5-0.9): More creative/varied decisions
- **Lower `num_predict`**: Faster responses, shorter outputs
- **Higher `num_predict`**: Slower responses, more detailed outputs

---

This documentation now **fully reflects the multi-threaded architecture, independent perception and cognition loops, llama3.2:1b integration, and smooth 24-30 FPS video rendering** that you've successfully implemented! 🚀