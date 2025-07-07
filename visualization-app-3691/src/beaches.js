import React, { useState, useEffect } from 'react';
import './CSS/beach.css';
import escomLogo from './Logo/escom-logo.png';

const BeachPage = () => {
  // Later when backend is ready, you can fetch and set these values
  const [beachName, setBeachName] = useState('[Beach Name]');
  const [coordinates, setCoordinates] = useState('[Coordinates]');
  const [lastSurveyDate, setLastSurveyDate] = useState('[Date]');
  const [mapData, setMapData] = useState(null);
  const [beachProfile, setBeachProfile] = useState(null);
  const [granulometry, setGranulometry] = useState(null);
  const [coastalScenery, setCoastalScenery] = useState(null);
  const [coastlineEvolution, setCoastlineEvolution] = useState(null);

  // Example API placeholder (uncomment and update URL later)
  /*
  useEffect(() => {
    fetch('/api/beach')
      .then((res) => res.json())
      .then((data) => {
        setBeachName(data.name);
        setCoordinates(data.coordinates);
        setLastSurveyDate(data.lastSurveyDate);
        setMapData(data.mapData);
        setBeachProfile(data.beachProfile);
        setGranulometry(data.granulometry);
        setCoastalScenery(data.coastalScenery);
        setCoastlineEvolution(data.coastlineEvolution);
      })
      .catch((err) => console.error(err));
  }, []);
  */

  return (
    <div className="beach-page-container">
      {/* HEADER */}
      <div className="beach-header">
        <img src={escomLogo} alt="ESCOM Logo" className="logo" />
        <div className="header-title">
          ESCOM BEACH DATA VISUALIZATION TOOL
        </div>
      </div>

      {/* BEACH DETAILS */}
      <div className="beach-details">
        <h2>BEACH: <span>{beachName}</span></h2>
        <p>Coordinates: <span>{coordinates}</span></p>
      </div>

      {/* MAP */}
      <div className="map-placeholder">
        {mapData ? mapData : '[Map placeholder]'}
      </div>

      {/* SECTIONS */}
      <div className="section-row">
        <div className="section-box">
          <h3 style={{ color: 'darkblue' }}>BEACH PROFILE</h3>
          <p>Last survey: {lastSurveyDate}</p>
          <div className="placeholder-box">
            {beachProfile ? beachProfile : '[Beach profile graph placeholder]'}
          </div>
        </div>
        <div className="section-box">
          <h3 style={{ color: '#b30000' }}>GRANULOMETRY</h3>
          <p>Last survey: {lastSurveyDate}</p>
          <div className="placeholder-box">
            {granulometry ? granulometry : '[Granulometry table placeholder]'}
          </div>
        </div>
      </div>

      <div className="section-row">
        <div className="section-box">
          <h3 style={{ color: '#b30000' }}>COASTAL SCENERY</h3>
          <p>Last survey: {lastSurveyDate}</p>
          <div className="placeholder-box">
            {coastalScenery ? coastalScenery : '[Coastal scenery graph placeholder]'}
          </div>
        </div>
        <div className="section-box">
          <h3 style={{ color: '#b30000' }}>COASTLINE EVOLUTION</h3>
          <p>Last survey: {lastSurveyDate}</p>
          <div className="placeholder-box">
            {coastlineEvolution ? coastlineEvolution : '[Coastline evolution graph placeholder]'}
          </div>
        </div>
      </div>
    </div>
  );
};

export default BeachPage;
