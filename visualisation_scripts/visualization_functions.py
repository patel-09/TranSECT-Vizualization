import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

df = pd.read_csv('visualisation_scripts/General List (CSES-NS-Summary-Evaluations).csv')

def create_scatter_plot():
    """Creates an interactive scatter plot of beach characteristics"""    
    fig = px.scatter(df, 
                    x='Cliff height',
                    y='Vegetation cover',
                    color='Region',
                    title='Beach Characteristics')
    return fig

def create_box_plot():
    """Creates an interactive box plot of cliff heights by region"""
    
    fig = px.box(df,
                 x='Region',
                 y='Cliff height',
                 title='Cliff Height Distribution by Region')
    return fig

def create_bar_chart():
    """Creates an interactive bar chart of average beach width by region"""
    try:
        print("Loading data for bar chart...")
        df = pd.read_csv('visualisation_scripts/General List (CSES-NS-Summary-Evaluations).csv')
        print("Data loaded successfully")
        
        # Check if required columns exist
        required_columns = ['Region', 'Beach width']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")

        # Create aggregated data with error handling
        grouped_data = df.groupby('Region')['Beach width'].agg(['mean', 'count']).reset_index()
        print("Data grouped successfully")
        
        fig = px.bar(grouped_data,
                    x='Region',
                    y='mean',
                    title='Average Beach Width by Region',
                    labels={'mean': 'Average Beach Width'})
        print("Bar chart created successfully")
        return fig
        
    except Exception as e:
        print(f"Error in create_bar_chart: {str(e)}")
        raise