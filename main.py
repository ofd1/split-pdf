from flask import Flask, request, send_file, jsonify
from PyPDF2 import PdfReader, PdfWriter
import io
import zipfile

app = Flask(__name__)

@app.route('/split-pdf', methods=['POST'])
def split_pdf():
    files = request.files.getlist('file')  # Pega TODOS os arquivos
    
    if not files:
        return jsonify({"error": "No files provided"}), 400
    
    # Criar um buffer para armazenar UM ÚNICO ZIP com TODOS os PDFs separados
    memory_file = io.BytesIO()
    
    with zipfile.ZipFile(memory_file, 'w') as zf:
        for file_obj in files:
            try:
                reader = PdfReader(file_obj)
                original_name = file_obj.filename.rsplit('.', 1)[0]
                
                # Para cada página do PDF atual
                for i in range(len(reader.pages)):
                    writer = PdfWriter()
                    writer.add_page(reader.pages[i])
                    
                    packet = io.BytesIO()
                    writer.write(packet)
                    packet.seek(0)
                    
                    # Nome do arquivo: original_name_p1.pdf, original_name_p2.pdf
                    page_filename = f"{original_name}_p{i+1}.pdf"
                    zf.writestr(page_filename, packet.read())
                    
            except Exception as e:
                print(f"Erro ao processar {file_obj.filename}: {e}")
                continue
    
    memory_file.seek(0)
    return send_file(
        memory_file, 
        mimetype='application/zip', 
        as_attachment=True, 
        download_name='all_split_pdfs.zip'
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)