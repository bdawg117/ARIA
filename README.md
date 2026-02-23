# A.R.I.A.
**Autonomous Reactive Intelligent Assistant**

A ROS2-based robotic AI assistant that combines local LLM inference, speech recognition, and text-to-speech to create a voice-driven robot controller.

---

## What it does

ARIA listens for voice or text input over ROS2, processes it through a local LLM, speaks a response using TTS, and can execute ROS2 commands like broadcasting messages, listing nodes/topics, controlling LEDs, and setting servo angles.

---

## Architecture

| Package | Type | Role |
|---|---|---|
| `aria_ai` | Python | AI brain — LLM inference, command parsing, ROS2 dispatch |
| `aria_legs` | C++ | Leg locomotion control |
| `mucky` | C++ | Motor/drive control |

---

## Dependencies

You need to set up the following **before** building:

### 1. llama.cpp
Clone and build [llama.cpp](https://github.com/ggerganov/llama.cpp) into your workspace root:
```bash
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
cmake -B build && cmake --build build --config Release
```

### 2. LLM Model — Microsoft Phi 3.5 Reasoning
Download the model and place it in `llama.cpp/models/`:
- Get it from [Hugging Face](https://huggingface.co/microsoft)
- The model path is configured in `src/aria_ai/aria_ai/aria.py`

### 3. Vosk (Speech Recognition)
Download a Vosk model and extract it into your workspace root:
- [vosk-model-en-us-0.22](https://alphacephei.com/vosk/models) (recommended, most accurate)
- [vosk-model-small-en-us-0.15](https://alphacephei.com/vosk/models) (lightweight alternative)

Install the Python package:
```bash
pip install vosk
```

### 4. Piper (Text-to-Speech)
Download the [Piper TTS](https://github.com/rhasspy/piper) binary and a voice model, and place them in `piper/`:
```
aria_cc/
└── piper/
    ├── piper              (binary)
    ├── models/
    │   └── en_US-*.onnx  (voice model)
    └── espeak-ng-data/
```

---

## Building

```bash
cd aria_cc
colcon build
source install/setup.bash
```

---

## Running

Each component runs as a separate ROS2 node:

```bash
# AI brain (LLM + command dispatch)
ros2 run aria_ai aria

# Text-to-speech output
ros2 run aria_ai aria_tts

# Voice input (microphone)
ros2 run aria_ai aria_ears

# Terminal input (keyboard)
ros2 run aria_ai aria_terminal
```

---

## Voice Commands

| You say | ARIA does |
|---|---|
| `"broadcast [message]"` | Publishes message to ROS2 |
| `"what topics do you see"` | Lists active ROS2 topics |
| `"show me the nodes"` | Lists active ROS2 nodes |
| `"system info"` | Runs ROS2 diagnostics |
| `"turn the light on/off"` | Toggles LED |
| `"set servo angle to [n]"` | Sets servo to angle in degrees |

---

## License
Apache-2.0
