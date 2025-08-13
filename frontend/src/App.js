import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import InvoiceDashboard from "./components/InvoiceDashboard";
import InvoiceDetail from "./components/InvoiceCard";
import "./App.css";

const App = () => (
  <Router>
    <Routes>
      <Route path="/" element={<InvoiceDashboard />} />
      <Route path="/invoice/:filename" element={<InvoiceDetail />} />
    </Routes>
  </Router>
);

export default App;
