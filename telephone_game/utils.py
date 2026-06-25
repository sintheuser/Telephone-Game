import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from telephone_game.simulation import Simulation


DEFAULT_TRUST = 0.5


def compute_average_trust(global_trust_scores):
    """Compute the average trust score from the global trust dictionary."""
    total_trust = sum(global_trust_scores.values())
    num_relationships = len(global_trust_scores)
    if num_relationships > 0:
        return total_trust / num_relationships
    return DEFAULT_TRUST


def run_simulation_with_tracking(num_agents, num_timesteps, on_timestep=None):
    """Run a simulation and return trust scores over time.

    Args:
        num_agents: Number of agents in the simulation.
        num_timesteps: Number of timesteps to run.
        on_timestep: Optional callback(timestep_index, avg_trust) called each step.

    Returns:
        List of average trust scores, one per timestep.
    """
    simulation = Simulation(num_agents)
    trust_scores_over_time = []

    for t in range(num_timesteps):
        simulation.run_timestep()
        avg_trust = compute_average_trust(simulation.global_trust_scores)
        trust_scores_over_time.append(avg_trust)
        if on_timestep:
            on_timestep(t, avg_trust)

    return trust_scores_over_time


def save_trust_scores(trust_scores, filepath):
    """Write trust scores to a text file, one per line."""
    with open(filepath, "w") as f:
        for score in trust_scores:
            f.write(f"{score}\n")


def load_trust_scores(filepath):
    """Read trust scores from a text file."""
    trust_scores = []
    with open(filepath, "r") as f:
        for line in f:
            trust_scores.append(float(line.strip()))
    return trust_scores


def plot_trust_scores(trust_scores, save_path=None):
    """Generate a trust score plot and optionally save to a file.

    Args:
        trust_scores: List of average trust scores over time.
        save_path: If provided, save the plot as a PNG to this path.

    Returns:
        PNG image bytes of the plot.
    """
    plt.figure(figsize=(10, 6))
    plt.plot(trust_scores)
    plt.title("Average Trust Score Over Time")
    plt.xlabel("Timestep")
    plt.ylabel("Average Trust Score")
    plt.grid(True)

    if save_path:
        plt.savefig(save_path)

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    png_bytes = img.getvalue()
    plt.close()

    return png_bytes
