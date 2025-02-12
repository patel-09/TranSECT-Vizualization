import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
    const [visualizations, setVisualizations] = useState([]);

    // Fetch existing visualizations on page load
    useEffect(() => {
        fetch("http://localhost:5001/images")
            .then(response => response.json())
            .then(data => {
                console.log("Fetched Image URLs:", data);
                if (Array.isArray(data)) {
                    const validImages = data
                        .filter(url => url && typeof url === "string" && url.startsWith("http")) // Remove invalid entries
                        .map(url => url.trim()); // Ensure there are no spaces causing broken images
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
        formData.append("image", files[0]); // Upload one image at a time

        try {
            const response = await fetch("http://localhost:5001/upload", {
                method: "POST",
                body: formData,
            });

            const result = await response.json();
            console.log("Upload Response:", result);

            if (result.url) {
                setVisualizations(prev => [...prev, result.url]); // Add new image to state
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
                        .filter((visualization) => visualization) // Remove empty values
                        .map((visualization, index) => (
                            <div key={index} className="visualization-item">
                                <img
                                    src={visualization}
                                    alt={`Visualization ${index + 1}`}
                                    className="visualization-image"
                                    onError={(e) => {
                                        console.warn("Broken image detected:", e.target.src);
                                        e.target.parentNode.remove(); // Remove the parent div of the broken image
                                    }}
                                />
                            </div>
                        ))
                ) : (
                    <p className="empty-message">No visualizations uploaded yet.</p>
                )}
            </section>


            <footer className="app-footer">
                <p>© {new Date().getFullYear()} Visualization Dashboard. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default App;
