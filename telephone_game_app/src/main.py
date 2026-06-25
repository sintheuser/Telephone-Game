import sys
import os
import base64

from flask import Flask, jsonify, send_file
from flask_cors import CORS

# Add project root to path so the shared package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from telephone_game import run_simulation_with_tracking, plot_trust_scores

app = Flask(__name__, static_folder='static', template_folder='static')
CORS(app)


@app.route('/')
def index():
    return send_file('static/index.html')


@app.route('/api/run_simulation', methods=['POST'])
def run_simulation():
    try:
        NUM_AGENTS = 1000
        NUM_TIMESTEPS = 50

        trust_scores = run_simulation_with_tracking(NUM_AGENTS, NUM_TIMESTEPS)

        png_bytes = plot_trust_scores(trust_scores)
        plot_url = base64.b64encode(png_bytes).decode()

        return jsonify({
            'trust_scores': trust_scores,
            'plot': plot_url,
            'num_agents': NUM_AGENTS,
            'num_timesteps': NUM_TIMESTEPS,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
