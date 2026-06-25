import sys
import os
import json
import importlib
from unittest.mock import patch, MagicMock

import pytest

_webapp_src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'telephone_game_app', 'src')


@pytest.fixture
def webapp_client():
    """Create test client for the web application."""
    import matplotlib
    matplotlib.use('Agg')

    # Temporarily prioritize the webapp src path for imports
    sys.path.insert(0, _webapp_src)
    try:
        # Force reload to get the webapp's main, not root main
        if 'main' in sys.modules:
            _cached = sys.modules.pop('main')
        else:
            _cached = None

        import main as webapp_main
        webapp_main.app.config['TESTING'] = True
        with webapp_main.app.test_client() as client:
            yield client

        # Restore
        sys.modules.pop('main', None)
        if _cached is not None:
            sys.modules['main'] = _cached
    finally:
        sys.path.remove(_webapp_src)


class TestWebAppRoutes:
    def test_index_route(self, webapp_client):
        # The index route requires the static/index.html file to exist
        # Since we're testing the route logic, we check it doesn't 500
        response = webapp_client.get('/')
        # May be 404 if static file missing in test env, but shouldn't be 500
        assert response.status_code in (200, 404)

    def test_run_simulation_endpoint(self, webapp_client):
        with patch('main.Simulation') as MockSim:
            mock_sim = MagicMock()
            mock_sim.global_trust_scores = {i: 0.5 for i in range(10)}
            MockSim.return_value = mock_sim

            response = webapp_client.post('/api/run_simulation')
            assert response.status_code == 200
            data = response.get_json()
            assert 'trust_scores' in data
            assert 'plot' in data
            assert 'num_agents' in data
            assert 'num_timesteps' in data

    def test_run_simulation_returns_correct_timesteps(self, webapp_client):
        with patch('main.Simulation') as MockSim:
            mock_sim = MagicMock()
            mock_sim.global_trust_scores = {i: 0.5 for i in range(1000)}
            MockSim.return_value = mock_sim

            response = webapp_client.post('/api/run_simulation')
            data = response.get_json()
            assert data['num_agents'] == 1000
            assert data['num_timesteps'] == 50
            assert len(data['trust_scores']) == 50

    def test_run_simulation_error_handling(self, webapp_client):
        with patch('main.Simulation') as MockSim:
            MockSim.side_effect = Exception("Simulation failed")
            response = webapp_client.post('/api/run_simulation')
            assert response.status_code == 500
            data = response.get_json()
            assert 'error' in data
            assert 'Simulation failed' in data['error']

    def test_run_simulation_trust_scores_are_floats(self, webapp_client):
        with patch('main.Simulation') as MockSim:
            mock_sim = MagicMock()
            mock_sim.global_trust_scores = {i: 0.5 + (i * 0.001) for i in range(1000)}
            MockSim.return_value = mock_sim

            response = webapp_client.post('/api/run_simulation')
            data = response.get_json()
            for score in data['trust_scores']:
                assert isinstance(score, float)

    def test_run_simulation_plot_is_base64(self, webapp_client):
        with patch('main.Simulation') as MockSim:
            mock_sim = MagicMock()
            mock_sim.global_trust_scores = {i: 0.5 for i in range(1000)}
            MockSim.return_value = mock_sim

            response = webapp_client.post('/api/run_simulation')
            data = response.get_json()
            # Plot should be a valid base64 string
            import base64
            try:
                decoded = base64.b64decode(data['plot'])
                assert len(decoded) > 0
            except Exception:
                pytest.fail("Plot is not valid base64")
