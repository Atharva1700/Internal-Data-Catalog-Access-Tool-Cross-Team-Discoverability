import React from "react";
import { HashRouter, Routes, Route, NavLink } from "react-router-dom";
import SearchPage from "./components/SearchPage.jsx";
import DatasetDetail from "./components/DatasetDetail.jsx";
import AccessLogPage from "./components/AccessLogPage.jsx";

export default function App() {
  return (
    <HashRouter>
      <div className="app-shell">
        <div className="nav">
          <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : "")}>
            Search Catalog
          </NavLink>
          <NavLink to="/access-log" className={({ isActive }) => (isActive ? "active" : "")}>
            Access Log
          </NavLink>
        </div>
        <Routes>
          <Route path="/" element={<SearchPage />} />
          <Route path="/datasets/:name" element={<DatasetDetail />} />
          <Route path="/access-log" element={<AccessLogPage />} />
        </Routes>
      </div>
    </HashRouter>
  );
}
