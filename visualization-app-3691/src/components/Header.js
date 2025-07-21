import React from "react";
import { Link } from "react-router-dom";
import escomLogo from "../Logo/escom-logo.png"; // adjust path if needed
import "../CSS/Header.css"; // or header.css if you split

const Header = ({ title }) => {
  return (
    <div className="beach-header">
      <img src={escomLogo} alt="ESCOM Logo" className="logo" />

      <div className="header-center">
        <h1 className="header-title">{title}</h1>
      </div>

      <div className="dropdown">
        <button className="dropbtn">☰</button>
        <div className="dropdown-content">
          <Link to="/beaches">Beach</Link>
          <Link to="/weather">Weather</Link>
        </div>
      </div>
    </div>
  );
};

export default Header;
