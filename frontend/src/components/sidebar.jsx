import React from "react";

const Sidebar = ({ activeMenu, setActiveMenu }) => {
  return (
    <aside className="sidebar">
      <h2 className="sidebar-title">Menu</h2>
      <ul>
        <li
          className={activeMenu === "dashboard" ? "active" : ""}
          onClick={() => setActiveMenu("dashboard")}
        >
          Dashboard
        </li>
        <li
          className={activeMenu === "invoices" ? "active" : ""}
          onClick={() => setActiveMenu("invoices")}
        >
          Invoices
        </li>
        <li
          className={activeMenu === "reports" ? "active" : ""}
          onClick={() => setActiveMenu("reports")}
        >
          Reports
        </li>
        <li
          className={activeMenu === "settings" ? "active" : ""}
          onClick={() => setActiveMenu("settings")}
        >
          Settings
        </li>
      </ul>
    </aside>
  );
};

export default Sidebar;
