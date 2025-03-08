import React, { useState, useEffect } from 'react';
import PlotDisplay from './components/PlotDisplay';
import './App.css';

function App() {
    const [visualizations, setVisualizations] = useState([]);
    const [activePlot, setActivePlot] = useState('scatter');

    useEffect(() => {
        fetch("http://localhost:5001/images")
            .then(response => response.json())
            .then(data => {
                console.log("Fetched Image URLs:", data);
                if (Array.isArray(data)) {
                    const validImages = data
                        .filter(url => url && typeof url === "string" && url.startsWith("http")) 
                        .map(url => url.trim()); 
                    setVisualizations(validImages);
                }
            })
            .catch(error => console.error("Error fetching images:", error));
    }, []);

    // Handle file upload
    const handleFileUpload = async (event) => {
        const files = Array.from(event.target.files);
        if (!files || files.length === 0) return;

        const formData = new FormData();
        formData.append("image", files[0]); 

        try {
            const response = await fetch("http://localhost:5001/upload", {
                method: "POST",
                body: formData,
            });

            const result = await response.json();
            console.log("Upload Response:", result);

            if (result.url) {
                setVisualizations(prev => [...prev, result.url]); 
            }
        } catch (error) {
            console.error("Upload error:", error);
        }
    };

    return (
        <div className="app-container">
            <header className="app-header">
                <h1>Visualization Project</h1>
            </header>

            <section className="upload-section">
                <input
                    type="file"
                    id="upload-button"
                    accept="image/*"
                    style={{ display: 'none' }}
                    onChange={handleFileUpload}
                />
                <label htmlFor="upload-button" className="upload-button">
                    Upload Visualizations
                </label>
            </section>

            <section className="visualization-grid">
                {visualizations.length > 0 ? (
                    visualizations
                        .filter((visualization) => visualization) 
                        .map((visualization, index) => (
                            <div key={index} className="visualization-item">
                                <img
                                    src={visualization}
                                    alt={`Visualization ${index + 1}`}
                                    className="visualization-image"
                                    onError={(e) => {
                                        console.warn("Broken image detected:", e.target.src);
                                        e.target.parentNode.remove(); 
                                    }}
                                />
                            </div>
                        ))
                ) : (
                    <p className="empty-message">No visualizations uploaded yet.</p>
                )}
            </section>

            <div className="plot-controls">
                <button onClick={() => setActivePlot('scatter')}>Scatter Plot</button>
                <button onClick={() => setActivePlot('box')}>Box Plot</button>
            </div>
            <PlotDisplay plotType={activePlot} />

            <footer className="app-footer">
                <p>© {new Date().getFullYear()} Visualization Dashboard. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default App;
 