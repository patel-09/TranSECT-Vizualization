import React, { useState } from 'react';
import './App.css'; // Import CSS for styling

function App() {
    const [visualizations, setVisualizations] = useState([]);

    const handleFileUpload = (event) => {
        const files = Array.from(event.target.files); // Convert FileList to array
        if (!files || files.length === 0) return;

        const newVisualizations = [];
        files.forEach(file => {
            const reader = new FileReader();
            reader.onload = (e) => {
                newVisualizations.push(e.target.result); // Store data URL
                if (newVisualizations.length === files.length) {
                    setVisualizations(prevVisualizations => [...prevVisualizations, ...newVisualizations]);
                }
            };
            reader.readAsDataURL(file); // Read file as data URL
        });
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
                    multiple // Allow multiple file uploads
                    accept="image/*" // Accept only image files (you can adjust this)
                    style={{ display: 'none' }} // Hide default input
                    onChange={handleFileUpload}
                />
                <label htmlFor="upload-button" className="upload-button">
                    <i className="fas fa-upload"></i> Upload Visualizations
                </label>
            </section>

            <section className="visualization-grid">
                {visualizations.map((visualization, index) => (
                    <div key={index} className="visualization-item">
                        <img src={visualization} alt={`Visualization ${index + 1}`} className="visualization-image" />
                    </div>
                ))}
                {visualizations.length === 0 && (
                    <div className="empty-message">
                        <p>No visualizations uploaded yet. Use the upload button above.</p>
                    </div>
                )}
            </section>

            <footer className="app-footer">
                <p>© {new Date().getFullYear()} Visualization Dashboard. All rights reserved.</p>
            </footer>
        </div>
    );
}

export default App;