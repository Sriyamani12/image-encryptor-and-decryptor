from flask import Flask, request, render_template, send_file
import os
from werkzeug.utils import secure_filename
import io

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Ensure upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def encrypt_image(image_data, key):
    """Simple XOR encryption for image bytes."""
    key_bytes = key.encode('utf-8')
    encrypted = bytearray()
    for i, byte in enumerate(image_data):
        encrypted.append(byte ^ key_bytes[i % len(key_bytes)])
    return bytes(encrypted)

def decrypt_image(encrypted_data, key):
    """Decrypt by XOR again."""
    return encrypt_image(encrypted_data, key)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part'
        file = request.files['file']
        if file.filename == '':
            return 'No selected file'
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Read image data
            with open(filepath, 'rb') as f:
                image_data = f.read()

            # Get key and action
            key = request.form.get('key', 'defaultkey')
            action = request.form.get('action', 'encrypt')

            if action == 'encrypt':
                processed_data = encrypt_image(image_data, key)
                processed_filename = 'encrypted_' + filename
            else:
                processed_data = decrypt_image(image_data, key)
                processed_filename = 'decrypted_' + filename

            # Save processed file
            processed_filepath = os.path.join(app.config['UPLOAD_FOLDER'], processed_filename)
            with open(processed_filepath, 'wb') as f:
                f.write(processed_data)

            # Return processed file
            return send_file(processed_filepath, as_attachment=True, download_name=processed_filename)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
