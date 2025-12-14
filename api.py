from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)

def get_conexiones():
    conn = sqlite3.connect("conexiones.db")
    cursor = conn.cursor()
    cursor.execute("SELECT ip, puerto, datos, timestamp FROM conexiones ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

@app.get("/conexiones")
def conexiones():
    data = get_conexiones()
    return jsonify([
        {
            "ip": row[0],
            "puerto": row[1],
            "datos": row[2],
            "timestamp": row[3]
        } for row in data
    ])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=2000)
