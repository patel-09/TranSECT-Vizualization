import React, { useEffect, useState } from "react";
import "./CSS/weather.css";
import Header from "./components/Header";
import PlotDisplay from "./components/PlotDisplay";

const WeatherHeader = () => {
  const [stationName] = useState("[Station Name]");
  const [coordinates] = useState("[Coordinates]");
  const [pwsReference] = useState("[PWS Reference]");
  const [cocoRahsUser] = useState("[CoCoRaHS User]");
  const [realTimeData] = useState(null);
  const [graphsAuto] = useState([]);
  const [graphsManual] = useState([]);

  return (
    <div className="weather-header-container">
      <Header title="ESCOM BEACH DATA VISUALIZATION TOOL" />

      <section className="station-details">
        <h2>Station Overview</h2>
        <p>
          <strong>Station:</strong> <span>{stationName}</span><br />
          <strong>Coordinates:</strong> <span>{coordinates}</span><br />
          <strong>PWS Ref:</strong> <span>{pwsReference}</span> • <strong>CoCoRaHS User:</strong> <span>{cocoRahsUser}</span>
        </p>
      </section>

      <section className="weather-section">
        <h2 className="section-title">🌤️ Real-Time Weather</h2>
        <div className="weather-content">
          <div className="weather-box">
            <h3>Current Conditions</h3>
            <div className="placeholder-box">
              {realTimeData ?? "Live data coming soon..."}
            </div>
          </div>
          <div className="weather-box">
            <h3>Station Map</h3>
            <div className="placeholder-box">
              <PlotDisplay plotType="beach_profile_map" />
            </div>
          </div>
        </div>
      </section>

      <section className="historical-section">
        <h2 className="section-title">📊 Weather Historical Records</h2>
        <h3 className="sub-title">Automatic Weather Station</h3>
        {(graphsAuto.length > 0 ? graphsAuto : [
          "daily_dew_point",
          "daily_wind_speed",
          "daily_wind_direction",
          "daily_precipitation",
          "daily_pressure"
        ]).map((type, idx) => (
          <div key={idx} className="graph-placeholder">
            {typeof type === "string" ? <PlotDisplay plotType={type} /> : type}
          </div>
        ))}

        <h3 className="sub-title">Manual Weather Station</h3>
        {(graphsManual.length > 0 ? graphsManual : [
          "precip-vs-snow",
          "snowpack-depth",
          "precipitation",
          "snowfall-trend",
          "snowpack-density"
        ]).map((type, idx) => (
          <div key={idx} className="graph-placeholder">
            {typeof type === "string" ? <PlotDisplay plotType={type} /> : type}
          </div>
        ))}
      </section>
    </div>
  );
};

export default WeatherHeader;
