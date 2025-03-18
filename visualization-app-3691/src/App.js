import React, { useState } from "react";
import PlotDisplay from "./components/PlotDisplay";
import "./App.css";

const plotKeywords = {
    scatter: "Scatter",
    box: "Box",
    litter: "Histogram",
    beach_width: "Bar",
    dunes: "Circular",
    sediment: "Bar",
    dendrogram: "Clustering"
};

function App() {
    const [filterKeyword, setFilterKeyword] = useState("All"); // "All" for showing all plots

    const handleFilterChange = (event) => {
        setFilterKeyword(event.target.value);
    };

    const visualizationItems = [ // Array to manage visualizations more easily
        { plotType: "scatter", title: "Scatter Plot", keyword: plotKeywords.scatter },
        { plotType: "box", title: "Box Plot", keyword: plotKeywords.box },
        { plotType: "litter", title: "Litter Histogram", keyword: plotKeywords.litter },
        { plotType: "beach_width", title: "Beach Width by Region", keyword: plotKeywords.beach_width },
        { plotType: "dunes", title: "Dunes by Beach (Circular Plot)", keyword: plotKeywords.dunes },
        { plotType: "sediment", title: "Beaches by Sediment Type", keyword: plotKeywords.sediment },
        { plotType: "dendrogram", title: "Region Clustering (Dendrogram)", keyword: plotKeywords.dendrogram },
    ];

    const uniqueKeywords = ["All", ...new Set(Object.values(plotKeywords))]; // Get unique keywords

    const filteredVisualizations = filterKeyword === "All"
        ? visualizationItems
        : visualizationItems.filter(item => item.keyword === filterKeyword);

    return (
        <div className="app-container">
            <header className="app-header">
                <h1>TranSECT Project Visualizer</h1>
            </header>

            <section className="plot-controls"> {/* Add filter controls section */}
                <label htmlFor="plot-filter">Filter by Type: </label>
                <select id="plot-filter" value={filterKeyword} onChange={handleFilterChange}>
                    {uniqueKeywords.map(keyword => (
                        <option key={keyword} value={keyword}>{keyword}</option>
                    ))}
                </select>
            </section>


            <section className="visualization-grid">
                {filteredVisualizations.map(item => (
                    <div key={item.plotType} className="visualization-item">
                        <h2>{item.title}</h2>
                        <PlotDisplay plotType={item.plotType} />
                    </div>
                ))}
            </section>

            <footer className="app-footer">
                <p>© {new Date().getFullYear()} TranSECT Project Visualizer. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default App;