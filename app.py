from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_mysqldb import MySQL
import pandas as pd
import os

app = Flask(__name__)
CORS(app)


# MySQL Configuration

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Macbride@1'  
app.config['MYSQL_DB'] = 'finance_app'

mysql = MySQL(app)

# Upload folder
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Render homepage
@app.route('/')
def index():
    return render_template('index.html')

# Upload Excel and store data

@app.route('/api/finances/upload/<int:user_id>/<int:year>', methods=['POST'])
def upload_finances(user_id, year):
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if not file.filename.endswith('.xlsx'):
        return jsonify({'error': 'Invalid file type'}), 400

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        df = pd.read_excel(file_path)
        if not {'Month', 'Amount'}.issubset(df.columns):
            return jsonify({'error': 'Excel must contain Month and Amount columns'}), 400

        cursor = mysql.connection.cursor()
        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO financial_records (user_id, year, month, amount)
                VALUES (%s, %s, %s, %s)
            """, (user_id, year, row['Month'], row['Amount']))
        mysql.connection.commit()
        cursor.close()

        return jsonify({'message': 'File uploaded and data stored successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Fetch financial records

@app.route('/api/finances/<int:user_id>/<int:year>', methods=['GET'])
def get_finances(user_id, year):
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT fr.month, fr.amount, u.name 
        FROM financial_records fr
        JOIN users u ON fr.user_id = u.user_id
        WHERE fr.user_id = %s AND fr.year = %s
        ORDER BY FIELD(fr.month,
            'January','February','March','April','May','June',
            'July','August','September','October','November','December')
    """, (user_id, year))
    records = cursor.fetchall()
    cursor.close()

    data = [{'month': r[0], 'amount': float(r[1])} for r in records]
    name = records[0][2] if records else ''
    return jsonify({'user': name, 'year': year, 'records': data})


if __name__ == '__main__':
    app.run(debug=True)
