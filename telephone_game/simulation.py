import random
import string
import numpy as np


class Agent:
    def __init__(self, agent_id):
        self.agent_id = agent_id
        self.memory = []
        self.mu = 0.0
        self.sigma = 0.1

    def alter_string(self, input_string):
        if np.random.normal(self.mu, self.sigma) > 0.5:
            pos = random.randint(0, len(input_string) - 1)
            char = random.choice(string.ascii_lowercase)
            return input_string[:pos] + char + input_string[pos + 1:]
        return input_string

    def update_memory(self, original_input, final_output, own_output):
        self.memory.append({
            'original_input': original_input,
            'final_output': final_output,
            'own_output': own_output,
        })

    def update_trust(self, global_trust_scores, final_output):
        pass

    def update_distribution(self, global_trust_scores):
        if not global_trust_scores:
            return

        total_trust = 0
        num_trusted_agents = 0
        for agent_id, trust_score in global_trust_scores.items():
            if agent_id != self.agent_id:
                total_trust += trust_score
                num_trusted_agents += 1

        if num_trusted_agents == 0:
            return

        avg_trust = total_trust / num_trusted_agents

        learning_rate_dist = 0.01

        target_mu = 1.0 - avg_trust
        target_sigma = 1.0 - avg_trust

        self.mu += learning_rate_dist * (target_mu - self.mu)
        self.sigma += learning_rate_dist * (target_sigma - self.sigma)

        self.mu = max(0.0, min(1.0, self.mu))
        self.sigma = max(0.01, min(1.0, self.sigma))


class Simulation:
    def __init__(self, num_agents):
        self.agents = [Agent(i) for i in range(num_agents)]
        self.global_trust_scores = {i: 0.5 for i in range(num_agents)}
        self.current_input = ""
        self.final_output = ""
        self.timesteps = 0

    def generate_input(self, length=6):
        return ''.join(random.choice(string.ascii_lowercase) for _ in range(length))

    def run_timestep(self):
        self.current_input = self.generate_input()
        message = self.current_input
        agent_outputs = []
        for agent in self.agents:
            message = agent.alter_string(message)
            agent_outputs.append(message)

        self.final_output = message

        for i, agent in enumerate(self.agents):
            own_output = agent_outputs[i] if i < len(agent_outputs) else ""
            agent.update_memory(self.current_input, self.final_output, own_output)

            deviation_from_original = string_distance(self.current_input, own_output)
            reliability_score = 1.0 - (deviation_from_original / 6.0)

            learning_rate = 0.05
            current_global_trust = self.global_trust_scores.get(agent.agent_id, 0.5)
            new_global_trust = current_global_trust + learning_rate * (reliability_score - current_global_trust)
            self.global_trust_scores[agent.agent_id] = max(0.0, min(1.0, new_global_trust))

        for agent in self.agents:
            agent.update_distribution(self.global_trust_scores)


def string_distance(s1, s2):
    return sum(c1 != c2 for c1, c2 in zip(s1, s2))
