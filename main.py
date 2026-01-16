import os
import time
import zipfile
import subprocess
import qrcode
from io import BytesIO
from pdf2docx import Converter
from PIL import Image, ImageDraw
from pdf2image import convert_from_path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from docx import Document

# Note: Appwrite Functions provide a /tmp directory for writing files
UPLOAD_FOLDER = "/tmp/uploads"
OUTPUT_FOLDER = "/tmp/outputs"

def convert_via_libreoffice(input_path, output_folder):
    # Ensure LibreOffice is available in the Appwrite environment runtime
    subprocess.run([
        'libreoffice', '--headless', '--convert-to', 'pdf', 
        '--outdir', output_folder, input_path
    ], check=True)

def handler(context):
    # 1. Initialize folders
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        os.makedirs(folder, exist_ok=True)

    # 2. Get Request Data
    # Appwrite provides req/res via context
    req = context.req
    res = context.res

    if req.method != 'POST':
        return res.send("Please send a POST request", 400)

    try:
        # Note: Appwrite handles multipart/form-data specifically. 
        # For simplicity in serverless, users often upload to Appwrite Storage first,
        # but here we assume you're sending the file in the body.
        
        # conversion_type passed via header or query param
        conversion = req.query.get('type', '').upper()
        unique_prefix = str(int(time.time()))
        
        # Binary data from request
        file_data = req.body_binary 
        temp_input = os.path.join(UPLOAD_FOLDER, f"input_{unique_prefix}")
        
        with open(temp_input, "wb") as f:
            f.write(file_data)

        output_path = os.path.join(OUTPUT_FOLDER, f"output_{unique_prefix}")

        # --- Simplified Logic Flow ---
        if "PDF TO WORD" in conversion:
            output_path += ".docx"
            cv = Converter(temp_input)
            cv.convert(output_path)
            cv.close()
        
        elif "IMAGE TO PDF" in conversion:
            output_path += ".pdf"
            img = Image.open(temp_input)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            img.save(output_path, "PDF")
        
        # ... (Add other conversion blocks here using the same logic)

        # Read converted file to return
        with open(output_path, "rb") as f:
            result_data = f.read()

        # Clean up
        os.remove(temp_input)
        os.remove(output_path)

        return res.binary(result_data)

    except Exception as e:
        context.error(f"Error: {str(e)}")
        return res.json({"error": str(e)}, 500)
