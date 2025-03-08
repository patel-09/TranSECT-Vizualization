from flask import Flask, jsonify
from flask_cors import CORS
import plotly
import json
import sys
import os
import pandas as pd
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize Flask app
app = Flask(__name__)
CORS(app)

from visualisation_scripts.visualization_functions import (
    create_scatter_plot,
    create_box_plot
)

@app.route('/plots/scatter', methods=['GET'])
def get_scatter_plot():
    try:
        fig = create_scatter_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating scatter plot: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/plots/box', methods=['GET'])
def get_box_plot():
    fig = create_box_plot()
    graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    return jsonify(graphJSON)

@app.route('/debug/columns', methods=['GET'])
def get_columns():
    try:
        df = pd.read_csv('visualisation_scripts/General List (CSES-NS-Summary-Evaluations).csv')
        return jsonify({"columns": list(df.columns)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5001)