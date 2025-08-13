// src/pages/InvoiceDetail.jsx
import React, { useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import axios from "axios";
import "./invoicecard.css";

const InvoiceDetail = () => {
  const { filename } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const invoice = location.state?.invoice;

  const [formData, setFormData] = useState(
    invoice?.extracted_data || {
      InvoiceNumber: "",
      InvoiceDate: "",
      SupplierName: "",
      PONumber: "",
      TotalAmount: "",
    }
  );

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((fd) => ({ ...fd, [name]: value }));
  };

  const approveInvoice = async () => {
    try {
      await axios.post("http://localhost:5000/approve", {
        filename,
        updatedData: formData,
      });
      alert("Invoice approved!");
      navigate("/");
    } catch (err) {
      console.error("Approval failed:", err);
    }
  };

  const handleReject = (filename) => {
    fetch("http://localhost:5000/reject", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ filename }), // ✅ send only the filename
    })
      .then((res) => res.json())
      .then((data) => {
        console.log("Rejected:", data);
        alert("Invoice rejected!");
        navigate("/");
      })
      .catch((err) => {
        console.error("Reject Error:", err);
      });
  };
  return (
    <div className="invoice-detail-container">
      <button className="back-button" onClick={() => navigate("/")}>
        ← Back to Dashboard
      </button>
      <h1 className="invoice-title">Invoice Detail: {filename}</h1>

      <div className="invoice-content">
        {/* PDF preview */}
        <iframe
          src={`http://localhost:5000/pdf/${filename}`}
          title="Invoice PDF"
          className="invoice-pdf"
        />

        {/* Editable form */}
        <div className="invoice-form">
          <h2 className="form-title">Extracted Data</h2>

          <label className="form-label">
            Invoice Number:
            <input
              type="text"
              name="InvoiceNumber"
              value={formData.InvoiceNumber}
              onChange={handleChange}
              className="form-input"
            />
          </label>

          <label className="form-label">
            Invoice Date:
            <input
              type="text"
              name="InvoiceDate"
              value={formData.InvoiceDate}
              onChange={handleChange}
              className="form-input"
            />
          </label>

          <label className="form-label">
            Supplier Name:
            <input
              type="text"
              name="SupplierName"
              value={formData.SupplierName}
              onChange={handleChange}
              className="form-input"
            />
          </label>
          <label className="form-label">
            PO Number:
            <input
              type="text"
              name="SupplierName"
              value={formData.PONumber}
              onChange={handleChange}
              className="form-input"
            />
          </label>

          <label className="form-label">
            Total Amount:
            <input
              type="text"
              name="TotalAmount"
              value={formData.TotalAmount}
              onChange={handleChange}
              className="form-input"
            />
          </label>

          <div className="button-group">
            <button onClick={approveInvoice} className="approve-button">
              Approve
            </button>
            {/* <button onClick={handleReject} className="reject-button">
              Reject
            </button> */}
            <button
              onClick={() => handleReject(invoice.filename)}
              className="reject-button"
            >
              Reject
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default InvoiceDetail;
