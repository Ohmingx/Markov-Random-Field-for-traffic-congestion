# MRF Traffic Optimizer: Detailed Project Report

## 1. Introduction
Modern urban traffic networks frequently suffer from severe congestion due to inflexible, statically timed traffic light controllers. These systems cannot adapt to fluctuating demands. This project introduces a dynamic, AI-driven alternative employing **Markov Random Fields (MRFs)** to probabilistically deduce real-time gridlock and adaptively control traffic signals through inference modeling.

By pairing an advanced traffic microsimulator with a probabilistic graphical model backend, this framework proves that intelligent edge devices can dramatically alleviate traffic pressure across complex multi-lane junctions.

---

## 2. Theoretical Foundation

### 2.1 Markov Random Fields (MRF)
A Markov Random Field is an undirected graphical model that encodes probabilistic relationships between variables. Unlike Bayesian networks which employ directed acyclic graphs to define causation, MRFs utilize undirected edges to represent pairwise symmetric correlations, making them perfect for spatial problems (like adjacent road congestion where traffic states continuously bleed into one another).

In our system:
- **Nodes** correspond to specific queues (e.g., North-South traffic, East-West traffic) and the hidden state variable (the optimal Traffic Light Phase).
- **Factors (Potentials)** define the domain logic. A factor maps states of connected nodes to a real-valued score representing affinity. For instance, `if NS_queue == High and Light_Phase == NS_Green`, the potential score is extremely high.

### 2.2 Bayesian Belief Propagation
To determine the best phase, the system uses "Belief Propagation" (a message-passing algorithm). The sensor nodes pass their "evidence" (real-world car counts) to the core decision node, which continuously updates its marginal probabilities for every available phase. The phase possessing the highest marginal probability implies the most significant network relief opportunity.

---

## 3. Technology Stack

### 3.1 Eclipse SUMO (Simulation of Urban MObility)
SUMO constitutes the physics engine and map environment. Due to its microscopic simulation nature, every vehicle computes its own sub-second acceleration profile, lane-change desire, and car-following model (Krauss model).
- **Multi-Lane Complex Intersections**: The project generates massive authentic 12-lane metropolitan traffic networks natively using `netconvert`.
- **Stochastic Flow Generation**: Uses probabilistic XML `<flow>` tags to create highly randomized traffic swarms that test the AI.

### 3.2 TraCI (Traffic Control Interface)
TraCI establishes a local TCP socket bridge (Port 8813) allowing external Python applications to peek into the simulation. 
- The AI uses TraCI to intercept active frame renders, query sensors (e.g., `traci.edge.getLastStepHaltingNumber`), and forcibly override traffic light state vectors.

### 3.3 Python Brain (`pgmpy` & `networkx`)
The Python backend processes everything seamlessly:
- Uses `networkx` to store the hidden graphical dependencies natively.
- Employs `pgmpy` (Probabilistic Graphical Models in Python) to instanciate the `DiscreteMarkovNetwork`, define the multidimensional `DiscreteFactor` tensors, and execute the massive mathematical `BeliefPropagation` inference routines in fractions of a second.

---

## 4. Implementation Details

1. **Introspection Phase**: The AI scripts do not utilize hardcoded roads. They use `traci.trafficlight.getControlledLanes` to map out the entire intersection dynamically.
2. **Sensing Phase**: Every few seconds, the edge-device queries the halting vehicles across all opposing axis arrays.
3. **Inference Phase**: The halting values are boolean-discretized into High/Low thresholds and fed into the `pgmpy` engine.
4. **Action Phase**: If the highest probability state advises a phase shift, the system safely triggers an intermediate "Yellow phase" transition buffer (mandatory for traffic collision avoidance) before executing the final green switch.

---

## 5. Conclusion
By fusing Eclipse SUMO with `pgmpy`, this project demonstrates a highly robust pipeline for designing, training, and deploying probabilistic graphical algorithms locally. The MRF logic successfully minimizes gridlock by favoring heavier congestion lanes in real time, serving as a scalable proof-of-concept for deploying Edge AI to physical city infrastructure.
