from flask import Flask, request, send_file, jsonify
from PyPDF2 import PdfReader, PdfWriter
import io
import zipfile

app = Flask(__name__)

@app.route('/split-pdf', methods=['POST'])
def split_pdf():
    if 'file' not in request.files:
        return "No file part", 400
    
    file = request.files['file']
    reader = PdfReader(file)
    
    # Criar um buffer para armazenar um arquivo ZIP com os PDFs separados
    memory_file = io.BytesIO()
    original_name = file.filename.rsplit('.', 1)[0]
    with zipfile.ZipFile(memory_file, 'w') as zf:
        for i in range(len(reader.pages)):
            writer = PdfWriter()
            writer.add_page(reader.pages[i])
            
            packet = io.BytesIO()
            writer.write(packet)
            packet.seek(0)
            
            zf.writestr(f"{original_name}_p{i+1}.pdf", packet.read())
    
    memory_file.seek(0)
    return send_file(memory_file, mimetype='application/zip', 
                     as_attachment=True, download_name='split_pdfs.zip')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)