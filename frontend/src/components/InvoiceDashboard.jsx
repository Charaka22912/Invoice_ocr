// src/pages/InvoiceDashboard.jsx
import React, { useState } from "react";
import "./dashboard.css"; // Assuming you have some styles for the dashboard
import Sidebar from "./sidebar";
import Invoicelist from "./invoicelist";
import Home from "./home";

const InvoiceDashboard = () => {
  const [activeMenu, setActiveMenu] = useState("invoices"); // default to invoices

  return (
    <div className="dashboard-layout">
      {/* Sidebar */}
      <Sidebar activeMenu={activeMenu} setActiveMenu={setActiveMenu} />

      {activeMenu === "invoices" && <Invoicelist />}

      {activeMenu === "dashboard" && <Home />}

      {activeMenu === "reports" && (
        <main className="main-content">
          <h1 className="dashboard-title">Reports</h1>
          <p>Report data will be displayed here.</p>
        </main>
      )}

      {activeMenu === "settings" && (
        <main className="main-content">
          <h1 className="dashboard-title">Settings</h1>
          <p>Configuration options here.</p>
        </main>
      )}
    </div>
  );
};

export default InvoiceDashboard;
