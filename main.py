import sys

from simulation import Simulation

NUM_AGENTS = 10000
NUM_TIMESTEPS = 100

def main():
    try:
        simulation = Simulation(NUM_AGENTS)
    except ValueError as e:
        print(f"Failed to initialize simulation: {e}", file=sys.stderr)
        sys.exit(1)

    # Store trust scores over time for analysis
    trust_scores_over_time = []

    for t in range(NUM_TIMESTEPS):
        try:
            simulation.run_timestep()
        except (ValueError, RuntimeError) as e:
            print(f"Error during timestep {t+1}: {e}", file=sys.stderr)
            sys.exit(1)

        total_trust = sum(simulation.global_trust_scores.values())
        num_trust_relationships = len(simulation.global_trust_scores)
        
        if num_trust_relationships > 0:
            avg_trust = total_trust / num_trust_relationships
            trust_scores_over_time.append(avg_trust)
        else:
            trust_scores_over_time.append(0.5) # Default if no trust relationships yet

        print(f"Timestep {t+1}: Average Trust = {trust_scores_over_time[-1]:.4f}")

    print("Simulation finished.")
    print("Average trust scores over time:", trust_scores_over_time)

    try:
        with open("trust_scores.txt", "w") as f:
            for score in trust_scores_over_time:
                f.write(f"{score}\n")
        print("Trust scores saved to trust_scores.txt")
    except OSError as e:
        print(f"Failed to write trust scores file: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()


