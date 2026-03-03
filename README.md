# Project Noesis – Autonomous Cognitive Infrastructure for Embodied Agents

![Perception Pipeline](doc/assets/perception_pipeline.png)

## Overview

**Project Noesis** is a hybrid cognitive framework designed to simulate autonomous decision-making in embodied agents (robots) using structured perception, internal world modeling, and reasoning powered by language models.

The goal is to create **a hardware-agnostic "robot brain"** that can:

- Take input from sensors (camera, microphone, other sensors)
- Build a structured internal representation of the environment (world state)
- Maintain internal drives, goals, and memory
- Reason autonomously using a **hybrid multi-threaded architecture**:
  * **Main thread**: Smooth real-time perception (24-30 FPS)
  * **Cognition thread**: Independent LLM reasoning (0.3-0.5s decisions)
- Output abstract actions that can be mapped to real motors or actuators

The project is **simulation-first**, meaning it runs entirely on a standard computer with placeholders for sensors and actuators before being deployed to physical robots.

---

## Key Features

### Multi-threaded Architecture
- **Main Thread**: Continuous video perception and memory updates (24-30 FPS, never blocked)
- **Cognition Thread**: Independent LLM-based decision making (every 3 seconds)
- **Thread-safe Queue**: Safe communication between threads
- Result: Smooth video + fast LLM reasoning without blocking each other

### Structured World State
- Maintains perception, objects, people, goals, internal drives, and action history
- Extendable schema for spatial maps, belief states, battery levels, and more

### Hybrid Cognitive Loop
- **LLM Strategist**: High-level reasoning with llama3.2:1b (0.3-0.5s latency)
- **Deterministic Executive**: Validates and executes safe actions
- **Automatic Fallback**: Rule-based logic if LLM unavailable (100% reliable)
- Supports internal drives like curiosity, focus, and mood

### Modular Perception Pipeline
- Webcam input processed into structured semantic data at 24-30 FPS
- Real-time **YOLOv8 object detection** with bounding boxes
- **Haar cascade face detection** for unique ID tracking
- Motion and environment brightness detection
- Optional microphone input for speech and audio perception
- **Non-blocking**: Perception never waits for LLM

### Memory Subsystem
- **Episodic memory**: Logs events and actions with timestamps
- **Semantic memory**: Tracks objects and people with unique IDs and familiarity counts
- **Newness detection**: Entities with low seen_count trigger focused attention
- **Curious behavior**: New entities prioritized over familiar ones

### Action Abstraction
- LLM chooses from: `idle`, `observe_new_person`, `inspect_new_object`, `focus_on_motion`, `explore`, etc.
- Currently displays decisions with visual feedback
- Designed to connect to real-world robot actuators in the future

### Fast LLM Inference
- **Model**: llama3.2:1b (1 billion parameters, ultra-lightweight)
- **Response Time**: 0.3-0.5 seconds per decision
- **Backend**: Ollama (local LLM inference, no API calls)
- **Memory**: ~1GB footprint
- **Minimal Prompts**: Context-focused for fast, reliable JSON output

### Simulation-Ready
- All sensor input, world state, and reasoning loops run on a standard PC
- Modular design allows easy swap-in of real sensors and actuators
- 4GB RAM minimum, 8GB recommended
- No GPU required (optional for faster perception)

---

## Architecture

```
MAIN THREAD (Perception - 24-30 FPS)    COGNITION THREAD (Brain - Every 3s)
┌─────────────────────────────────┐     ┌─────────────────────────────────┐
│                                 │     │                                 │
│  ┌──────────────┐               │     │  ┌──────────────────────────┐   │
│  │   Camera     │               │     │  │  World State (Shared)    │   │
│  │   Input      │               │     │  │  - Perception            │   │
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

## Quick Start

### Prerequisites
- Python 3.11+
- Webcam or USB camera
- 4GB RAM minimum
- Ollama (for llama3.2:1b)

### 1. Install Ollama

Download from: https://ollama.ai

### 2. Pull the LLM Model

```bash
ollama pull llama3.2:1b
```

This downloads the ultra-fast 1B parameter model (~1GB).

### 3. Clone the Repository

```bash
git clone https://github.com/Davidpereira2803/project_noesis
cd project_noesis
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Start Ollama Service

```bash
ollama serve
```

This runs in the background. Leave it running.

### 6. Run Project Noesis

```bash
python main.py
```

### What You'll See

✅ **Smooth 24-30 FPS video** with real-time updates  
✅ **Blue bounding boxes** around detected people  
✅ **Yellow bounding boxes** around detected objects  
✅ **FPS counter** in top-left showing actual performance  
✅ **LLM decisions** every 3 seconds with action and reason  
✅ **Thinking...** indicator when brain is processing  
✅ **Overlay text** showing environment, motion, people, and objects  

**Press `q` in the video window to quit.**

---

## Usage

### Main Loop Architecture

The system runs two independent threads:

#### Main Thread (Perception & Rendering)
- Captures frames from webcam at 24-30 FPS
- Detects people and objects in real-time
- Updates world state and memory
- Renders video with overlays and bounding boxes
- **Never blocked by LLM** (runs smoothly regardless of brain latency)

#### Cognition Thread (LLM Reasoning)
- Makes decisions every 3 seconds
- Takes 0.3-0.5 seconds per decision
- Analyzes perception and memory
- Generates JSON actions
- Falls back to rule-based logic if LLM unavailable
- **Does not block video feed**

### Configuration

#### LLM Settings (`config/llm_config.yaml`)

```yaml
ollama:
  url: "http://localhost:11434/api/generate"
  model: "llama3.2:1b"  # Ultra-fast model
  timeout: 5            # Reduced timeout
  
  options:
    temperature: 0.1    # Very predictable responses
    top_p: 0.9
    num_predict: 40     # Short responses only

logging:
  log_prompts: false    # Advanced debugging
  log_responses: false
  log_timing: false
```

**Tuning Tips:**
- **Lower `temperature`** (0.0-0.3): More predictable, consistent decisions
- **Higher `temperature`** (0.5-0.9): More creative/varied decisions
- **Lower `num_predict`**: Faster responses
- **Higher `num_predict`**: More detailed responses

#### General Settings (`config/settings.yaml`)

Adjust perception thresholds, internal drives, and other parameters.

---

## Project Structure

```
project_noesis/
│
├── main.py                  # Multi-threaded main loop
│
├── config/                  # Configuration files
│   ├── llm_config.yaml      # LLM settings (model, speed, logging)
│   └── settings.yaml        # General agent settings
│
├── noesis/
│   ├── perception/          # Real-time sensor processing
│   │   ├── camera.py        # Webcam capture
│   │   ├── processor.py     # Frame analysis & tracking
│   │   ├── yolo_detector.py # YOLO object detection
│   │   └── tracker.py       # Entity tracking with unique IDs
│   │
│   ├── world/               # Structured world state
│   │   ├── schema.py        # World state definitions
│   │   └── updater.py       # World state updates
│   │
│   ├── memory/              # Memory systems
│   │   ├── episodic.py      # Event logging over time
│   │   ├── semantic.py      # Object/person familiarity tracking
│   │   └── retrieval.py     # Memory queries
│   │
│   ├── cognition/           # LLM-based reasoning
│   │   ├── llm_brain.py     # LLM decision maker (llama3.2:1b)
│   │   ├── planner.py       # Goal planning
│   │   ├── goal_manager.py  # Internal drive management
│   │   └── self_reflection.py # Future: self-awareness
│   │
│   ├── executive/           # Safety & validation
│   │   ├── validator.py     # Safety checks
│   │   └── policy.py        # Action policies
│   │
│   ├── interface/           # Action abstraction
│   │   ├── action_interface.py
│   │   └── placeholders.py  # Action execution placeholders
│   │
│   └── utils/               # Utilities
│       ├── logger.py        # Logging utilities
│       └── timers.py        # Performance tracking
│
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── StatusDescription.md    # Detailed project status
└── StatusDescription.json  # Machine-readable status
```

---

## Current Implementation Status

### ✅ Perception
- Real-time camera capture (24-30 FPS)
- YOLOv8 object detection with bounding boxes
- Haar cascade face detection with unique IDs
- Motion detection
- Environment brightness classification
- Entity tracking across frames

### ✅ World State
- Structured internal representation
- Continuous perception updates
- Internal drives (energy, curiosity, focus, mood)
- Semantically rich entity tracking

### ✅ Multi-threaded Architecture
- Main thread: Smooth 24-30 FPS perception
- Cognition thread: Independent LLM reasoning every 3 seconds
- Thread-safe queue for decision passing
- No blocking between threads

### ✅ Cognition
- llama3.2:1b LLM integration via Ollama
- 0.3-0.5 second decision latency
- Minimal JSON prompts for reliability
- Automatic fallback to rule-based logic

### ✅ Memory
- Episodic memory with timestamps
- Semantic memory with unique IDs and seen counts
- Newness detection (seen_count ≤ 1)
- Curiosity-driven attention

### ✅ Visual Feedback
- FPS counter (real-time performance)
- Bounding boxes (people in blue, objects in yellow)
- Overlay text (environment, motion, entities, decisions)
- "Thinking..." indicator when brain is active

---

## Technology Stack

- **Language**: Python 3.11+
- **Computer Vision**: OpenCV, ultralytics (YOLOv8)
- **LLM Backend**: Ollama + llama3.2:1b
- **Threading**: Python threading + queue
- **Data**: dataclasses, pyyaml
- **Future**: ROS2, Whisper, vector DBs, GPIO/Arduino

---

## Performance Metrics

| Metric | Value | Status |
|--------|-------|--------|
| Video FPS | 24-30 FPS | ✅ Smooth |
| LLM Response Time | 0.3-0.5s | ✅ Fast |
| Cognition Frequency | Every 3 seconds | ✅ Independent |
| Memory Footprint | ~1GB | ✅ Efficient |
| Video Thread Blocking | 0ms | ✅ Non-blocking |

---

## Roadmap

### Phase 1: Core (Current) ✅
- [x] Multi-threaded architecture
- [x] Smooth video perception (24-30 FPS)
- [x] LLM integration (llama3.2:1b)
- [x] Memory systems (episodic + semantic)
- [x] Visual feedback and FPS display
- [x] Automatic fallback logic

### Phase 2: Perception Enhancements
- [ ] Pose estimation for body tracking
- [ ] Semantic scene understanding
- [ ] Merge face + YOLO detections for unified person IDs
- [ ] Audio perception with speech recognition

### Phase 3: LLM & Reasoning Improvements
- [ ] Memory-aware decision making
- [ ] Goal-oriented reasoning
- [ ] Self-reflection on past decisions
- [ ] Longer LLM context windows

### Phase 4: Memory System Enhancements
- [ ] Long-term persistence (database storage)
- [ ] Forgetting mechanisms (temporal decay)
- [ ] Relationship tracking between entities
- [ ] Vector embeddings for semantic search

### Phase 5: Behavioral Enhancements
- [ ] Startle response to sudden motion
- [ ] Attention-grabbing algorithm
- [ ] Social interaction patterns
- [ ] Habituation to repeated stimuli

### Phase 6: Recording & Visualization
- [ ] Overlay internal drives on video
- [ ] Memory introspection views
- [ ] Decision explanation dashboard
- [ ] Performance profiling

### Phase 7: Hardware Integration
- [ ] ROS2 integration
- [ ] Servo control for camera pan/tilt
- [ ] Audio output for speech synthesis
- [ ] LED feedback for internal state
- [ ] Physical robot deployment

---

## Design Philosophy

- **Separation of Concerns**: Sensors, cognition, executive, and actuators are fully modular
- **Hybrid Intelligence**: LLM acts as high-level strategist, not direct controller
- **Non-blocking Architecture**: Perception never waits for cognition
- **Simulation-First**: Full system runs on PC before any hardware
- **Extensibility**: Easy to add new sensors, memory types, or actuators
- **Autonomy by Design**: Internal drives, world model, and reasoning loop enable self-driven behavior
- **Speed Over Perfection**: Fast decisions with small models over perfect decisions with large models

---

## Troubleshooting

### Issue: Video feed is choppy/slow

**Solution**: Video should be smooth at 24-30 FPS. If not:
1. Close other applications
2. Check CPU usage (Task Manager / Activity Monitor)
3. Verify camera is not in use by other apps
4. Reduce YOLO detection complexity if needed

### Issue: LLM decisions appear to hang

**Solution**: LLM runs in a separate thread, so it won't block video. However:
1. Ensure Ollama is running (`ollama serve`)
2. Check internet connection (if using remote LLM)
3. Verify model is downloaded (`ollama list`)

### Issue: Out of memory error

**Solution**: llama3.2:1b requires ~1GB, plus OS overhead:
1. Close other applications
2. Upgrade to 8GB+ RAM
3. Use a smaller model if needed

### Issue: YOLO model not downloading

**Solution**: Check internet connection and disk space:
1. Ensure ~500MB free disk space
2. Run `python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"`
3. Model will auto-download on first run

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see LICENSE file for details.

---

## Acknowledgments

- **YOLOv8** by Ultralytics for object detection
- **OpenCV** community for computer vision tools
- **Ollama** for local LLM inference
- **Meta's Llama** for the language model
- Inspired by cognitive architectures and embodied AI research

---

## Citation

If you use Project Noesis in your research, please cite:

```bibtex
@software{noesis2025,
  title={Project Noesis: Autonomous Cognitive Infrastructure for Embodied Agents},
  author={Pereira, David},
  url={https://github.com/Davidpereira2803/project_noesis},
  year={2026}
}
```

---

**Project Noesis** – Building the foundation for truly autonomous embodied intelligence.

---

## Quick Links

- 📚 [Detailed Status](StatusDescription.md)
- 📊 [JSON Status](StatusDescription.json)
- 🐛 [Report Issues](https://github.com/Davidpereira2803/project_noesis/issues)