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
    create_wunderground_hours_dashboard,
    create_precip_vs_snow_bar_chart,
    create_snowpack_depth_trend_chart,
    create_beach_profile_heatmap_from_api,
    create_beach_profile_interactive_map,
    create_beach_profile_line_plot,
    create_daily_dew_point_plot,
    create_daily_wind_speed_plot,
    create_daily_wind_direction_plot,
    create_daily_precipitation_plot,
    create_daily_pressure_plot,
    create_precipitation_trend_chart,
    create_snowfall_trend_chart,
    create_snowpack_density_trend_chart
)

    
@app.route('/plots/wunderground_hours_dashboard', methods=['GET'])
def get_wunderground_hours_dashboard():
    try:
        fig = create_wunderground_hours_dashboard()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating WU-hours dashboard: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/plots/precip-vs-snow', methods=['GET'])
def get_cocorahs_snowfall_vs_precip_chart():
    try:
        fig = create_precip_vs_snow_bar_chart()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating CoCoRaHS snowfall-vs-SWE chart: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/plots/snowpack-depth', methods=['GET'])
def get_cocorahs_snowpack_chart():
    try:
        fig = create_snowpack_depth_trend_chart()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating CoCoRaHS SLR chart: {str(e)}")
        return jsonify({"error": str(e)}), 500
    
@app.route('/plots/precipitation', methods=['GET'])
def get_cocorahs_precipitation_chart():
    try:
        fig = create_precipitation_trend_chart()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating CoCoRaHS precipitation chart: {str(e)}")
        return jsonify({"error": str(e)}), 500
    
@app.route('/plots/snowfall-trend', methods=['GET'])
def get_cocorahs_snowfall_chart():
    try:
        fig = create_snowfall_trend_chart()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating CoCoRaHS snowfall chart: {str(e)}")
        return jsonify({"error": str(e)}), 500
    
@app.route('/plots/snowpack-density', methods=['GET'])
def get_cocorahs_snowpack_density_chart():
    try:
        fig = create_snowpack_density_trend_chart()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating CoCoRaHS snowpack density chart: {str(e)}")
        return jsonify({"error": str(e)}), 500
    
@app.route('/plots/beach_profile_heatmap_api', methods=['GET'])
def get_beach_profile_heatmap_from_api():
    try:
        fig = create_beach_profile_heatmap_from_api()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating beach profile heatmap from API: {str(e)}")
        return jsonify({"error": str(e)}), 500
 
@app.route('/plots/beach_profile_map', methods=['GET'])
def get_beach_profile_map():
    try:
        fig = create_beach_profile_interactive_map()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating beach profile map: {str(e)}")
        return jsonify({"error": str(e)}), 500
 
@app.route('/plots/beach_profile_line', methods=['GET'])
def get_beach_profile_line():
    try:
        fig = create_beach_profile_line_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating multi-line profile plot: {str(e)}")
        return jsonify({"error": str(e)}), 500
    

@app.route('/plots/daily_dew_point', methods=['GET'])
def get_daily_dew_point_plot():
    try:
        fig = create_daily_dew_point_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating daily dew point plot: {str(e)}")
        return jsonify({"error": str(e)}), 500
    
@app.route('/plots/daily_wind_speed', methods=['GET'])
def get_daily_wind_speed_plot():
    try:
        fig = create_daily_wind_speed_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating daily wind speed plot: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/plots/daily_wind_direction', methods=['GET'])
def get_daily_wind_direction_plot():
    try:
        fig = create_daily_wind_direction_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating daily wind direction plot: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/plots/daily_precipitation', methods=['GET'])
def get_daily_precipitation_plot():
    try:
        fig = create_daily_precipitation_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating daily precipitation plot: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/plots/daily_pressure', methods=['GET'])
def get_daily_pressure_plot():
    try:
        fig = create_daily_pressure_plot()
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return jsonify(graphJSON)
    except Exception as e:
        print(f"Error creating daily pressure plot: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/')
def index():
    return 'Transect Visualizer Backend is running!'

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))  # Fallback to 5001 locally
    app.run(host='0.0.0.0', port=port)
