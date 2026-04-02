from pgmpy.models import DiscreteMarkovNetwork
from pgmpy.factors.discrete import DiscreteFactor
from pgmpy.inference import BeliefPropagation

def build_mrf():
    """
    Builds the Markov Random Field mapped to traffic logic.
    """
    # Define an undirected graph
    model = DiscreteMarkovNetwork()
    
    # Node names
    ns_node = 'NS_Congestion'
    ew_node = 'EW_Congestion'
    light_node = 'Light_Phase'
    
    model.add_edges_from([(ns_node, light_node), 
                          (ew_node, light_node)])
    
    # Variables and states:
    # NS_Congestion: 0=Low, 1=High
    # EW_Congestion: 0=Low, 1=High
    # Light_Phase: 0=NS_Green, 1=EW_Green
    
    # Potential function mapping NS Congestion to Light Phase
    # [ [NS=0, Light=0], [NS=0, Light=1] ]
    # [ [NS=1, Light=0], [NS=1, Light=1] ]
    phi_ns = DiscreteFactor(
        variables=[ns_node, light_node], 
        cardinality=[2, 2], 
        values=[
            [0.5, 0.5], # If NS Low, no strong preference
            [0.9, 0.1]  # If NS High, highly prefer NS Green (Light=0)
        ]
    )
    
    # Potential function mapping EW Congestion to Light Phase
    phi_ew = DiscreteFactor(
        variables=[ew_node, light_node], 
        cardinality=[2, 2], 
        values=[
            [0.5, 0.5], # If EW Low, no strong preference
            [0.1, 0.9]  # If EW High, highly prefer EW Green (Light=1)
        ]
    )
    
    model.add_factors(phi_ns, phi_ew)
    return model

# Initialize model and inference engine
print("Initializing MRF Model (Belief Propagation)...")
mrf = build_mrf()
inference_engine = BeliefPropagation(mrf)

def predict(queue_ns, queue_ew):
    """
    Takes raw simulated car queues, discretizes them, and runs Belief Propagation
    to determine the optimal light phase.
    """
    # Discretize counts (>3 cars is considered 'High' congestion)
    ns_state = 1 if queue_ns > 3 else 0
    ew_state = 1 if queue_ew > 3 else 0
    
    evidence = {'NS_Congestion': ns_state, 'EW_Congestion': ew_state}
    
    # Query the marginal probability of the Light_Phase
    # The warning "found variables without factor..." doesn't appear for this simple MRF
    res = inference_engine.query(variables=['Light_Phase'], evidence=evidence)
    
    # Extract probabilities
    prob_ns_green = res.values[0]
    prob_ew_green = res.values[1]
    
    # Decide best phase based on highest MRF marginal probability
    best_phase_mrf = 0 if prob_ns_green >= prob_ew_green else 1
    
    # Map MRF phase to SUMO logic phase index:
    # MRF 0 = N-S Green -> SUMO phase 0
    # MRF 1 = E-W Green -> SUMO phase 2
    sumo_phase_decision = 0 if best_phase_mrf == 0 else 2
    
    print(f"    [MRF Stats] P(NS_Green)={prob_ns_green:.2f} | P(EW_Green)={prob_ew_green:.2f}")
    return sumo_phase_decision
