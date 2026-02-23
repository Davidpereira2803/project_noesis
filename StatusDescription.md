---

# **Project Noesis – Autonomous Cognitive Infrastructure for Embodied Agents**

## **Project Overview**

**Project Noesis** is a hybrid cognitive framework designed to simulate autonomous decision-making in embodied agents (robots) using structured perception, internal world modeling, and reasoning powered by language models.

The goal is to create **a hardware-agnostic “robot brain”** that can:

1. Take input from sensors (camera, microphone, other sensors)
2. Build a structured internal representation of the environment (world state)
3. Maintain internal drives, goals, and memory
4. Reason autonomously using a hybrid architecture:

   * LLM acts as the high-level strategist
   * Deterministic executive ensures safety and validates actions
5. Output abstract actions, which can later be mapped to real motors or actuators

The project is **simulation-first**, meaning it can run entirely on a standard computer with placeholders for sensors and actuators, before being deployed to physical robots.

---

## **Key Features**

* **Structured World State**:

  * Maintains perception, objects, people, goals, internal drives, and action history
  * Extendable schema to include spatial maps, belief states, battery, or energy levels

* **Hybrid Cognitive Loop**:

  * High-level reasoning handled by an LLM (strategist)
  * Deterministic executive validates and executes safe actions (controller)
  * Supports internal drives like curiosity, focus, and mood

* **Modular Perception Pipeline**:

  * Webcam input processed into structured semantic data
  * Real-time **object detection** with YOLOv8 and bounding boxes
  * Face detection with Haar cascades for unique ID tracking
  * Motion and environment brightness detection
  * Optional microphone input for speech and audio perception

* **Action Abstraction**:

  * Currently prints decisions as placeholders
  * Designed to connect to real-world robot actuators in the future

* **Memory Subsystem**:

  * Episodic memory: logs events and actions over time
  * Semantic memory: tracks objects and people with unique IDs and familiarity counts

* **Simulation-Ready**:

  * All sensor input, world state, and reasoning loops can run on a standard PC
  * Modular design allows easy swap-in of real sensors and actuators

---

## **Architecture**

```
+-----------------------+
|       Sensors         |
|  (Camera, Microphone) |
+-----------+-----------+
            |
            v
+-----------------------+
|    Perception Layer    |
|  (Camera Processor,   |
|   Audio Processor)    |
+-----------+-----------+
            |
            v
+-----------------------+
|      World Model      |
| (State, Goals, Memory)|
+-----------+-----------+
            |
            v
+-----------------------+
|      Cognition        |
|  (LLM Strategist,     |
|   Goal Planner)       |
+-----------+-----------+
            |
            v
+-----------------------+
|      Executive        |
| (Validator, Safety,   |
|   Action Controller)  |
+-----------+-----------+
            |
            v
+-----------------------+
|     Action Interface  |
|  (Placeholder → Robot)|
+-----------------------+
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
| - People: label:id        |
| - Objects: label:id       |
| - Motion info             |
| - Environment description |
+---------------------------+
            |
            v
+---------------------------+
|       World Model         |
| - Update semantic memory  |
| - Update episodic memory  |
| - Feed into cognition     |
+---------------------------+
```

---

## **Current Implementation Status**

* **Camera Input**: Webcam feed captured and displayed in real time
* **Structured Perception**:

  * Motion detection
  * Environment brightness classification (dark/lit)
  * Face detection with unique IDs
  * Real-time YOLO object detection with proper bounding boxes and IDs
* **World State**: Internal structured representation updated with perception and drives
* **Cognition**: LLM outputs decisions based on world state and memory familiarity
* **Executive**: Placeholder ensures safety and action validation
* **Action Interface**: Prints decisions to console
* **Memory**:

  * Episodic memory stores events
  * Semantic memory tracks objects and people with unique IDs and seen counts
* **Loop Architecture**:

  * Perception runs continuously
  * Cognition runs at configurable intervals

---

## **Technology Stack**

* **Programming Language**: Python 3.11+
* **Libraries**:

  * `OpenCV` – camera capture, display, drawing overlays
  * `ultralytics` – YOLOv8 object detection
  * `dataclasses`, `typing` – structured world state
  * LLM library (OpenAI API or local LLM for high-level reasoning)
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
├── main.py                  # Main cognitive loop
├── config/                  # Configuration files and prompts
├── noesis/
│   ├── perception/
│   │   ├── camera.py
│   │   ├── processor.py
│   │   ├── yolo_detector.py
│   │   └── tracker.py
│   ├── world/
│   │   ├── schema.py
│   │   ├── updater.py
│   ├── memory/
│   │   ├── episodic.py
│   │   ├── semantic.py
│   │   ├── retrieval.py
│   ├── cognition/
│   │   ├── llm_brain.py
│   │   ├── planner.py
│   │   ├── goal_manager.py
│   │   └── self_reflection.py
│   ├── executive/
│   │   ├── validator.py
│   │   └── policy.py
│   ├── interface/
│   │   ├── action_interface.py
│   │   └── placeholders.py
│   └── utils/
│       ├── logger.py
│       └── timers.py
└── tests/
```

---

## **Planned Next Steps**

1. **Perception Enhancements**:

   * Pose estimation, semantic scene understanding
   * Merge face and YOLO person detections for unified IDs

2. **LLM Integration**:

   * Replace stub with structured JSON output
   * Context-aware reasoning over memory and goals

3. **Memory System Improvements**:

   * Long-term persistence
   * Forgetting, aging, and familiarity weighting

4. **Reactive Behaviors**:

   * Automatic reactions to motion, environment, and people

5. **Visualization**:

   * Overlay internal drives, goals, and memory insights on camera feed

6. **Hardware Integration (Future)**:

   * Motor controllers via ROS2 or GPIO
   * Audio output for speech responses

---

## **Design Philosophy**

* **Separation of Concerns**: Sensors, cognition, executive, and actuators are fully modular
* **Hybrid Intelligence**: LLM acts as strategist, not direct controller
* **Simulation-First**: Full system runs on PC before any hardware
* **Extensibility**: Easy to add new sensors, memory types, or actuators
* **Autonomy by Design**: Internal drives, world model, and reasoning loop enable self-driven behavior

---

This now **fully documents the real-time perception flow, including YOLO object detection, face detection, and unique ID tracking**, making it crystal clear how your system identifies and tracks entities in the environment.

---