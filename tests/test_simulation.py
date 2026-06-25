import sys
import os
import random

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation import Agent, Simulation, string_distance


class TestStringDistance:
    def test_identical_strings(self):
        assert string_distance("abcdef", "abcdef") == 0

    def test_completely_different_strings(self):
        assert string_distance("aaaaaa", "bbbbbb") == 6

    def test_one_character_different(self):
        assert string_distance("abcdef", "xbcdef") == 1

    def test_multiple_characters_different(self):
        assert string_distance("abcdef", "xbxdxf") == 3

    def test_empty_strings(self):
        assert string_distance("", "") == 0

    def test_different_length_strings(self):
        # zip only compares up to the shortest string
        assert string_distance("abc", "abcdef") == 0

    def test_single_character_strings(self):
        assert string_distance("a", "b") == 1
        assert string_distance("a", "a") == 0


class TestAgent:
    def test_init(self):
        agent = Agent(5)
        assert agent.agent_id == 5
        assert agent.memory == []
        assert agent.mu == 0.0
        assert agent.sigma == 0.1

    def test_alter_string_returns_same_length(self):
        agent = Agent(0)
        input_str = "abcdef"
        result = agent.alter_string(input_str)
        assert len(result) == len(input_str)

    def test_alter_string_returns_lowercase(self):
        agent = Agent(0)
        input_str = "abcdef"
        for _ in range(100):
            result = agent.alter_string(input_str)
            assert result.islower()

    def test_alter_string_with_high_mu_alters_more(self):
        agent = Agent(0)
        agent.mu = 10.0  # Very high, should always alter
        agent.sigma = 0.01
        input_str = "abcdef"
        altered_count = 0
        for _ in range(50):
            result = agent.alter_string(input_str)
            if result != input_str:
                altered_count += 1
        # With mu=10.0, should almost always alter
        assert altered_count > 40

    def test_alter_string_with_low_mu_preserves(self):
        agent = Agent(0)
        agent.mu = -10.0  # Very low, should never alter
        agent.sigma = 0.01
        input_str = "abcdef"
        for _ in range(50):
            result = agent.alter_string(input_str)
            assert result == input_str

    def test_alter_string_changes_only_one_character(self):
        agent = Agent(0)
        agent.mu = 10.0  # Force alteration
        agent.sigma = 0.01
        input_str = "abcdef"
        random.seed(42)
        np.random.seed(42)
        for _ in range(50):
            result = agent.alter_string(input_str)
            if result != input_str:
                diff_count = sum(1 for a, b in zip(input_str, result) if a != b)
                assert diff_count == 1

    def test_update_memory(self):
        agent = Agent(0)
        agent.update_memory("abcdef", "abxdef", "abcdef")
        assert len(agent.memory) == 1
        assert agent.memory[0]['original_input'] == "abcdef"
        assert agent.memory[0]['final_output'] == "abxdef"
        assert agent.memory[0]['own_output'] == "abcdef"

    def test_update_memory_accumulates(self):
        agent = Agent(0)
        agent.update_memory("aaa", "bbb", "aaa")
        agent.update_memory("ccc", "ddd", "ccc")
        assert len(agent.memory) == 2

    def test_update_trust_is_noop(self):
        agent = Agent(0)
        # update_trust is a pass-through, just ensure it doesn't error
        agent.update_trust({0: 0.5, 1: 0.7}, "abcdef")

    def test_update_distribution_empty_scores(self):
        agent = Agent(0)
        original_mu = agent.mu
        original_sigma = agent.sigma
        agent.update_distribution({})
        assert agent.mu == original_mu
        assert agent.sigma == original_sigma

    def test_update_distribution_single_agent(self):
        agent = Agent(0)
        original_mu = agent.mu
        original_sigma = agent.sigma
        # Only self in the trust scores, no other agents
        agent.update_distribution({0: 0.5})
        assert agent.mu == original_mu
        assert agent.sigma == original_sigma

    def test_update_distribution_high_trust_decreases_mu(self):
        agent = Agent(0)
        agent.mu = 0.5
        agent.sigma = 0.5
        # High trust from other agents means agent becomes less likely to alter
        high_trust = {0: 0.9, 1: 0.9, 2: 0.9}
        agent.update_distribution(high_trust)
        # target_mu = 1.0 - 0.9 = 0.1, so mu should move toward 0.1
        assert agent.mu < 0.5

    def test_update_distribution_low_trust_increases_mu(self):
        agent = Agent(0)
        agent.mu = 0.1
        agent.sigma = 0.1
        # Low trust means agent becomes more likely to alter
        low_trust = {0: 0.1, 1: 0.1, 2: 0.1}
        agent.update_distribution(low_trust)
        # target_mu = 1.0 - 0.1 = 0.9, so mu should move toward 0.9
        assert agent.mu > 0.1

    def test_update_distribution_clamps_mu(self):
        agent = Agent(0)
        agent.mu = 0.0
        # With high trust, target_mu is low, mu stays at 0
        high_trust = {0: 0.5, 1: 1.0}
        agent.update_distribution(high_trust)
        assert 0.0 <= agent.mu <= 1.0

    def test_update_distribution_clamps_sigma(self):
        agent = Agent(0)
        agent.sigma = 0.01
        # With high trust, target_sigma is low
        high_trust = {0: 0.5, 1: 1.0}
        agent.update_distribution(high_trust)
        assert 0.01 <= agent.sigma <= 1.0


class TestSimulation:
    def test_init(self):
        sim = Simulation(5)
        assert len(sim.agents) == 5
        assert len(sim.global_trust_scores) == 5
        assert all(score == 0.5 for score in sim.global_trust_scores.values())
        assert sim.current_input == ""
        assert sim.final_output == ""
        assert sim.timesteps == 0

    def test_init_agent_ids(self):
        sim = Simulation(3)
        assert sim.agents[0].agent_id == 0
        assert sim.agents[1].agent_id == 1
        assert sim.agents[2].agent_id == 2

    def test_generate_input_default_length(self):
        sim = Simulation(2)
        result = sim.generate_input()
        assert len(result) == 6
        assert result.isalpha()
        assert result.islower()

    def test_generate_input_custom_length(self):
        sim = Simulation(2)
        result = sim.generate_input(length=10)
        assert len(result) == 10
        assert result.islower()

    def test_generate_input_randomness(self):
        sim = Simulation(2)
        results = set(sim.generate_input() for _ in range(100))
        # Should generate multiple unique strings
        assert len(results) > 1

    def test_run_timestep_sets_input_and_output(self):
        sim = Simulation(3)
        sim.run_timestep()
        assert len(sim.current_input) == 6
        assert len(sim.final_output) == 6

    def test_run_timestep_updates_agent_memory(self):
        sim = Simulation(3)
        sim.run_timestep()
        for agent in sim.agents:
            assert len(agent.memory) == 1

    def test_run_timestep_updates_trust_scores(self):
        sim = Simulation(3)
        # Run enough timesteps for trust to potentially change
        initial_trust = dict(sim.global_trust_scores)
        for _ in range(10):
            sim.run_timestep()
        # Trust scores should still be valid (between 0 and 1)
        for score in sim.global_trust_scores.values():
            assert 0.0 <= score <= 1.0

    def test_run_multiple_timesteps(self):
        sim = Simulation(5)
        for _ in range(10):
            sim.run_timestep()
        # Each agent should have 10 memories
        for agent in sim.agents:
            assert len(agent.memory) == 10

    def test_trust_scores_bounded(self):
        sim = Simulation(10)
        for _ in range(50):
            sim.run_timestep()
        for score in sim.global_trust_scores.values():
            assert 0.0 <= score <= 1.0

    def test_single_agent_simulation(self):
        sim = Simulation(1)
        sim.run_timestep()
        assert len(sim.agents[0].memory) == 1
        assert sim.global_trust_scores[0] >= 0.0
        assert sim.global_trust_scores[0] <= 1.0

    def test_output_same_length_as_input(self):
        sim = Simulation(5)
        sim.run_timestep()
        assert len(sim.final_output) == len(sim.current_input)

    def test_no_alteration_preserves_string(self):
        # If all agents have very low mu, string should be preserved
        sim = Simulation(3)
        for agent in sim.agents:
            agent.mu = -100.0
            agent.sigma = 0.001
        sim.run_timestep()
        assert sim.final_output == sim.current_input
