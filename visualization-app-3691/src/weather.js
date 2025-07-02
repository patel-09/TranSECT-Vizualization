import React, { useState, useEffect } from 'react';
import './CSS/weather.css';
import escomLogo from './Logo/escom-logo.png';

const WeatherHeader = () => {
  // Default placeholders — will be replaced when API data arrives
  const [stationName, setStationName] = useState('[Station Name]');
  const [coordinates, setCoordinates] = useState('[Coordinates]');
  const [pwsReference, setPwsReference] = useState('[PWS Reference]');
  const [cocoRahsUser, setCocoRahsUser] = useState('[CoCoRaHS User]');
  const [realTimeData, setRealTimeData] = useState(null);
  const [graphsAuto, setGraphsAuto] = useState([]);
  const [graphsManual, setGraphsManual] = useState([]);

  useEffect(() => {
    // Example placeholder API call (update URL when backend is ready)
    /*
    fetch('/api/weather')
      .then(res => res.json())
      .then(data => {
        setStationName(data.stationName);
        setCoordinates(data.coordinates);
        setPwsReference(data.pwsReference);
        setCocoRahsUser(data.cocoRahsUser);
        setRealTimeData(data.realTime);
        setGraphsAuto(data.graphsAuto);
        setGraphsManual(data.graphsManual);
      })
      .catch(err => console.error(err));
    */
  }, []);

  return (
    <div className="weather-header-container">
      {/* HEADER */}
      <div className="weather-header">
        <img src={escomLogo} alt="ESCOM Logo" className="logo" />
        <div className="header-title" >
          ESCOM WEATHER DATA VISUALIZATION TOOL
        </div>
      </div>

      {/* STATION DETAILS */}
      <div className="station-details">
        <h2>STATION <span>{stationName}</span></h2>
        <p>
          Coordinates: <span>{coordinates}</span> • 
          PWS reference: <span>{pwsReference}</span> • 
          CoCoRaHS user: <span>{cocoRahsUser}</span>
        </p>
      </div>

      {/* REAL TIME WEATHER */}
      <div className="weather-section">
        <h2 className="section-title">REAL TIME WEATHER</h2>
        <div className="weather-content">
          <div className="weather-box">
            <h3>CURRENT CONDITIONS</h3>
            <div className="placeholder-box">
              {realTimeData ? realTimeData : '[Current conditions data placeholder]'}
            </div>
          </div>
          <div className="weather-box">
            <h3>MAP</h3>
            <div className="placeholder-box">
              [Map placeholder]
            </div>
          </div>
        </div>
      </div>

      {/* HISTORICAL RECORDS */}
      <div className="historical-section">
        <h2 className="section-title">WEATHER HISTORICAL RECORDS</h2>
        <h3 className="sub-title">Automatic Weather Station</h3>

        {graphsAuto.length > 0 ? (
          graphsAuto.map((graph, index) => (
            <div key={index} className="graph-placeholder">
              {graph}
            </div>
          ))
        ) : (
          <>
            <div className="graph-placeholder">[Graph 1 placeholder]</div>
            <div className="graph-placeholder">[Graph 2 placeholder]</div>
            <div className="graph-placeholder">[Graph 3 placeholder]</div>
            <div className="graph-placeholder">[Graph 4 placeholder]</div>
            <div className="graph-placeholder">[Graph 5 placeholder]</div>
          </>
        )}

        <h3 className="sub-title">Manual Weather Station</h3>

        {graphsManual.length > 0 ? (
          graphsManual.map((graph, index) => (
            <div key={index} className="graph-placeholder">
              {graph}
            </div>
          ))
        ) : (
          <>
            <div className="graph-placeholder">[Graph 1 placeholder]</div>
            <div className="graph-placeholder">[Graph 2 placeholder]</div>
            <div className="graph-placeholder">[Graph 3 placeholder]</div>
          </>
        )}
      </div>
    </div>
  );
};

export default WeatherHeader;
