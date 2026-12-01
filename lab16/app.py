import os
from flask import Flask, render_template, request, jsonify
import mysql.connector
from werkzeug.utils import secure_filename
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
allowed_extensions = {'png','jpg','jpeg','gif'}
db_config = {
    'host':'localhost',
    'user':'flaskuser',
    'password':'password123',
    'database':'image_app'
}
def get_db_connection():
    return mysql.connector.connect(**db_config)
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in allowed_extensions
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("select * from images order by uploaded_at desc")
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', images=images)
@app.route('/upload',methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error':'No file found'}), 400
    file =request.files['image']
    if file.filename=="":
        return jsonify({'error':'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO images(filename) VALUES (%s)', (filename,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'message':'Image uploaded successfully'})
    return jsonify({'error':'Invalid file type!'}), 400
@app.route('/delete/<int:id>', methods=['DELETE'])
def delete_images(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT filename FROM images WHERE id = %s', (id,))
        image = cursor.fetchone()
        if image is None:
            return jsonify({'error': 'Image not found'}), 404
        cursor.execute('DELETE FROM images WHERE id = %s', (id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image['filename'])
    if os.path.exists(filepath):
        os.remove(filepath)
    return jsonify({'message': 'Image deleted successfully'})
if __name__ =='__main__':
    app.run(debug=True)