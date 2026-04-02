# MRF Traffic Optimizer

This project bridges Eclipse SUMO and a custom AI Brain (powered by Markov Random Fields) to intelligently optimize traffic flow at a complex multi-lane intersection.

## Project Architecture
- `map_environment/`: Contains complex SUMO configurations simulating a heavy-traffic 12-lane metropolitan intersection natively on the host.
- `ai_brain/`: Contains the AI logic (built using `pgmpy` and Bayesian Belief Propagation).
- `run_project.ps1`: Single-click automated startup script.

## Quick Start

### 1. Requirements
- Download and install **Eclipse SUMO**.
- Make sure you are using a Python virtual environment (e.g., `.venv`) with the required dependencies installed:
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  pip install -r ai_brain/requirements.txt
  ```

### 2. Run the Simulation
We have provided an automated wrapper script to launch both the map simulation server and the AI client simultaneously:

```powershell
.\run_project.ps1
```

*This script will pop open the SUMO GUI visual environment and a secondary Command Prompt showing the real-time AI logic.*

## How The AI Works
Instead of using fixed timing logic, the intersection is driven by an AI model that dynamically senses the halting queue lengths on all active incident lanes. It applies a Bayesian `DiscreteMarkovNetwork` to factor probabilities of gridlock continuously, seamlessly switching traffic lights based strictly on demand and congestion relief weighting.
