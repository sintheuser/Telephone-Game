import sys
import os
import tempfile
from unittest.mock import patch
from io import StringIO

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import main, NUM_AGENTS, NUM_TIMESTEPS


class TestMainConstants:
    def test_num_agents(self):
        assert NUM_AGENTS == 10000

    def test_num_timesteps(self):
        assert NUM_TIMESTEPS == 100


class TestMain:
    @patch('main.NUM_AGENTS', 5)
    @patch('main.NUM_TIMESTEPS', 3)
    def test_main_runs_without_error(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        main()
        assert os.path.exists(tmp_path / "trust_scores.txt")

    @patch('main.NUM_AGENTS', 5)
    @patch('main.NUM_TIMESTEPS', 3)
    def test_main_writes_correct_number_of_scores(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        main()
        with open(tmp_path / "trust_scores.txt", "r") as f:
            lines = f.readlines()
        assert len(lines) == 3

    @patch('main.NUM_AGENTS', 5)
    @patch('main.NUM_TIMESTEPS', 3)
    def test_main_writes_valid_scores(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        main()
        with open(tmp_path / "trust_scores.txt", "r") as f:
            for line in f:
                score = float(line.strip())
                assert 0.0 <= score <= 1.0

    @patch('main.NUM_AGENTS', 5)
    @patch('main.NUM_TIMESTEPS', 3)
    def test_main_prints_output(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        main()
        captured = capsys.readouterr()
        assert "Timestep 1:" in captured.out
        assert "Simulation finished." in captured.out
        assert "Trust scores saved to trust_scores.txt" in captured.out
