# VINA · Virtual Intelligence Neural Agent

VINA is a personal voice assistant project. The idea is to let one shared core interpret a request, remember the conversation and route it to the right module.

![VINA Core connects to the VINA Home prototype and two proposed modules, VINA Guardian and VINA Drive.](ecosystem.svg)

**VINA Home** is the prototype explored below. **VINA Guardian** and **VINA Drive** are concepts for future work. Guardian would flag unusual events and send alerts. Drive would help interpret electric vehicle battery data such as cell voltages and temperatures.

## VINA Home · Lighting demo

**What should a voice assistant say when it sends a command but never hears back from the device?**

This simulation follows one conversation from a vague request to a confirmed change in brightness, then introduces a device timeout.

![Simulated conversation. A lamp turns on at 20%, increases to 30%, stops responding and reconnects at 35%.](replay.svg)

[Run the Python demo](#run-the-demo) · [Read the code](demo.py) · [Inspect the tests](test_demo.py)

## How the pieces fit together

The full project connects speech recognition, conversation context and home automation. This diagram shows the roles of those components without exposing a real installation.

```mermaid
flowchart LR
    A[Speech] --> B[Local transcription]
    B --> C[Python assistant]
    C -->|Request| D[Home Assistant]
    D -->|Command| E[ESP32 lighting]
    F[Sensors] --> D
    D -->|State| C
    C --> G[Spoken reply]
```

The [earlier Ariana project](https://github.com/Infaber/Assistant) provides public context for the voice interface. VINA's main codebase stays private. The code here is a standalone illustration written for this portfolio with AI assistance. It uses scripted text, a small rule-based parser and a simulated lamp. It needs no microphone, credentials, network or hardware.

## Follow a conversation

| Input | Decision | Confirmed brightness |
| --- | --- | --- |
| “It's a little dark in here.” | Ask before switching on the light. | Initially off |
| “Yeah, but keep them dim.” | Use the pending question to interpret the reply. | 20% |
| “Make it a little brighter.” | Add ten percentage points to the last confirmed value. | 30% |
| “Set the lights to 65%” | Simulate a timeout and clear the last confirmation. | Unknown |
| “Set the lights to 35%” | A new absolute command succeeds after reconnection. | 35% |

**Why clear the confirmation?** A missing reply leaves two possibilities in a real system. The command may have failed, or the device may have changed while the reply was lost. The simulator models the first case. In either case, the assistant needs a fresh reading or a confirmed absolute command before it can safely calculate a relative change.

## Run the demo

Use Python 3.10 or newer. From the repository directory:

```sh
python3 demo.py
python3 -m unittest -v
python3 demo.py --interactive
```

In interactive mode, try the following lines in order. The demo accepts the phrases in the table and whole percentages from 0 to 100. Use `/quit` to exit.

```text
Set the lights to 95%
Make it a little brighter.
/offline
Set the lights to 65%
/online
Make it a little brighter.
Set the lights to 35%
/quit
```

The first increase stops at 100%. After the timeout, reconnecting alone does not establish the lamp's brightness. The next relative request asks for a starting value.

## What the tests cover

Six offline tests check confirmation, stale replies, relative adjustments, the upper limit, invalid input and timeout recovery. They exercise the simulator only. Speech recognition accuracy and physical device latency require separate hardware tests.
