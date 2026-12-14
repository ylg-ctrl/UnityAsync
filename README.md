# UnityAsync

A minimal, beginner-friendly learning prototype for an asynchronous turn-based game (Iterated Prisoner's Dilemma) built with a **Unity (C#)** client and a **Python** standard-library HTTP server.

No external APIs or third-party Python packages are required.

## Features

- **Lightweight Python HTTP Server** (`server/server.py`): Manages turn state, settles Prisoner's Dilemma payoffs, and logs each completed round to `server/experiment_log.csv`.
- **Rule-Based AI Opponent (Tit-for-Tat)**: Cooperates on Round 1, then copies Player 1's previous-round choice. Can be toggled off for manual 2-player mode.
- **Automated Unit Tests** (`server/test_server.py`): Verifies all 4 payoff combinations and the Tit-for-Tat bot logic using Python's built-in `unittest`.
- **Unity Client** (`Client/Assets/Scripts/Gamerunner.cs`): Submits player choices via HTTP `POST`, polls server status via HTTP `GET`, displays live round/choice/result text on screen with TextMeshPro (`TMP_Text`), and provides a `Use Bot` checkbox in the Inspector.

## Project Structure

```text
UnityAsync/
├── .gitattributes
├── README.md
├── server/
│   ├── server.py          # HTTP server, payoff rules, Tit-for-Tat bot, CSV logging
│   └── test_server.py     # Unit tests (Python unittest)
└── Client/
    └── Assets/
        ├── Scenes/MainScene.unity
        └── Scripts/Gamerunner.cs
```

## Quick Start

### 1. Run the Python Server

Make sure you have Python 3 installed, then run from the repository root:

```bash
python server/server.py
```

The server will start at `http://127.0.0.1:5000`.

### 2. Run Unit Tests

```bash
python server/test_server.py -v
```

### 3. Run the Unity Client

1. Open the `Client/` folder in Unity Editor.
2. Open the scene `Assets/Scenes/MainScene.unity`.
3. Select the GameObject with `Gamerunner` attached:
   - Check **Use Bot** for single-player vs. Tit-for-Tat AI.
   - Uncheck **Use Bot** for manual 2-player mode.
4. Press **Play** and click the P1/P2 buttons to observe on-screen updates.

## HTTP API Overview

- `GET /status`: Returns the current round state as JSON.
- `POST /submit`: Submits a player choice. Example body:
  ```json
  { "player": "P1", "choice": "Cooperate", "use_bot": true }
  ```

## Payoff Rules (Prisoner's Dilemma)

| P1 Choice | P2 Choice | P1 Score | P2 Score |
| :--- | :--- | :---: | :---: |
| Cooperate | Cooperate | +3 | +3 |
| Defect | Cooperate | +5 | 0 |
| Cooperate | Defect | 0 | +5 |
| Defect | Defect | +1 | +1 |
