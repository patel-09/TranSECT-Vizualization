import React, { useState } from "react";
import "./CSS/beach.css";
import PlotDisplay from "./components/PlotDisplay";
import Header from "./components/Header";

const BeachPage = () => {
  //Hard code Beach name until frontend filtering is implemented
  const [beachName] = useState("Moose Head Beach");
  const [coordinates] = useState("[Coordinates]");
  const [lastSurveyDate] = useState("[Date]");
  const [wavesData, setWavesData] = useState(null);
  const [currentsData, setCurrentsData] = useState(null);
  const [vegetationData, setVegetationData] = useState([]);
  const [stationName] = useState("[Station Name]");

  return (
    <div className="beach-page-container">
      <Header title="ESCOM BEACH DATA VISUALIZATION TOOL" />
      <section className="station-details">
        <h2>Station Overview</h2>
        <p>
          <strong>Station:</strong> <span>{stationName}</span><br />
          <strong>Coordinates:</strong> <span>{coordinates}</span><br />
        </p>
      </section>
      <div className="beach-section">
        <h2 className="section-title">
          BEACH: <span>{beachName}</span>
        </h2>
      </div>

      {/* MAP DISPLAY */}
      <div className="box-container">
        <div className="plot-box-map">
          <PlotDisplay plotType="beach_profile_map" />
        </div>
      </div>

      {/* PROFILE & GRANULOMETRY */}
      <div className="box-row">
        <div className="box">
          <h3 className="section-heading">BEACH PROFILE</h3>
          <div className="plot-box">
            <PlotDisplay plotType="beach_profile_line" />
          </div>
        </div>
        <div className="box">
          <h3 className="section-heading">GRANULOMETRY</h3>
          <div className="plot-box">[Placeholder]</div>
        </div>
      </div>

      {/* SCENERY & COASTLINE */}
      <div className="box-row">
        <div className="box">
          <h3 className="section-heading">COASTAL SCENERY</h3>
          <div className="plot-box">[Placeholder]</div>
        </div>
        <div className="box">
          <h3 className="section-heading">COASTLINE EVOLUTION</h3>
          <div className="plot-box">[Placeholder]</div>
        </div>
      </div>

      {/* WAVES & CURRENTS */}
      <div className="box-row waves-currents-row">
        <div className="box">
          <h3 className="section-heading">WAVES</h3>
          <div className="plot-box">
            {wavesData ? wavesData : "[Waves chart placeholder]"}
          </div>
        </div>
        <div className="box">
          <h3 className="section-heading">CURRENTS</h3>
          <div className="plot-box">
            {currentsData ? currentsData : "[Currents data placeholder]"}
          </div>
        </div>
      </div>

      {/* BEACH VEGETATION */}
      <div className="vegetation-section">
        <h3>BEACH VEGETATION</h3>
        <div className="legend">
          <span className="legend-item native">Native</span>
          <span className="legend-item exotic">Exotic</span>
          <span className="legend-item invasive">Invasive</span>
        </div>
        <div className="species-grid">
          {vegetationData.length > 0 ? (
            vegetationData.map((specie, index) => (
              <div
                key={index}
                className={`species-card ${specie.type.toLowerCase()}`}
              >
                <div className="species-image-placeholder" />
                <div className="species-label">{specie.name}</div>
              </div>
            ))
          ) : (
            <>
              {[
                { name: "Specie 1", type: "native" },
                { name: "Specie 2", type: "native" },
                { name: "Specie 3", type: "native" },
                { name: "Specie 4", type: "native" },
                { name: "Specie 5", type: "native" },
                { name: "Specie 6", type: "native" },
                { name: "Specie 7", type: "exotic" },
                { name: "Specie 8", type: "exotic" },
                { name: "Specie 9", type: "invasive" },
                { name: "Specie 10", type: "invasive" },
                { name: "Specie 11", type: "invasive" },
                { name: "Specie 12", type: "invasive" },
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

export default BeachPage;
