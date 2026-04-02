import traci
import time
import mrf_model

def run_simulation():
    # Use 'localhost' since we are running natively on the host instead of within Docker
    print("Connecting to SUMO Environment...")
    traci.init(port=8813, host="localhost")
    
    step = 0
    # Every 20 steps (2 seconds of simulation time) we consult the AI brain
    THINK_INTERVAL = 20
    
    # Determine the managed edges dynamically
    controlled_lanes = traci.trafficlight.getControlledLanes("center")
    incoming_edges = list(set([traci.lane.getEdgeID(lane) for lane in controlled_lanes]))
    
    ns_edges = [e for e in incoming_edges if 'north' in e or 'south' in e]
    ew_edges = [e for e in incoming_edges if 'east' in e or 'west' in e]
    
    print(f"Network Introspection Complete.")
    print(f"  -> Discovered N-S Axis Edges: {ns_edges}")
    print(f"  -> Discovered E-W Axis Edges: {ew_edges}")

    # Yellow light phase tracking
    is_yellow = False
    yellow_step_end = 0
    target_phase = -1
    
    while step < 5000:
        traci.simulationStep()
        
        # If yellow light is currently active, wait for it to finish
        if is_yellow:
            if step >= yellow_step_end:
                # Yellow sequence done, change to final target phase
                traci.trafficlight.setPhase("center", target_phase)
                is_yellow = False
        else:
            # Re-evaluate the MRF every THINK_INTERVAL
            if step % THINK_INTERVAL == 0:
                print(f"\n--- Simulation Step {step} ---")
                
                # --- 1. SENSE: Gather Data ---
                ns_queue = sum([traci.edge.getLastStepHaltingNumber(e) for e in ns_edges])
                ew_queue = sum([traci.edge.getLastStepHaltingNumber(e) for e in ew_edges])
                
                print(f"  [Sensors] NS Queue: {ns_queue} vehicles | EW Queue: {ew_queue} vehicles")
                
                # --- 2. THINK: Run MRF ---
                decision_phase = mrf_model.predict(ns_queue, ew_queue)
                current_phase = traci.trafficlight.getPhase("center")
                
                # --- 3. ACT: Change Lights ---
                # Valid Green phases: 0 (NS Green), 2 (EW Green)
                # Valid Yellow phases: 1 (NS Yellow), 3 (EW Yellow)
                if decision_phase != current_phase and decision_phase in [0, 2]:
                    # Need to switch - trigger the intermediate yellow
                    if current_phase == 0: 
                        print("  [Decision] Switching NS -> EW (Initiating Yellow)")
                        traci.trafficlight.setPhase("center", 1)
                        target_phase = decision_phase # 2
                        is_yellow = True
                        yellow_step_end = step + 30 # 3 seconds
                    elif current_phase == 2: 
                        print("  [Decision] Switching EW -> NS (Initiating Yellow)")
                        traci.trafficlight.setPhase("center", 3)
                        target_phase = decision_phase # 0
                        is_yellow = True
                        yellow_step_end = step + 30 # 3 seconds
                else:
                    dir_name = "N-S" if current_phase == 0 else "E-W"
                    print(f"  [Decision] Keeping {dir_name} Green")

        step += 1
        time.sleep(0.05) # Delay so it is watchable

    traci.close()

if __name__ == "__main__":
    run_simulation()
