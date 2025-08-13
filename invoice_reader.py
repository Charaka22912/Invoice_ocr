import os
import io
import shutil
import json
import re
import threading
from flask import Flask, jsonify, request, send_from_directory, abort
from flask_cors import CORS
from pdf2image import convert_from_path
from google.cloud import vision
import ollama
from db import init_db, insert_invoice, update_status, get_invoices_by_status

# --- CONFIG ---
UPLOAD_FOLDER = "upload"
IN_PROCESS_FOLDER = "inprocess"
COMPLETE_FOLDER = "complete"
UNCOMPLETE_FOLDER = "uncomplete"
GOOGLE_KEY_PATH = r"C:\Users\chara\Desktop\Mobitel\NIC\vision-key.json"

# --- SETUP ---
app = Flask(__name__)
CORS(app)
init_db()

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(IN_PROCESS_FOLDER, exist_ok=True)
os.makedirs(COMPLETE_FOLDER, exist_ok=True)
os.makedirs(UNCOMPLETE_FOLDER, exist_ok=True)

vision_client = vision.ImageAnnotatorClient.from_service_account_file(GOOGLE_KEY_PATH)
excel_lock = threading.Lock()

def extract_text_google_vision(pdf_path):
    pages = convert_from_path(pdf_path, 300)
    full_text = ""
    for page in pages:
        img_bytes = io.BytesIO()
        page.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        image = vision.Image(content=img_bytes.read())
        response = vision_client.text_detection(image=image)
        if response.error.message:
            print("Google Vision Error:", response.error.message)
            return None
        annotations = response.text_annotations
        if annotations:
            full_text += annotations[0].description + "\n"
            print(full_text)
    return full_text.strip()

def parse_with_ollama_qwen(text):
    prompt = f"""
    You are an invoice extraction assistant. 
    Carefully analyze the provided invoice text and return ONLY a valid JSON object with the following fields:

    - Invoice Number: Extract the exact invoice number (often labeled "Invoice No", "Invoice Number", or similar).
    - Invoice Date: Extract the exact date of the invoice (often labeled "Invoice Date" or "Date").
    - Supplier Name: Extract the full legal name of the supplier/company issuing the invoice.
    - PO Number: Extract the purchase order number, which may appear as "PO No", "PO Number", "Customer Order", or "Purchase Order".
    - Total Amount: Extract the final total payable amount after tax (often labeled "Total", "Net Total", or "Amount Payable").

    Rules:
    - Return only JSON, no explanations or extra text.
    - If a field is not found, return null for that field.
    - Preserve the original formatting for numbers (e.g., commas, decimals) and dates as in the source text.

    Invoice text:
    {text}
    """
    response = ollama.chat(model="qwen3:8b", messages=[{"role": "user", "content": prompt}])
    content = response["message"]["content"] if "message" in response else response["messages"][-1]["content"]
    json_match = re.search(r'\{.*\}', content, re.DOTALL)
    if json_match:
        try:
            data = json.loads(json_match.group(0))
            print(text)
            return (
                data.get("Invoice Number"),
                data.get("Invoice Date"),
                data.get("Supplier Name"),
                data.get("PO Number"),
                data.get("Total Amount"),
            )
        except Exception as e:
            print("Failed to parse Ollama JSON:", e)
            return None
    else:
        print("No JSON found in Ollama output:", content)
        return None

def process_invoice_file(file_path):
    filename = os.path.basename(file_path)
    inprocess_path = os.path.join(IN_PROCESS_FOLDER, filename)

    # Move file to inprocess folder
    shutil.move(file_path, inprocess_path)
    print(f"🔄 Moved {filename} to inprocess.")

    print(f"🔍 Processing {filename}...")

    text = extract_text_google_vision(inprocess_path)
    if not text:
        update_status(filename, "uncomplete")
        shutil.move(inprocess_path, os.path.join(UNCOMPLETE_FOLDER, filename))
        print(f"✗ {filename} could not be processed (no text).")
        return None

    details = parse_with_ollama_qwen(text)
    if details and all(details[:5]):
        # **Insert the parsed data into the database here**
        insert_invoice(
            filename=filename,
            number=details[0],
            date=details[1],
            supplier=details[2],
            po_number=details[3],
            total=details[4],  # Can be JSON string if needed, here string assumed
            status="inprocess"
        )
        send_to_apex({
            "InvoiceNumber": details[0],
            "PONumber": details[3],
            "InvoiceDate": details[1],
            "ReceivedDate": details[1],  # or another date if you have it
            "Description": f"Invoice from {details[2]}"
        })
        update_status(filename, "inprocess")  # status remains inprocess until approval
        print(f"✓ {filename} processed successfully and saved to DB (status: inprocess).")
        return {
            "filename": filename,
            "extracted_data": {
                "InvoiceNumber": details[0],
                "InvoiceDate": details[1],
                "SupplierName": details[2],
                "PONumber": details[3],
                "TotalAmount": details[4],
            }
        }
        # Send extracted details to APEX

    else:
        update_status(filename, "uncomplete")
        shutil.move(inprocess_path, os.path.join(UNCOMPLETE_FOLDER, filename))
        print(f"✗ {filename} moved to uncomplete (missing fields). Details: {details}")
        return None

@app.route("/process", methods=["POST"])
def process_all_uploads():
    processed = []
    for filename in os.listdir(UPLOAD_FOLDER):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            result = process_invoice_file(file_path)
            if result:
                processed.append(result)
    return jsonify(processed)


@app.route("/invoices", methods=["GET"])
def get_invoices():
    rows = get_invoices_by_status("inprocess")
    invoices = []
    for row in rows:
        invoices.append({
            "filename": row[0],
            "extracted_data": {
                "InvoiceNumber": row[1],
                "InvoiceDate": row[2],
                "SupplierName": row[3],
                "PONumber":row[4],
                "TotalAmount": row[5]  # Keep this simple, no json.loads
            }
        })
    return jsonify(invoices)

@app.route("/approve", methods=["POST"])
def approve_invoice():
    filename = request.json.get("filename")
    if not filename:
        return jsonify({"error": "Missing filename"}), 400

    # Move from inprocess to complete
    src_path = os.path.join(IN_PROCESS_FOLDER, filename)
    dest_path = os.path.join(COMPLETE_FOLDER, filename)
    if os.path.exists(src_path):
        shutil.move(src_path, dest_path)
        update_status(filename, "complete")
        return jsonify({"message": f"Invoice {filename} approved and moved to complete."})
    else:
        return jsonify({"error": "File not found in inprocess"}), 404

@app.route("/reject", methods=["POST"])
def reject_invoice():
    data = request.get_json()
    filename = data.get("filename")  # ✅ Now reads from JSON body

    source_path = os.path.join("inprocess", filename)
    target_path = os.path.join("uncomplete", filename)

    if not os.path.exists(source_path):
        return abort(404, description="File not found in inprocess folder.")

    os.makedirs("uncomplete", exist_ok=True)

    try:
        shutil.move(source_path, target_path)
    except Exception as e:
        return abort(500, description=f"Error moving file: {str(e)}")

    update_status(filename, "rejected")

    return jsonify({"message": f"Invoice '{filename}' rejected and moved to 'uncomplete'."})


@app.route("/pdf/<path:filename>", methods=["GET"])
def serve_pdf(filename):
    for folder in [COMPLETE_FOLDER, IN_PROCESS_FOLDER, UPLOAD_FOLDER, UNCOMPLETE_FOLDER]:
        path = os.path.join(folder, filename)
        if os.path.exists(path):
            return send_from_directory(folder, filename)
    abort(404)
@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if file and file.filename.lower().endswith(".pdf"):
        save_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(save_path)
        return jsonify({"message": f"File {file.filename} uploaded successfully"})
    else:
        return jsonify({"error": "Only PDF files are allowed"}), 400

@app.route("/uploads", methods=["GET"])
def list_uploaded_pdfs():
        files = [f for f in os.listdir(UPLOAD_FOLDER) if f.lower().endswith(".pdf")]
        return jsonify(files)

import requests

def send_to_apex(invoice_data):
    """
    invoice_data: dict with keys:
    InvoiceNumber, PONumber, InvoiceDate, ReceivedDate, Description
    """
    url = "http://172.27.68.107:8080/ords/apex_default_ws/xxmbt/invoiceregistry/api/"
    params = {
        "P_INVOICE_NUM": invoice_data.get("InvoiceNumber", "N/A"),
        "P_PO_NUMBER": invoice_data.get("PONumber", "N/A"),
        "P_RECEIVED_DATE": invoice_data.get("ReceivedDate", invoice_data.get("InvoiceDate", "01-JAN-1970")),
        "P_INVOICE_DATE": invoice_data.get("InvoiceDate", "01-JAN-1970"),
        "P_INVOICE_DESCRIPTION": invoice_data.get("Description", "")
    }
    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            print("✅ Sent to APEX successfully:", response.text)
        else:
            print("❌ Failed to send to APEX:", response.status_code, response.text)
    except Exception as e:
        print("❌ Error sending to APEX:", e)

if __name__ == "__main__":
    app.run(debug=True)
