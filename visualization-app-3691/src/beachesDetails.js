import React, { useState, useEffect } from 'react';
import './CSS/beachesDetails.css';
import escomLogo from './Logo/escom-logo.png';

const BeachDetailsPage = () => {
  // State placeholders (ready for API data)
  const [beachName, setBeachName] = useState('[Beach Name]');
  const [coordinates, setCoordinates] = useState('[Coordinates]');
  const [lastSurveyDate, setLastSurveyDate] = useState('[Date]');
  const [wavesData, setWavesData] = useState(null);
  const [currentsData, setCurrentsData] = useState(null);
  const [vegetationData, setVegetationData] = useState([]);

  useEffect(() => {
    // Example placeholder fetch (uncomment and update URL later)
    /*
    fetch('/api/beach-details')
      .then(res => res.json())
      .then(data => {
        setBeachName(data.name);
        setCoordinates(data.coordinates);
        setLastSurveyDate(data.lastSurveyDate);
        setWavesData(data.waves);
        setCurrentsData(data.currents);
        setVegetationData(data.vegetation);
      })
      .catch(err => console.error(err));
    */
  }, []);

  return (
    <div className="beach-details-container">
      {/* HEADER */}
      <div className="beach-header">
        <img src={escomLogo} alt="ESCOM Logo" className="logo" />
        <div className="header-title">
          ESCOM BEACH DATA VISUALIZATION TOOL
        </div>
      </div>

      {/* BEACH INFO */}
      <div className="beach-details">
        <h2>BEACH: <span>{beachName}</span></h2>
        <p>Coordinates: <span>{coordinates}</span></p>
      </div>

      {/* WAVES AND CURRENTS */}
      <div className="waves-currents-row">
        <div className="section-box">
          <h3>WAVES</h3>
          <p>Last survey: {lastSurveyDate}</p>
          <div className="placeholder-box">
            {wavesData ? wavesData : '[Waves chart placeholder]'}
          </div>
        </div>
        <div className="section-box">
          <h3>CURRENTS</h3>
          <p>Last survey: {lastSurveyDate}</p>
          <div className="placeholder-box">
            {currentsData ? currentsData : '[Currents data placeholder]'}
          </div>
        </div>
      </div>

      {/* BEACH VEGETATION */}
      <div className="vegetation-section">
        <h3>BEACH VEGETATION</h3>
        <p>Last survey: {lastSurveyDate}</p>
        <div className="legend">
          <span className="legend-item native">Native</span>
          <span className="legend-item exotic">Exotic</span>
          <span className="legend-item invasive">Invasive</span>
        </div>
<div className="species-grid">
  {vegetationData.length > 0 ? (
    vegetationData.map((specie, index) => (
      <div key={index} className={`species-card ${specie.type.toLowerCase()}`}>
        <div className="species-image-placeholder" />
        <div className="species-label">{specie.name}</div>
      </div>
    ))
  ) : (
    <>
      {[
        { name: 'Specie 1', type: 'native' },
        { name: 'Specie 2', type: 'native' },
        { name: 'Specie 3', type: 'native' },
        { name: 'Specie 4', type: 'native' },
        { name: 'Specie 5', type: 'native' },
        { name: 'Specie 6', type: 'native' },
        { name: 'Specie 7', type: 'exotic' },
        { name: 'Specie 8', type: 'exotic' },
        { name: 'Specie 9', type: 'invasive' },
        { name: 'Specie 10', type: 'invasive' },
        { name: 'Specie 11', type: 'invasive' },
        { name: 'Specie 12', type: 'invasive' },
      ].map((specie, index) => (
        <div key={index} className={`species-card ${specie.type}`}>
          <div className="species-image-placeholder" />
          <div className="species-label">{specie.name}</div>
        </div>
      ))}
    </>
  )}
</div>

      </div>
    </div>
  );
};

export default BeachDetailsPage;
