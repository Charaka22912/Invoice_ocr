import React from "react";
import { useState, useEffect } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

export default function Invoicelist() {
  const [invoices, setInvoices] = useState([]);
  const navigate = useNavigate();

  const fetchInvoices = async () => {
    try {
      const response = await axios.get("http://localhost:5000/invoices");
      // Filter to only "new" invoices - assuming backend sends status or you use a separate API.
      // For now, let's just show all.
      setInvoices(response.data);
    } catch (err) {
      console.error("Error fetching invoices:", err);
    }
  };

  useEffect(() => {
    fetchInvoices();
  }, []);

  return (
    <div>
      <div className="invoice-grid">
        {invoices.length === 0 && <p>No new invoices to display.</p>}
        {invoices.map((inv) => (
          <div
            key={inv.filename}
            onClick={() =>
              navigate(`/invoice/${encodeURIComponent(inv.filename)}`, {
                state: { invoice: inv },
              })
            }
            className="invoice-card"
          >
            <h3>{inv.filename}</h3>
            <p>Invoice #: {inv.extracted_data.InvoiceNumber || "-"}</p>
            <p>Date: {inv.extracted_data.InvoiceDate || "-"}</p>
            <p>Supplier: {inv.extracted_data.SupplierName || "-"}</p>
            <p>Total: {inv.extracted_data.TotalAmount || "-"}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
