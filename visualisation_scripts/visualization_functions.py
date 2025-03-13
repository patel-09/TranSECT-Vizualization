import plotly.express as px
import pandas as pd
import os
import numpy as np  
import plotly.graph_objects as go
import plotly.figure_factory as ff
from scipy.cluster.hierarchy import dendrogram, linkage


# Define file path dynamically
csv_path = os.path.join(os.path.dirname(__file__), "General List (CSES-NS-Summary-Evaluations).csv")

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

def create_scatter_plot():
    """Creates an interactive scatter plot of beach characteristics"""    
    validate_dataframe(['Cliff height', 'Vegetation cover', 'Region'])
    
    fig = px.scatter(df, 
                    x='Cliff height',
                    y='Vegetation cover',
                    color='Region',
                    title='Beach Characteristics')
    return fig

def create_box_plot():
    """Creates an interactive box plot of cliff heights by region"""
    validate_dataframe(['Region', 'Cliff height'])

    fig = px.box(df,
                 x='Region',
                 y='Cliff height',
                 title='Cliff Height Distribution by Region')
    return fig

def create_bar_chart():
    """Creates an interactive bar chart of average beach width by region"""
    try:
        validate_dataframe(['Region', 'Beach width'])
        
        grouped_data = df.groupby('Region')['Beach width'].agg(['mean', 'count']).reset_index()
        
        fig = px.bar(grouped_data,
                    x='Region',
                    y='mean',
                    title='Average Beach Width by Region',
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
                           title="Litter Distribution Level Across Beaches",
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
                    title="Average Beach Width by Region",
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
    """Creates an interactive circular bar plot for dunes by beach."""
    try:
        validate_dataframe(['Beach', 'Dunes'])

        df['Dunes'] = df['Dunes'].astype(float)
        df_sorted = df.sort_values('Dunes')

        beaches = df_sorted['Beach']
        dunes = df_sorted['Dunes']

        N = len(beaches)
        angles = np.linspace(0, 360, N, endpoint=False)  # Convert to degrees

        # Normalize dune values to set bar heights
        max_dunes = dunes.max()
        min_dunes = dunes.min()
        bar_heights = (dunes - min_dunes) / (max_dunes - min_dunes) * 2
        bar_heights = bar_heights.apply(lambda x: 0.1 if x == 0 else x)  # Prevent zero height bars

        # Adjust inner radius (to match Matplotlib)
        inner_radius = 1.2

        # Create interactive polar bar chart
        fig = go.Figure()

        fig.add_trace(go.Barpolar(
            r=bar_heights + inner_radius,  # Adjust bars to start from inner radius
            theta=angles,   # Angles
            text=beaches,   # Labels for hover tooltips
            hoverinfo="text+r",  # Show beach name and bar height on hover
            width=[4] * N,  # Adjust width for better spacing
            marker=dict(
                color=dunes,  # Color by dune value
                colorscale="plasma",  # Similar to Matplotlib's colormap
                showscale=True,  
                line=dict(color="black", width=1)
            )
        ))

        # Add text labels for each beach
        for i, beach in enumerate(beaches):
            fig.add_annotation(
                text=beach,
                x=angles[i],
                y=bar_heights.iloc[i] + inner_radius + 0.3,  # Adjust position above bars
                showarrow=False,
                font=dict(size=8, color="black"),
                textangle=angles[i] - 90 if angles[i] > 180 else angles[i] + 90,
                xanchor="center"
            )

        # Update layout to match static version
        fig.update_layout(
            title="Dunes by Beach (Circular Plot)",
            polar=dict(
                radialaxis=dict(showticklabels=False, showgrid=False),
                angularaxis=dict(showgrid=False, showticklabels=False),
            ),
            showlegend=True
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
        colors = px.colors.sequential.Plasma  # ✅ Use sequential color scale

        for i, region in enumerate(sediment_counts.columns):
            fig.add_trace(go.Bar(
                x=sediment_counts.index,
                y=sediment_counts[region],
                name=region,
                marker_color=colors[i % len(colors)]  # Assign unique colors
            ))

        # Improve layout for clarity
        fig.update_layout(
            title="Beaches by Sediment Type and Region",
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

        # Extract relevant feature and drop missing values
        env_features = ['Beach width']
        region_means = df.groupby('Region')[env_features].mean().dropna()

        # Ensure at least two regions for clustering
        if len(region_means) < 2:
            raise ValueError("Not enough regions to perform clustering. At least two are required.")

        # Convert DataFrame to NumPy array (fixes dimension mismatch)
        X = region_means.to_numpy()

        # Compute hierarchical clustering
        Z = linkage(X, method='ward', metric='euclidean')

        # Extract labels
        labels = list(region_means.index)

        # Generate dendrogram structure
        dendro = dendrogram(Z, labels=labels, no_plot=True)

        # Extract x (labels) and y (distances) from dendrogram
        x_labels = dendro['ivl']  # Sorted labels
        y_values = Z[:, 2]  # Distances

        # Build Plotly figure
        fig = go.Figure()

        # Add traces for dendrogram lines
        for x_coord, y_coord in zip(dendro['dcoord'], dendro['icoord']):
            fig.add_trace(go.Scatter(
                x=y_coord, 
                y=x_coord,  
                mode='lines',
                line=dict(color='blue', width=2),
                hoverinfo="y+text",
                text=[f"Distance: {round(val, 2)}" for val in x_coord]
            ))

        # Fix spacing and prevent x-axis labels from being cut off
        fig.update_layout(
            title="Region Clustering (Dendrogram)",
            xaxis_title="Regions",
            yaxis_title="Distance (Ward's method)",
            xaxis=dict(
                tickangle=0,  
                tickmode="array",
                tickvals=list(range(len(x_labels))),
                ticktext=x_labels,
                tickfont=dict(size=12), 
            ),
            yaxis=dict(autorange=True),  
            margin=dict(l=50, r=50, t=100, b=200),  # ✅ Prevent labels from getting cut off
            height=700,
            showlegend=False
        )

        return fig

    except Exception as e:
        print(f"❌ Error in create_dendrogram_chart: {str(e)}")
        raise