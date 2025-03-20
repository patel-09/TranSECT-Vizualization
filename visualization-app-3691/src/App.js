import React from "react";
import PlotDisplay from "./components/PlotDisplay";
import "./App.css";

function App() {
    return (
        <div className="app-container">
            <header className="app-header">
                <h1>TranSECT Project Visualizer</h1>
            </header>

            <section className="visualization-grid">
                {/* First Row */}
                <div className="visualization-item">
                    <h2>Scatter Plot</h2>
                    <PlotDisplay plotType="scatter" />
                </div>

                <div className="visualization-item">
                    <h2>Box Plot</h2>
                    <PlotDisplay plotType="box" />
                </div>

                <div className="visualization-item">
                    <h2>Litter Histogram</h2>
                    <PlotDisplay plotType="litter" />
                </div>

                {/* Second Row */}
                <div className="visualization-item">
                    <h2>Beach Width by Region</h2>
                    <PlotDisplay plotType="beach_width" />
                </div>

                <div className="visualization-item">
                    <h2>Dunes by Beach (Circular Plot)</h2>
                    <PlotDisplay plotType="dunes" />
                </div>

                <div className="visualization-item">
                    <h2>Beaches by Sediment Type</h2>
                    <PlotDisplay plotType="sediment" />
                </div>

                <div className="visualization-item">
                    <h2>Region Clustering (Dendrogram)</h2>
                    <PlotDisplay plotType="dendrogram" />
                </div>

                <div className="visualization-item">
                    <h2>Cliff Height (Dendrogram)</h2>
                    <PlotDisplay plotType="cliff_height_dendrogram" />
                </div>

                <div className="visualization-item">
                    <h2> Dunes (Dendrogram)</h2>
                    <PlotDisplay plotType="dunes_dendrogram" />
                </div>

                <div className="visualization-item">
                    <h2>Vegetation Cover (Dendrogram)</h2>
                    <PlotDisplay plotType="vegetation_cover_dendrogram" />
                </div>

                <div className="visualization-item">
                    <h2>Density Map</h2>
                    <PlotDisplay plotType="density" />
                </div>

                <div className="visualization-item">
                    <h2>Temperature Trends</h2>
                    <PlotDisplay plotType="time" />
                </div>

                <div className="visualization-item">
                    <h2>Beach Characteristics Table</h2>
                    <PlotDisplay plotType="text" />
                </div>

                <div className="visualization-item">
                    <h2>Sediment Distribution</h2>
                    <PlotDisplay plotType="sediment-distribution" />
                </div>

                <div className="visualization-item">
                    <h2>Wind Direction Analysis</h2>
                    <PlotDisplay plotType="rose" />
                </div>
            </section>


            <footer className="app-footer">
                <p>© {new Date().getFullYear()} Visualization Dashboard. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default App;
