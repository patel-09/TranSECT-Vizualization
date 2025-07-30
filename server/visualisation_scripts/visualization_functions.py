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
 
def create_scatter_plot():
    """Creates an interactive scatter plot of beach characteristics"""    
    validate_dataframe(['Cliff height', 'Vegetation cover', 'Region'])
    
    fig = px.scatter(df, 
                    x='Cliff height',
                    y='Vegetation cover',
                    color='Region')
    return fig

def create_box_plot():
    """Creates an interactive box plot of cliff heights by region"""
    validate_dataframe(['Region', 'Cliff height'])

    fig = px.box(df,
                 x='Region',
                 y='Cliff height')
    return fig

def create_bar_chart():
    """Creates an interactive bar chart of average beach width by region"""
    try:
        validate_dataframe(['Region', 'Beach width'])
        
        grouped_data = df.groupby('Region')['Beach width'].agg(['mean', 'count']).reset_index()
        
        fig = px.bar(grouped_data,
                    x='Region',
                    y='mean',
                    labels={'mean': 'Average Beach Width'})
        return fig
        
    except Exception as e:
        print(f"Error in create_bar_chart: {str(e)}")
        raise

def create_litter_histogram():
    """Creates an interactive histogram of litter levels across beaches."""
    try:
        validate_dataframe(['Beach', 'Litter'])
        
        # Extract relevant data
        df_filtered = df[['Beach', 'Litter']].dropna()
        litter_data = df_filtered["Litter"].tolist()

        # Determine bins dynamically
        expected_levels = {1, 2, 3, 4, 5}
        unique_levels = set(litter_data)
        missing_count = len(expected_levels - unique_levels)
        bins = max(1, 5 - missing_count)  # Ensure at least 1 bin

        # Create interactive Plotly Histogram
        fig = px.histogram(df_filtered, 
                           x="Litter", 
                           nbins=bins, 
                           labels={"Litter": "Litter Level"},
                           opacity=0.7,
                           color_discrete_sequence=["#007bff"])  # Custom color

        # Update layout for better readability
        fig.update_layout(
            xaxis=dict(tickmode="array", tickvals=[1, 2, 3, 4, 5]),
            yaxis_title="Number of Beaches",
            bargap=0.2
        )

        return fig
    
    except Exception as e:
        print(f"Error in create_litter_histogram: {str(e)}")
        raise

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
    
def create_beach_width_bar_chart():
    """Creates an interactive bar chart of average beach width by region."""
    try:
        validate_dataframe(['Region', 'Beach width'])
        
        # Group data by region and calculate average beach width
        grouped_data = df.groupby("Region")["Beach width"].mean().reset_index()

        # Create an interactive bar chart
        fig = px.bar(grouped_data,
                    x="Region",
                    y="Beach width",
                    labels={"Beach width": "Average Beach Width"},
                    color="Region",
                    color_discrete_sequence=px.colors.qualitative.Set1)  # Custom colors

        # Adjust layout
        fig.update_layout(
            xaxis_title="Region",
            yaxis_title="Average Beach Width",
            bargap=0.2,
            xaxis=dict(tickangle=30)
        )

        return fig
    
    except Exception as e:
        print(f"Error in create_beach_width_bar_chart: {str(e)}") 
        raise

def create_dune_polar_chart():
    """Creates an enhanced circular bar plot with individual legends for each region."""
    try:
        validate_dataframe(['Dunes', 'Region'])

        df['Dunes'] = df['Dunes'].astype(float)

        # Calculate average dunes per region
        region_avg = df.groupby('Region')['Dunes'].mean().reset_index()
        region_avg = region_avg.sort_values('Dunes', ascending=False)

        regions = region_avg['Region']
        avg_dunes = region_avg['Dunes']

        N = len(regions)
        angles = np.linspace(0, 360, N, endpoint=False)

        # Normalize bar heights
        max_dunes = avg_dunes.max()
        min_dunes = avg_dunes.min()
        bar_heights = (avg_dunes - min_dunes) / (max_dunes - min_dunes) * 2
        bar_heights = bar_heights.apply(lambda x: 0.2 if x == 0 else x)

        inner_radius = 1.2

        # Define region colors
        region_colors = {
            'Cape Breton': '#1f77b4',
            'Eastern Shore': '#ff7f0e',
            'Halifax': '#2ca02c',
            'North Shore': '#d62728',
            'South Shore': '#9467bd',
            'Yarmouth & Bay of Fundy': '#8c564b'
        }

        fig = go.Figure()

        # Add each region as a separate trace for correct legend entries
        for i, (region, angle, height, dune) in enumerate(zip(regions, angles, bar_heights, avg_dunes)):
            fig.add_trace(go.Barpolar(
                r=[height + inner_radius],
                theta=[angle],
                text=[f"{region}: {dune:.2f}"],
                hoverinfo="text",
                width=[30],
                marker=dict(
                    color=region_colors.get(region, 'gray'),
                    line=dict(color="black", width=1)
                ),
                name=region  # Legend entry per region
            ))

            # Add label above each bar
            angle_rad = np.deg2rad(angle)
            fig.add_annotation(
                x=(height + inner_radius + 0.2) * np.cos(angle_rad),
                y=(height + inner_radius + 0.2) * np.sin(angle_rad),
                text=f"{region}<br>{dune:.2f}",
                showarrow=False,
                font=dict(size=10, color="black"),
                xref="x", yref="y"
            )

        # Layout with proper legend
        fig.update_layout(
            polar=dict(
                radialaxis=dict(showticklabels=False, showgrid=False, range=[0, inner_radius + 2.5]),
                angularaxis=dict(showgrid=False, showticklabels=False),
            ),
            showlegend=True,
            legend_title="Regions",
            margin=dict(l=50, r=50, t=80, b=120)
        )

        # Bottom-left annotation
        fig.add_annotation(
            text=f"Regions: {N}<br>Overall Avg Dunes: {df['Dunes'].mean():.2f}",
            xref="paper", yref="paper",
            x=0, y=-0.25,
            showarrow=False,
            font=dict(size=12),
            bgcolor="white",
            bordercolor="black",
            borderwidth=1
        )

        return fig

    except Exception as e:
        print(f"Error in create_dune_polar_chart: {str(e)}")
        raise

def create_sediment_bar_chart():
    """Creates an interactive bar chart showing beaches by sediment type and region."""
    try:
        validate_dataframe(['Beach', 'Region', 'Type of sediment'])

        # Filter and count unique beaches per sediment type and region
        df_filtered = df[['Beach', 'Region', 'Type of sediment']].dropna()
        sediment_counts = df_filtered.groupby(['Type of sediment', 'Region'])['Beach'].nunique().unstack(fill_value=0)

        # Create an interactive grouped bar chart
        fig = go.Figure()

        # Define correct color scale for regions
        colors = px.colors.sequential.Plasma  

        for i, region in enumerate(sediment_counts.columns):
            fig.add_trace(go.Bar(
                x=sediment_counts.index,
                y=sediment_counts[region],
                name=region,
                marker_color=colors[i % len(colors)]  # Assign unique colors
            ))

        # Improve layout for clarity
        fig.update_layout(
            xaxis_title="Type of Sediment",
            yaxis_title="Number of Distinct Beaches",
            barmode="group",  # ✅ Grouped bars instead of stacked
            legend_title="Region",
            xaxis=dict(tickangle=45),  # Rotate x-axis labels for better readability
        )

        return fig

    except Exception as e:
        print(f"Error in create_sediment_bar_chart: {str(e)}")
        raise

def create_dendrogram_chart():
    """Creates an interactive dendrogram of regions based on the average Beach width."""
    try:
        validate_dataframe(['Region', 'Beach width'])

        # Group by Region and compute average beach width
        env_features = ['Beach width']
        region_means = df.groupby('Region')[env_features].mean().dropna()

        # Ensure there are enough regions for clustering
        if len(region_means) < 2:
            raise ValueError("Not enough regions to perform clustering. At least two are required.")

        # Perform hierarchical clustering
        X = region_means.to_numpy()
        labels = region_means.index.tolist()
        Z = linkage(X, method='ward')

        # Create dendrogram using Plotly's built-in figure factory
        fig = ff.create_dendrogram(X, orientation='top', labels=labels, linkagefun=lambda x: Z)

        # Update layout for aesthetics
        fig.update_layout(
            xaxis_title="Regions",
            yaxis_title="Distance (Ward's Method)",
            height=600,
            margin=dict(l=50, r=50, t=80, b=150),
        )

        # Improve tick font and angle
        fig.update_xaxes(tickangle=45, tickfont=dict(size=12))
        fig.update_yaxes(tickfont=dict(size=12))

        return fig

    except Exception as e:
        print(f"Error in create_dendrogram_chart: {str(e)}")
        raise

def create_cliff_height_dendrogram():
    """Creates an interactive dendrogram of regions based on the average Cliff height."""
    try:
        validate_dataframe(['Region', 'Cliff height'])

        env_features = ['Cliff height']
        region_means = df.groupby('Region')[env_features].mean().dropna()

        if len(region_means) < 2:
            raise ValueError("Not enough regions to perform clustering. At least two are required.")

        X = region_means.to_numpy()
        labels = region_means.index.tolist()
        Z = linkage(X, method='ward')

        fig = ff.create_dendrogram(X, orientation='top', labels=labels, linkagefun=lambda x: Z)

        fig.update_layout(
            xaxis_title="Regions",
            yaxis_title="Distance (Ward's Method)",
            height=600,
            margin=dict(l=50, r=50, t=80, b=150),
        )

        fig.update_xaxes(tickangle=45, tickfont=dict(size=12))
        fig.update_yaxes(tickfont=dict(size=12))

        return fig

    except Exception as e:
        print(f"Error in create_cliff_height_dendrogram: {str(e)}")
        raise

def create_dunes_dendrogram():
    """Creates an interactive dendrogram of regions based on the average Dunes."""
    try:
        validate_dataframe(['Region', 'Dunes'])

        env_features = ['Dunes']
        region_means = df.groupby('Region')[env_features].mean().dropna()

        if len(region_means) < 2:
            raise ValueError("Not enough regions to perform clustering. At least two are required.")

        X = region_means.to_numpy()
        labels = region_means.index.tolist()
        Z = linkage(X, method='ward')

        fig = ff.create_dendrogram(X, orientation='top', labels=labels, linkagefun=lambda x: Z)

        fig.update_layout(
            xaxis_title="Regions",
            yaxis_title="Distance (Ward's Method)",
            height=600,
            margin=dict(l=50, r=50, t=80, b=150),
        )

        fig.update_xaxes(tickangle=45, tickfont=dict(size=12))
        fig.update_yaxes(tickfont=dict(size=12))

        return fig

    except Exception as e:
        print(f"Error in create_dunes_dendrogram: {str(e)}")
        raise

def create_vegetation_cover_dendrogram():
    """Creates an interactive dendrogram of regions based on the average Vegetation cover."""
    try:
        validate_dataframe(['Region', 'Vegetation cover'])

        env_features = ['Vegetation cover']
        region_means = df.groupby('Region')[env_features].mean().dropna()

        if len(region_means) < 2:
            raise ValueError("Not enough regions to perform clustering. At least two are required.")

        X = region_means.to_numpy()
        labels = region_means.index.tolist()
        Z = linkage(X, method='ward')

        fig = ff.create_dendrogram(X, orientation='top', labels=labels, linkagefun=lambda x: Z)

        fig.update_layout(
            xaxis_title="Regions",
            yaxis_title="Distance (Ward's Method)",
            height=600,
            margin=dict(l=50, r=50, t=80, b=150),
        )

        fig.update_xaxes(tickangle=45, tickfont=dict(size=12))
        fig.update_yaxes(tickfont=dict(size=12))

        return fig

    except Exception as e:
        print(f"Error in create_vegetation_cover_dendrogram: {str(e)}")
        raise
    
def create_density_map():
    """Creates an interactive density map of beaches"""
    validate_dataframe(["Latitude", "Longitude", "Beach width", "CSES Label", "Beach", "Park"])
    df["Beach width"] = pd.to_numeric(df["Beach width"], errors="coerce")
    df["CSES Factor"] = pd.factorize(df["CSES Label"])[0]

    fig = go.Figure()

    # Add all data in ONE trace → So colorbar will appear clean
    fig.add_trace(go.Scattermapbox(
        lat=df["Latitude"],
        lon=df["Longitude"],
        mode='markers',
        marker=dict(
            size=df["Beach width"] * 2,
            color=df["CSES Factor"],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(
                title="CSES Classification",
                x=1.05,
                y=0.5,
                xanchor="left",
                yanchor="middle"
            )
        ),
        text=df["Beach"],
        hoverinfo='text',
        name="Beaches"
    ))

    fig.update_layout(
        title="Interactive Beach Map of Nova Scotia",
        mapbox=dict(
            style="open-street-map",
            center=dict(lat=45, lon=-63),
            zoom=7
        ),
        showlegend=True,
        legend=dict(
            x=0.01,
            y=0.99
        ),
        margin={"r": 0, "t": 30, "l": 0, "b": 0}
    )

    return fig


def create_text_table():
    """Creates an interactive visualization of the text table data"""
    # Read data
    validate_dataframe(['Region', 'Cliff height', 'Noise disturbance', 'Vegetation cover'])

    # Create two subplots
    fig = go.Figure()

    # Add scatter plot
    fig.add_trace(go.Scatter(
        x=df['Cliff height'],
        y=df['Vegetation cover'],
        mode='markers',
        marker=dict(
            color=pd.factorize(df['Region'])[0],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title='Region')
        ),
        text=df['Region'],
        name='Beach Characteristics'
    ))

    # Update layout
    fig.update_layout(
        xaxis_title='Cliff Height',
        yaxis_title='Vegetation Cover',
        hovermode='closest'
    )

    return fig

def create_sediment_plot():
    """Creates an interactive sediment distribution plot"""
    # Read data
    validate_dataframe(['Beach', 'Region', 'Type of sediment'])
    
    # Extract and process data
    df_filtered = df[['Beach', 'Region', 'Type of sediment']].dropna()
    sediment_counts = df_filtered.groupby(['Type of sediment', 'Region'])['Beach'].nunique().unstack(fill_value=0)
    
    # Create interactive plot
    fig = go.Figure()
    
    for region in sediment_counts.columns:
        fig.add_trace(go.Bar(
            name=region,
            x=sediment_counts.index,
            y=sediment_counts[region],
            text=sediment_counts[region],
            textposition='auto',
        ))
    
    fig.update_layout(
        xaxis_title="Type of Sediment",
        yaxis_title="Number of Distinct Beaches",
        barmode='group',
        xaxis_tickangle=-45,
        showlegend=True,
        legend_title="Region",
        height=600
    )
    
    return fig

def create_rose_diagram():
    """Creates an interactive wind rose diagram using Plotly"""
    try:
        # Update the file path to be relative to the script location
        file_path = os.path.join(os.path.dirname(__file__), "..", "data", "weather-everyday.json")
        
        with open(file_path, "r") as f:
            data = json.load(f)

        # Rest of the function remains the same
        wind_dirs = [obs["winddirAvg"] for obs in data["observations"] if "winddirAvg" in obs]
        num_bins = 12
        bins = np.linspace(0, 360, num_bins + 1)
        counts, _ = np.histogram(wind_dirs, bins=bins)
        bin_centers = bins[:-1] + (bins[1] - bins[0])/2

        fig = go.Figure()
        
        fig.add_trace(go.Barpolar(
            r=counts,
            theta=bin_centers,
            width=30,
            name='Wind Direction',
            marker_color='cyan',
            marker_line_color="black",
            marker_line_width=1,
            hovertemplate="Direction: %{theta}°<br>Count: %{r}<extra></extra>"
        ))

        fig.update_layout(
            polar=dict(
                angularaxis=dict(
                    direction="clockwise",
                    rotation=90
                )
            ),
            showlegend=False
        )

        return fig
    except Exception as e:
        print(f"Error in create_rose_diagram: {str(e)}")
        raise


def create_temperature_plot():
    """Creates a line chart of average temperature over time."""
    try:
        json_path = os.path.join(os.path.dirname(__file__), "..", "data", "weather-everyday.json")
        with open(json_path, "r") as f:
            data = json.load(f)

        df = pd.json_normalize(data, 'observations')
        df["obsTimeLocal"] = pd.to_datetime(df["obsTimeLocal"])

        fig = px.line(
            df,
            x="obsTimeLocal",
            y="metric.tempAvg",
            labels={"obsTimeLocal": "Time", "metric.tempAvg": "Temperature (°C)"},
            markers=True
        )
        return fig
    except Exception as e:
        print(f"Error in create_temperature_plot: {str(e)}")
        raise



def create_stream_graph():
    """Creates a streamgraph of snow and precipitation data"""
    try:
        json_path = os.path.join(os.path.dirname(__file__), "..", "data", "CoCoRaHS_FullReport.json")
        with open(json_path, "r") as f:
            data = json.load(f)

        df = pd.DataFrame(data)
        df['ObservationDate'] = pd.to_datetime(df['ObservationDate'], errors='coerce')
        df = df.sort_values('ObservationDate')

        def clean_column(col):
            return pd.to_numeric(df[col].replace({'T': 0.1, 'NA': 0, '': 0}), errors='coerce').fillna(0)

        df['TotalPrecipAmt'] = clean_column('TotalPrecipAmt')
        df['NewSnowDepth'] = clean_column('NewSnowDepth')
        df['TotalSnowDepth'] = clean_column('TotalSnowDepth')

        layers = [
            df['TotalPrecipAmt'].values,
            df['NewSnowDepth'].values,
            df['TotalSnowDepth'].values
        ]
        layers = np.array(layers)

        total = np.sum(layers, axis=0)
        baseline = np.mean(np.cumsum(layers, axis=0), axis=0) - total / 2

        top_bottom_pairs = []
        current_baseline = baseline.copy()

        for i in range(len(layers)):
            top = current_baseline + layers[i]
            bottom = current_baseline
            top_bottom_pairs.append((bottom.copy(), top.copy()))
            current_baseline = top

        def smooth_line(x, y, points=300):
            x_numeric = (x - x.min()).dt.total_seconds()
            x_new = np.linspace(x_numeric.min(), x_numeric.max(), points)
            spline = make_interp_spline(x_numeric, y, k=3)
            y_smooth = spline(x_new)
            x_smooth = pd.date_range(start=x.min(), end=x.max(), periods=points)
            return x_smooth, y_smooth

        fig = go.Figure()
        x = df['ObservationDate']
        layer_names = ['Total Precipitation', 'Snow Depth', 'Total Snow Depth']

        for i in reversed(range(len(top_bottom_pairs))):
            bottom, top = top_bottom_pairs[i]
            x_smooth, top_smooth = smooth_line(x, top)
            _, bottom_smooth = smooth_line(x, bottom)

            fig.add_trace(go.Scatter(
                x=x_smooth,
                y=top_smooth,
                line=dict(width=0),
                showlegend=False
            ))
            fig.add_trace(go.Scatter(
                x=x_smooth,
                y=bottom_smooth,
                fill='tonexty',
                name=layer_names[i],
                line=dict(width=0),
                opacity=0.4,
                hoverinfo='x+y'
            ))

        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Measurements'
        )

        return fig
    except Exception as e:
        print(f"Error in create_stream_graph: {str(e)}")
        raise


def create_beach_profile_heatmap():
    """Creates a simplified heatmap visualization of beach profiles"""
    try:
        # Load beach profile data from JSON file
        json_path = os.path.join(os.path.dirname(__file__), "..", "data", "beach-profile.json")
        
        with open(json_path, "r") as f:
            beach_data = json.load(f)
        
        # Extract only the essential data for visualization
        profiles = []
        beaches = []
        
        for beach in beach_data["results"]:
            if not beach.get("BEACH"):
                continue
                
            # Extract only point data
            point_values = []
            for key, value in beach.items():
                if key.startswith("Point_") and isinstance(value, (int, float)) or (isinstance(value, str) and value.replace('.', '', 1).isdigit()):
                    try:
                        point_values.append(float(value))
                    except (ValueError, TypeError):
                        continue
            
            if point_values:  # Only add if we have point data
                beaches.append(beach.get("BEACH", "Unknown Beach"))
                profiles.append(point_values[:10])  # Limit to first 10 points for simplicity
        
        # Ensure all profile arrays have the same length by padding with NaN or zeros
        max_length = max(len(profile) for profile in profiles)
        padded_profiles = []
        
        for profile in profiles:
            # Pad shorter arrays with NaN values
            padded = profile + [float('nan')] * (max_length - len(profile))
            padded_profiles.append(padded)
        
        # Create a simple heatmap with the padded data
        fig = px.imshow(
            padded_profiles,  # Use padded profiles instead of profiles
            y=beaches,
            color_continuous_scale="Viridis",
            labels={"color": "Elevation"}
        )
        
        # Use proper colorbar configuration without titleside
        fig.update_layout(
            xaxis_title="Profile Points",
            yaxis_title="Beach",
            height=600,
            coloraxis_colorbar=dict(
                title="Elevation"  # Simple title without positioning
            )
        )
        
        return fig
    except Exception as e:
        print(f"Error creating beach profile heatmap: {str(e)}")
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
