import sys

import matplotlib.pyplot as plt

TRUST_SCORES_FILE = "trust_scores.txt"
OUTPUT_FILE = "average_trust_score.png"

# Read trust scores from file
trust_scores = []
try:
    with open(TRUST_SCORES_FILE, "r") as f:
        for line_num, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                trust_scores.append(float(stripped))
            except ValueError:
                print(
                    f"Warning: skipping malformed value on line {line_num}: {stripped!r}",
                    file=sys.stderr,
                )
except FileNotFoundError:
    print(f"Error: '{TRUST_SCORES_FILE}' not found. Run the simulation first.", file=sys.stderr)
    sys.exit(1)
except OSError as e:
    print(f"Error reading '{TRUST_SCORES_FILE}': {e}", file=sys.stderr)
    sys.exit(1)

if not trust_scores:
    print(f"Error: no valid trust scores found in '{TRUST_SCORES_FILE}'.", file=sys.stderr)
    sys.exit(1)

# Plotting
plt.figure(figsize=(10, 6))
plt.plot(trust_scores)
plt.title("Average Trust Score Over Time")
plt.xlabel("Timestep")
plt.ylabel("Average Trust Score")
plt.grid(True)

try:
    plt.savefig(OUTPUT_FILE)
    print(f"Plot saved to {OUTPUT_FILE}")
except OSError as e:
    print(f"Error saving plot: {e}", file=sys.stderr)
    sys.exit(1)
finally:
    plt.close()


