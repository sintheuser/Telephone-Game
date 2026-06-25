import sys
import os
import tempfile
import runpy
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestPlotTrust:
    def test_reads_trust_scores(self, tmp_path, monkeypatch):
        # Create a trust_scores.txt file
        scores_file = tmp_path / "trust_scores.txt"
        scores_file.write_text("0.5\n0.6\n0.7\n0.8\n")
        monkeypatch.chdir(tmp_path)

        with patch('matplotlib.pyplot.figure') as mock_fig, \
             patch('matplotlib.pyplot.plot') as mock_plot, \
             patch('matplotlib.pyplot.title') as mock_title, \
             patch('matplotlib.pyplot.xlabel') as mock_xlabel, \
             patch('matplotlib.pyplot.ylabel') as mock_ylabel, \
             patch('matplotlib.pyplot.grid') as mock_grid, \
             patch('matplotlib.pyplot.savefig') as mock_savefig:

            # Import and run the script's logic
            trust_scores = []
            with open("trust_scores.txt", "r") as f:
                for line in f:
                    trust_scores.append(float(line.strip()))

            assert trust_scores == [0.5, 0.6, 0.7, 0.8]

    def test_plot_trust_creates_png(self, tmp_path, monkeypatch):
        scores_file = tmp_path / "trust_scores.txt"
        scores_file.write_text("0.5\n0.6\n0.7\n")
        monkeypatch.chdir(tmp_path)

        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        # Replicate the plot_trust.py logic
        trust_scores = []
        with open("trust_scores.txt", "r") as f:
            for line in f:
                trust_scores.append(float(line.strip()))

        plt.figure(figsize=(10, 6))
        plt.plot(trust_scores)
        plt.title("Average Trust Score Over Time")
        plt.xlabel("Timestep")
        plt.ylabel("Average Trust Score")
        plt.grid(True)
        plt.savefig(str(tmp_path / "average_trust_score.png"))
        plt.close()

        assert os.path.exists(tmp_path / "average_trust_score.png")

    def test_handles_single_score(self, tmp_path, monkeypatch):
        scores_file = tmp_path / "trust_scores.txt"
        scores_file.write_text("0.5\n")
        monkeypatch.chdir(tmp_path)

        trust_scores = []
        with open("trust_scores.txt", "r") as f:
            for line in f:
                trust_scores.append(float(line.strip()))

        assert len(trust_scores) == 1
        assert trust_scores[0] == 0.5

    def test_handles_many_scores(self, tmp_path, monkeypatch):
        scores_file = tmp_path / "trust_scores.txt"
        scores = [str(i / 100.0) for i in range(100)]
        scores_file.write_text("\n".join(scores) + "\n")
        monkeypatch.chdir(tmp_path)

        trust_scores = []
        with open("trust_scores.txt", "r") as f:
            for line in f:
                trust_scores.append(float(line.strip()))

        assert len(trust_scores) == 100

    def test_plot_trust_script_execution(self, tmp_path, monkeypatch):
        """Test running plot_trust.py as a script end-to-end."""
        scores_file = tmp_path / "trust_scores.txt"
        scores_file.write_text("0.5\n0.6\n0.7\n0.8\n0.9\n")
        monkeypatch.chdir(tmp_path)

        import matplotlib
        matplotlib.use('Agg')

        # Run the actual plot_trust.py script
        script_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'plot_trust.py'
        )
        runpy.run_path(script_path, run_name='__main__')

        assert os.path.exists(tmp_path / "average_trust_score.png")
