import plotly.express as px
import requests
import pandas as pd
import os
import numpy as np  
import plotly.graph_objects as go
import plotly.figure_factory as ff
from scipy.cluster.hierarchy import linkage
import json
from scipy.interpolate import make_interp_spline
from plotly.subplots import make_subplots
import requests
import streamlit as st
from dotenv import load_dotenv
import os

# Loading api_url through .env file
load_dotenv()

api_url = os.getenv("API_URL")

# Define file path dynamically
csv_path = os.path.join(os.path.dirname(__file__),  "..", "data", "General List (CSES-NS-Summary-Evaluations).csv")   

# Load dataset
try:
    df = pd.read_csv(csv_path)
except Exception as e:
    print(f"Error loading CSV file: {str(e)}")
    df = None  # Prevent further processing if loading fails

def validate_dataframe(required_columns):
    """Helper function to check if required columns exist in the dataframe."""
    if df is None:
        raise ValueError("Dataframe is not loaded due to previous errors.")
    
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

@st.cache_data(ttl=3600) 
def create_beach_profile_dataframe():
    try:
        url = f"{api_url}/beach_profile"
        response = requests.get(url)
        response .raise_for_status()
            
        data = response.json()
        df = pd.DataFrame(data)
 
        df = df.dropna(how="all")
        df = df.fillna(0)
  
        return df
    except requests.RequestException as e:
        print(f"Error fetching beach profile data: {str(e)}")
        return pd.DataFrame()
 

@st.cache_data(ttl=3600)
def create_wundergroundHours_dataframe():
    try:
        url = f"{api_url}/wunderground_hour"
        response = requests.get(url)
        response .raise_for_status()

        data = response.json()
        df = pd.DataFrame(data)

        df = df.dropna(how="all")
        df = df.fillna(0)

        return df
    except requests.RequestException as e:
        print(f"Error fetching wunderground hours data: {str(e)}")
        return pd.DataFrame()
    
def create_wunderground_hours_dashboard():
    try:
        df = create_wundergroundHours_dataframe()
        if df.empty:
            raise ValueError("No data available for Wunderground hours.")

        df["datetime"] = pd.to_datetime(
            df["date"].astype(str) + " " + df["time"].astype(str),
            format="%Y%m%d %H:%M:%S", errors="coerce"
        )
        df = df.sort_values("datetime")

        for col in ["temperature", "dew_point", "wind_speed",
                    "wind_gust", "wind_direction",
                    "pressure", "precipitation"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        df["precip_cum"] = df["precipitation"].fillna(0).cumsum()

        fig = make_subplots(
            rows=5, cols=1, shared_xaxes=True, vertical_spacing=0.03,
            subplot_titles=(
                "Temperature & Dew Point (°C)",
                "Wind Speed & Gust (km/h)",
                "Wind Direction (°)",
                "Precip Accum / Rate (mm)",
                "Pressure (hPa)"
            )
        )

        fig.add_scatter(x=df["datetime"], y=df["temperature"],
                        mode="lines", name="Temperature", row=1, col=1)
        fig.add_scatter(x=df["datetime"], y=df["dew_point"],
                        mode="lines", name="Dew Point", row=1, col=1)

        fig.add_scatter(x=df["datetime"], y=df["wind_speed"],
                        mode="lines", name="Wind Speed", row=2, col=1)
        if df["wind_gust"].notna().any():
            fig.add_scatter(x=df["datetime"], y=df["wind_gust"],
                            mode="markers", name="Wind Gust",
                            marker=dict(symbol="diamond"), row=2, col=1)

        df["wind_direction"] = pd.to_numeric(df["wind_direction"], errors="coerce")
        wind_df = df.dropna(subset=["wind_direction"])

        fig.add_scatter(
            x=wind_df["datetime"],
            y=wind_df["wind_direction"],
            mode="markers",
            name="wind_direction",
            marker=dict(size=12, color="red"),
            row=3, col=1
        )

        fig.update_yaxes(
        range=[0, 360],
        tickvals=[0, 90, 180, 270, 360],
        ticktext=["N", "E", "S", "W", "N"],
        row=3, col=1
        )

        fig.add_bar(x=df["datetime"], y=df["precipitation"],
                    name="Precip Rate", row=4, col=1, opacity=0.4)
        fig.add_scatter(x=df["datetime"], y=df["precip_cum"],
                        mode="lines", name="Precip Accum",
                        row=4, col=1)

        fig.add_scatter(x=df["datetime"], y=df["pressure"],
                        mode="lines", name="Pressure",
                        row=5, col=1)

        fig.update_layout(
            title="Weather Graph Hourly",
            hovermode="x unified",
            height=900,
            legend=dict(orientation="h", y=-0.07),
            margin=dict(l=60, r=30, t=80, b=60)
        )
        return fig
    except Exception as e:
        print(f"Error creating WU-hours dashboard: {str(e)}")
        raise
    

# Define file path dynamically
csv_path = os.path.join(os.path.dirname(__file__),  "..", "data", "General List (CSES-NS-Summary-Evaluations).csv")   

# Load dataset
try:
    df = pd.read_csv(csv_path)
except Exception as e:
    print(f"Error loading CSV file: {str(e)}")
    df = None  # Prevent further processing if loading fails

def validate_dataframe(required_columns):
    if df is None:
        raise ValueError("Dataframe is not loaded due to previous errors.")
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

@st.cache_data(ttl=3600)
def create_cocorahs_dataframe():
    try:
        url = f"{api_url}/cocorahs"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        raw_data = response.json()

        # API may be {"results":[…]} or just […]
        results = raw_data["results"] if isinstance(raw_data, dict) else raw_data
        df = pd.DataFrame(results).dropna(how="all")

        if df.empty:
            return df

        # ── 1. turn literal "NA" strings → <NA> ──────────────────────────────
        df.replace("NA", pd.NA, inplace=True)

        # ── 2. cast numeric-looking columns to float ─────────────────────────
        numeric_candidates = [
            "precipitation", "snowfall_24hr", "snowfall_24hr_swe",
            "snowfall_24hr_slr", "snowpack_depth", "snowpack_swe",
            "snowpack_density"
        ]
        for col in numeric_candidates:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # ── 3. build a combined timestamp once (optional but handy) ─────────
        if {"date", "time"}.issubset(df.columns):
            df["timestamp"] = pd.to_datetime(
                df["date"] + " " + df["time"], errors="coerce"
            )
        elif "date" in df.columns:
            df["timestamp"] = pd.to_datetime(df["date"], errors="coerce")

        # ── 4. (optional) fill numeric NaNs with 0 for chart safety ─────────
        for col in df.select_dtypes(include="number").columns:
            df[col] = df[col].fillna(0)

        return df

    except requests.RequestException as e:
        print(f"Error fetching CoCoRaHS data: {e}")
        return pd.DataFrame()


def create_precip_vs_snow_bar_chart():
    df = create_cocorahs_dataframe()
    need = {"precipitation", "snowfall_24hr", "date"}
    if df.empty or not need.issubset(df.columns):
        raise ValueError(f"Dataset missing {need - set(df.columns)}")

    # Sum by day
    daily = (df.groupby(pd.to_datetime(df["date"]).dt.date)[
                 ["precipitation", "snowfall_24hr"]
             ].sum()
             .reset_index()
             .rename(columns={"date": "obs_date"}))

    fig = px.bar(
        daily,
        x="obs_date",
        y=["precipitation", "snowfall_24hr"],
        barmode="group",
        labels={
            "value": "Amount",
            "obs_date": "Date",
            "variable": "Metric"
        },
        title="Daily Liquid Precipitation vs. New Snowfall Depth"
    )
    fig.update_layout(legend_title_text="")
    return fig

def create_snowpack_depth_trend_chart():
    df = create_cocorahs_dataframe()
    need = {"snowpack_depth", "date"}
    if df.empty or not need.issubset(df.columns):
        raise ValueError(f"Dataset missing {need - set(df.columns)}")

    daily = (df.groupby(pd.to_datetime(df["date"]).dt.date)["snowpack_depth"]
               .max()          # if multiple obs per day, keep max depth
               .reset_index()
               .rename(columns={"date": "obs_date"}))

    fig = px.line(
        daily,
        x="obs_date",
        y="snowpack_depth",
        markers=True,
        labels={
            "obs_date": "Date",
            "snowpack_depth": "Snowpack Depth (cm)"
        },
        title="Snowpack Depth Trend"
    )
    fig.update_traces(mode="lines+markers")
    return fig

def create_precipitation_trend_chart():
    df = create_cocorahs_dataframe()
    need = {"precipitation", "date"}
    if df.empty or not need.issubset(df.columns):
        raise ValueError(f"Dataset missing {need - set(df.columns)}")

    daily = (df.groupby(pd.to_datetime(df["date"]).dt.date)["precipitation"]
               .sum()  # total daily precipitation
               .reset_index()
               .rename(columns={"date": "obs_date"}))

    fig = px.line(
        daily,
        x="obs_date",
        y="precipitation",
        markers=True,
        labels={
            "obs_date": "Date",
            "precipitation": "Precipitation (mm)"
        },
        title="Daily Precipitation Trend"
    )
    fig.update_traces(mode="lines+markers")
    return fig

def create_snowfall_trend_chart():
    df = create_cocorahs_dataframe()
    need = {"snowfall_24hr", "date"}
    if df.empty or not need.issubset(df.columns):
        raise ValueError(f"Dataset missing {need - set(df.columns)}")

    daily = (df.groupby(pd.to_datetime(df["date"]).dt.date)["snowfall_24hr"]
               .sum()  # total snowfall for the day
               .reset_index()
               .rename(columns={"date": "obs_date"}))

    fig = px.line(
        daily,
        x="obs_date",
        y="snowfall_24hr",
        markers=True,
        labels={
            "obs_date": "Date",
            "snowfall_24hr": "Snowfall (cm)"
        },
        title="Daily Snowfall Trend"
    )
    fig.update_traces(mode="lines+markers")
    return fig

def create_snowpack_density_trend_chart():
    df = create_cocorahs_dataframe()
    need = {"snowpack_density", "date"}
    if df.empty or not need.issubset(df.columns):
        raise ValueError(f"Dataset missing {need - set(df.columns)}")

    daily = (df.groupby(pd.to_datetime(df["date"]).dt.date)["snowpack_density"]
               .mean()  # average density for the day
               .reset_index()
               .rename(columns={"date": "obs_date"}))

    fig = px.line(
        daily,
        x="obs_date",
        y="snowpack_density",
        markers=True,
        labels={
            "obs_date": "Date",
            "snowpack_density": "Snowpack Density (kg/m³)"
        },
        title="Snowpack Density Trend"
    )
    fig.update_traces(mode="lines+markers")
    return fig


def create_beach_profile_heatmap_from_api():
    try:
        df = create_beach_profile_dataframe()
        if df.empty:
            raise ValueError("No data available")
 
        beaches = df["beach"].tolist()
        profiles = df["profile_data"].tolist()
 
        heights_profiles = []
        for profile in profiles:
            heights = []
            for point in profile:
                if isinstance(point, dict) and "height" in point:
                    heights.append(point["height"])
                else:
                    heights.append(float('nan'))
            heights_profiles.append(heights)
        max_length = max(len(h) for h in heights_profiles)
        padded_profiles = [
            h + [float('nan')] * (max_length - len(h))
            for h in heights_profiles
        ]
 
        fig = px.imshow(
            padded_profiles,
            y=beaches,
            color_continuous_scale="Viridis",
            labels={"color": "Height"}
        )
        fig.update_layout(
            xaxis_title="Profile Points",
            yaxis_title="Beach",
            height=600,
            coloraxis_colorbar=dict(title="Height")
        )
        return fig
    except Exception as e:
        print(f"Error creating beach profile heatmap from API: {str(e)}")
        raise
 
def create_beach_profile_interactive_map():
    try:
        df = create_beach_profile_dataframe()
        if df.empty:
            raise ValueError("No data available")
 
        latt, long, names, sizes = [], [], [], []
 
        for idx, row in df.iterrows():
    
            loc = row.get("location", "")
            try:
                lat, lon = map(float, loc.split()[:2])
            except Exception:
                continue  
 
            profile = row.get("profile_data", [])
            max_profile_length = max(
                [point.get("profile_length", 0) for point in profile if isinstance(point, dict)],
                default=0
            )
 
            latt.append(lat)
            long.append(lon)
            names.append(row.get("beach", "Unknown"))
            sizes.append(abs(max_profile_length))  
 
        fig = go.Figure(go.Scattermapbox(
            lat=latt,
            lon=long,
            mode='markers',
            marker=go.scattermapbox.Marker(
                size=sizes,
                color=sizes,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Max Profile Length")
            ),
            text=names,
            hoverinfo='text'
        ))
 
        fig.update_layout(
            mapbox=dict(
                style="open-street-map",
                center=dict(lat=np.mean(latt), lon=np.mean(long)),
                zoom=7
            ),
            margin={"r":0,"t":0,"l":0,"b":0}
        )
 
        return fig
    except Exception as e:
        print(f"Error creating interactive map: {str(e)}")
        raise
 
 # Hard coded parameter, remove when front end filter is created to fetch graphs with query param
def create_beach_profile_line_plot(beach_filter = "Moose Head Beach"):
    try:
        df = create_beach_profile_dataframe()
        if df.empty:
            raise ValueError("No data available.")
 

        df_filtered = df[df["beach"] == beach_filter]
        if df_filtered.empty:
            raise ValueError(f"No profile data found for beach: {beach_filter}")
        fig = go.Figure()
 
        for idx, row in df_filtered.iterrows():
            beach_name = row.get("beach", f"Beach {idx+1}")
            profile = row.get("profile_data", [])
            points = [point.get("point", i) for i, point in enumerate(profile) if isinstance(point, dict)]
            total_heights = [point.get("total_height", 0) for point in profile if isinstance(point, dict)]
 
            if points and total_heights:
                fig.add_trace(go.Scatter(
                    x=points,
                    y=total_heights,
                    mode='lines+markers',
                    name=beach_name
                ))
 
        fig.update_layout(
            title="Total Height by Profile Point",
            xaxis_title="Point",
            yaxis_title="Total Height",
            legend_title="Beach",
            hovermode="x unified"
        )
 
        return fig
    except Exception as e:
        print(f"Error creating multi-line profile plot: {str(e)}")
        raise

@st.cache_data(ttl=3600)
def create_wundergrounddays_dataframe():
    try:
        url = f"{api_url}/wunderground_day"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        if not data:
            print("⚠️ Error fetching wunderground day data.")
            return pd.DataFrame()

        df = pd.DataFrame(data)

        # Clean & convert time columns
        df["observation_time"] = pd.to_datetime(df["observation_time"], errors='coerce')
        df["data_uploaded_at"] = pd.to_datetime(df["data_uploaded_at"], errors='coerce')

        # remove rows without a valid observation_time
        df = df.dropna(subset=["observation_time"])

        # Sort chronologically
        df = df.sort_values("observation_time")

        return df

    except Exception as e:
        print(f"Error loading data from wunderground: {str(e)}")
        return pd.DataFrame()
    
def create_daily_dew_point_plot():
    df = create_wundergrounddays_dataframe()
    fig = go.Figure()

    if not df.empty:
        fig.add_trace(go.Scatter(
            x=df["observation_time"],
            y=df["temperature"],
            mode='lines+markers',
            name="Temperature (°C)",
            line=dict(color='red')
        ))

        fig.add_trace(go.Scatter(
            x=df["observation_time"],
            y=df["dew_point"],
            mode='lines+markers',
            name="Dew Point (°C)",
            line=dict(color='green')
        ))

    fig.update_layout(
        title="Temperature and Dew Point (Multi-Day)",
        xaxis_title="Time",
        yaxis_title="°C",
        template="plotly_white",
        xaxis=dict(rangeslider=dict(visible=True), type="date")
    )
    return fig

def create_daily_wind_speed_plot():
    df = create_wundergrounddays_dataframe()
    fig = go.Figure()

    if not df.empty:
        fig.add_trace(go.Scatter(
            x=df["observation_time"],
            y=df["wind_speed"],
            mode='lines+markers',
            name="Wind Speed (km/h)",
            line=dict(color='blue')
        ))

        fig.add_trace(go.Scatter(
            x=df["observation_time"],
            y=df["wind_gust"],
            mode='lines+markers',
            name="Wind Gust (km/h)",
            line=dict(color='orange', dash='dot')
        ))

    fig.update_layout(
        title="Wind Speed and Gust (Multi-Day)",
        xaxis_title="Time",
        yaxis_title="km/h",
        template="plotly_white",
        xaxis=dict(rangeslider=dict(visible=True), type="date")
    )
    return fig

def create_daily_wind_direction_plot():
    df = create_wundergrounddays_dataframe()
    fig = go.Figure()

    if not df.empty:
        wind_dir = df["wind_direction"].str.replace("°", "").astype(float)
        fig.add_trace(go.Scatter(
            x=df["observation_time"],
            y=wind_dir,
            mode='markers',
            name="Wind Direction (°)",
            marker=dict(size=4, color='purple')
        ))

    fig.update_layout(
        title="Wind Direction (Multi-Day)",
        xaxis_title="Time",
        yaxis=dict(
            title="Direction",
            tickmode='array',
            tickvals=[0, 90, 180, 270, 360],
            ticktext=["N", "E", "S", "W", "N"]
        ),
        template="plotly_white",
        xaxis=dict(rangeslider=dict(visible=True), type="date")
    )
    return fig

def create_daily_precipitation_plot():
    df = create_wundergrounddays_dataframe()
    fig = go.Figure()

    if not df.empty:
        fig.add_trace(go.Bar(
            x=df["observation_time"],
            y=df["precipitation"],
            name="Precipitation (mm)",
            marker=dict(color='blue')
        ))

    fig.update_layout(
        title="Precipitation (Multi-Day)",
        xaxis_title="Time",
        yaxis_title="mm",
        template="plotly_white",
        xaxis=dict(rangeslider=dict(visible=True), type="date")
    )
    return fig

def create_daily_pressure_plot():
    df = create_wundergrounddays_dataframe()
    fig = go.Figure()

    if not df.empty:
        fig.add_trace(go.Scatter(
            x=df["observation_time"],
            y=df["pressure"],
            mode='lines+markers',
            name="Pressure (hPa)",
            line=dict(color='black')
        ))

    fig.update_layout(
        title="Pressure (Multi-Day)",
        xaxis_title="Time",
        yaxis_title="hPa",
        template="plotly_white",
        xaxis=dict(rangeslider=dict(visible=True), type="date")
    )
    return fig
