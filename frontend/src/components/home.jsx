import React, { useEffect, useState } from "react";
import axios from "axios";
import "./dashboard.css";

const Home = () => {
  const [invoices, setInvoices] = useState([]);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState(null);

  const fetchUploadedFiles = async () => {
    try {
      const res = await axios.get("http://localhost:5000/uploads");
      setUploadedFiles(res.data);
    } catch (err) {
      console.error("Error fetching uploaded files:", err);
    }
  };

  useEffect(() => {
    fetchUploadedFiles();
  }, []);

  const processInvoices = async () => {
    setLoading(true);
    try {
      const response = await axios.post("http://localhost:5000/process");
      setInvoices(response.data);
      await fetchUploadedFiles(); // refresh uploaded files if needed
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  const handleFileChange = (e) => {
    setSelectedFiles(e.target.files);
  };

  const handleUpload = async () => {
    if (!selectedFiles || selectedFiles.length === 0) return;

    setUploading(true);
    try {
      for (let i = 0; i < selectedFiles.length; i++) {
        const formData = new FormData();
        formData.append("file", selectedFiles[i]);

        await axios.post("http://localhost:5000/upload", formData, {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        });
      }
      setSelectedFiles(null);
      await fetchUploadedFiles();
    } catch (err) {
      console.error("Upload error:", err);
    }
    setUploading(false);
  };

  return (
    <div className="dashboard-layout">
      <main className="main-content">
        <h1>Invoice Dashboard</h1>
        <div style={{ marginBottom: "20px" }}>
          <input
            type="file"
            accept=".pdf"
            multiple
            onChange={handleFileChange}
          />
          <button
            onClick={handleUpload}
            disabled={uploading || !selectedFiles}
            style={{ marginLeft: "10px" }}
          >
            {uploading ? "Uploading..." : "Upload PDF(s)"}
          </button>
        </div>

        <button onClick={processInvoices} disabled={loading}>
          {loading ? "Processing..." : "Process New Invoices"}
        </button>

        <section style={{ marginTop: "20px" }}>
          <h2>Uploaded PDFs</h2>
          {uploadedFiles.length === 0 && <p>No uploaded PDFs found.</p>}
          <ul>
            {uploadedFiles.map((file) => (
              <li key={file}>{file}</li>
            ))}
          </ul>
        </section>
      </main>
    </div>
  );
};

export default Home;
