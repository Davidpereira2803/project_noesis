# Project Noesis – Autonomous Cognitive Infrastructure for Embodied Agents

![Perception Pipeline](doc/assets/perception_pipeline.png)

## Overview

**Project Noesis** is a hybrid cognitive framework designed to simulate autonomous decision-making in embodied agents (robots) using structured perception, internal world modeling, and reasoning powered by language models.

The goal is to create **a hardware-agnostic "robot brain"** that can:

- Take input from sensors (camera, microphone, other sensors)
- Build a structured internal representation of the environment (world state)
- Maintain internal drives, goals, and memory
- Reason autonomously using a hybrid architecture (LLM strategist + deterministic executive)
- Output abstract actions that can be mapped to real motors or actuators

The project is **simulation-first**, meaning it runs entirely on a standard computer with placeholders for sensors and actuators before being deployed to physical robots.

---

## Key Features

### Structured World State
- Maintains perception, objects, people, goals, internal drives, and action history
- Extendable schema for spatial maps, belief states, battery levels, and more

### Hybrid Cognitive Loop
- High-level reasoning handled by an LLM (strategist)
- Deterministic executive validates and executes safe actions (controller)
- Supports internal drives like curiosity, focus, and mood

### Modular Perception Pipeline
- Webcam input processed into structured semantic data
- Real-time **YOLOv8 object detection** with bounding boxes
- **Face detection** with Haar cascades for unique ID tracking
- Motion and environment brightness detection
- Optional microphone input for speech and audio perception

### Memory Subsystem
- **Episodic memory**: Logs events and actions over time
- **Semantic memory**: Tracks objects and people with unique IDs and familiarity counts

### Action Abstraction
- Currently prints decisions as placeholders
- Designed to connect to real-world robot actuators in the future

### Simulation-Ready
- All sensor input, world state, and reasoning loops run on a standard PC
- Modular design allows easy swap-in of real sensors and actuators

---

## Architecture

```
┌───────────────────────┐
│       Sensors         │
│  (Camera, Microphone) │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│    Perception Layer    │
│  (Camera Processor,   │
│   Audio Processor)    │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│      World Model      │
│ (State, Goals, Memory)│
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│      Cognition        │
│  (LLM Strategist,     │
│   Goal Planner)       │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│      Executive        │
│ (Validator, Safety,   │
│   Action Controller)  │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│     Action Interface  │
│  (Placeholder → Robot)│
└───────────────────────┘
```

---

## Installation

### Prerequisites
- Python 3.11+
- Webcam (for camera input)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd project_noesis
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Download YOLOv8 model** (if not already present)
```bash
# The yolov8n.pt model should be in the root directory
# It will be automatically downloaded on first run if missing
```

4. **Run the main loop**
```bash
python main.py
```

---

## Usage

### Running the System

The main cognitive loop runs continuously:

```bash
python main.py
```

### What Happens:

1. **Perception** (continuous): Captures webcam frames and processes them
   - Detects motion and environment brightness
   - Identifies faces and assigns unique IDs
   - Detects objects using YOLOv8
   - Tracks entities across frames

2. **World State Update**: Updates internal representation with new perception

3. **Cognition** (every 2 seconds by default): LLM reasons about the current state
   - Analyzes perception and memory
   - Generates decisions based on goals and internal drives

4. **Action Execution**: Validated actions are executed (currently printed to console)

5. **Memory Recording**: Events and entities are stored in episodic and semantic memory

### Configuration

Edit `config/settings.yaml` to adjust:
- Cognition interval timing
- Camera settings
- Detection thresholds
- LLM parameters

Edit `config/prompts.yaml` to customize:
- LLM system prompts
- Reasoning templates

---

## Project Structure

```
project_noesis/
│
├── main.py                  # Main cognitive loop
├── config/                  # Configuration files and prompts
│   ├── prompts.yaml
│   └── settings.yaml
├── noesis/
│   ├── perception/          # Sensor processing
│   │   ├── camera.py
│   │   ├── processor.py
│   │   ├── yolo_detector.py
│   │   └── tracker.py
│   ├── world/               # World state management
│   │   ├── schema.py
│   │   └── updater.py
│   ├── memory/              # Memory systems
│   │   ├── episodic.py
│   │   ├── semantic.py
│   │   └── retrieval.py
│   ├── cognition/           # High-level reasoning
│   │   ├── llm_brain.py
│   │   ├── planner.py
│   │   ├── goal_manager.py
│   │   └── self_reflection.py
│   ├── executive/           # Action validation
│   │   ├── validator.py
│   │   └── policy.py
│   ├── interface/           # Action abstraction
│   │   ├── action_interface.py
│   │   └── placeholders.py
│   └── utils/               # Utilities
│       ├── logger.py
│       └── timers.py
├── tests/                   # Unit tests
└── doc/                     # Documentation and assets
```

---

## Current Implementation Status

✅ **Camera Input**: Webcam feed captured and displayed in real time

✅ **Structured Perception**:
- Motion detection
- Environment brightness classification (dark/lit)
- Face detection with unique IDs
- Real-time YOLO object detection with bounding boxes and IDs

✅ **World State**: Internal structured representation updated with perception and drives

✅ **Cognition**: LLM outputs decisions based on world state and memory familiarity

✅ **Executive**: Placeholder ensures safety and action validation

✅ **Action Interface**: Prints decisions to console

✅ **Memory**:
- Episodic memory stores events
- Semantic memory tracks objects and people with unique IDs and seen counts

✅ **Loop Architecture**:
- Perception runs continuously
- Cognition runs at configurable intervals

---

## Technology Stack

- **Language**: Python 3.11+
- **Computer Vision**: OpenCV, ultralytics (YOLOv8)
- **Data Structures**: dataclasses, typing
- **AI/LLM**: OpenAI API or local LLM for high-level reasoning
- **Future**: ROS2, Whisper, vector databases, GPIO/Arduino

---

## Roadmap

### Next Steps

1. **Perception Enhancements**
   - Pose estimation and semantic scene understanding
   - Merge face and YOLO person detections for unified IDs

2. **LLM Integration**
   - Replace stub with structured JSON output
   - Context-aware reasoning over memory and goals

3. **Memory System Improvements**
   - Long-term persistence (JSON/vector DB)
   - Forgetting, aging, and familiarity weighting

4. **Reactive Behaviors**
   - Automatic reactions to motion, environment changes, and people

5. **Visualization**
   - Overlay internal drives, goals, and memory insights on camera feed

6. **Hardware Integration**
   - Motor controllers via ROS2 or GPIO
   - Audio output for speech responses
   - Physical robot deployment

---

## Design Philosophy

- **Separation of Concerns**: Sensors, cognition, executive, and actuators are fully modular
- **Hybrid Intelligence**: LLM acts as strategist, not direct controller
- **Simulation-First**: Full system runs on PC before any hardware
- **Extensibility**: Easy to add new sensors, memory types, or actuators
- **Autonomy by Design**: Internal drives, world model, and reasoning loop enable self-driven behavior

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## License

This project is licensed under the MIT License.

---

## Acknowledgments

- YOLOv8 by Ultralytics
- OpenCV community
- Inspired by cognitive architectures and embodied AI research

---

**Project Noesis** – Building the foundation for truly autonomous embodied intelligence. 🤖🧠
