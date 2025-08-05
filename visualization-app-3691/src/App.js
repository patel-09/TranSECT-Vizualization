import React from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import BeachPage from "./beaches";
import WeatherPage from "./weather";

const App = () => {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Navigate to="/beaches" />} />
        <Route path="/beaches" element={<BeachPage />} />
        <Route path="/weather" element={<WeatherPage />} />
      </Routes>
    </Router>
  );
};

export default App;
