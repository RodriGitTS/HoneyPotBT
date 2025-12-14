from database import get_connection

def guardar_conexion(ip, puerto, datos, timestamp):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO conexiones (ip, puerto, datos, timestamp)
        VALUES (?, ?, ?, ?)
    """, (ip, puerto, datos, timestamp))
    conn.commit()
    conn.close()

def obtener_conexiones():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM conexiones ORDER BY timestamp DESC")
    filas = cur.fetchall()
    conn.close()
    return [dict(f) for f in filas]
