from telephone_game import run_simulation_with_tracking, save_trust_scores

NUM_AGENTS = 10000
NUM_TIMESTEPS = 100


def main():
    def on_timestep(t, avg_trust):
        print(f"Timestep {t + 1}: Average Trust = {avg_trust:.4f}")

    trust_scores = run_simulation_with_tracking(
        NUM_AGENTS, NUM_TIMESTEPS, on_timestep=on_timestep
    )

    print("Simulation finished.")
    print("Average trust scores over time:", trust_scores)

    save_trust_scores(trust_scores, "trust_scores.txt")
    print("Trust scores saved to trust_scores.txt")


if __name__ == "__main__":
    main()
