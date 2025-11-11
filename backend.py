from flask import Flask, jsonify, request, render_template
import sqlite3
import paho.mqtt.client as mqtt
import json

app = Flask(__name__)

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


DB_NAME = "sensor.db"
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "/sensor/data"

# ------------------- DATABASE -------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS data_sensor (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            suhu REAL,
            humidity REAL,
            lux REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print("✅ Database initialized")

# ------------------- MQTT -------------------
def on_connect(client, userdata, flags, rc):
    print("✅ MQTT connected:", rc)
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())

        suhu = data.get("suhu")
        humidity = data.get("humidity")
        lux = data.get("lux")

        if suhu is None or humidity is None or lux is None:
            print("⚠️ Data tidak lengkap → diabaikan:", data)
            return

        conn = sqlite3.connect(DB_NAME)
        conn.execute(
            "INSERT INTO data_sensor (suhu, humidity, lux) VALUES (?, ?, ?)",
            (suhu, humidity, lux)
        )
        conn.commit()
        conn.close()

        print(f"💾 Saved: Suhu={suhu}, Humidity={humidity}, Lux={lux}")

    except Exception as e:
        print("❌ Error:", e)

# ------------------- API /data -------------------
@app.route('/data', methods=['GET'])
def get_data():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM data_sensor").fetchall()
    conn.close()

    if not rows:
        return jsonify({
            "status": 200,
            "message": "Belum ada data",
            "data": None
        })

    suhu = [r["suhu"] for r in rows if r["suhu"] is not None]
    hum = [r["humidity"] for r in rows if r["humidity"] is not None]
    lux = [r["lux"] for r in rows if r["lux"] is not None]

    if not suhu or not hum or not lux:
        return jsonify({
            "status": 200,
            "message": "Data tidak valid",
            "data": None
        })

    result = {
        "status": 200,
        "message": "success",
        "data": {
            "suhu": {
                "max": max(suhu),
                "min": min(suhu),
                "rata_rata": round(sum(suhu) / len(suhu), 2)
            },
            "humidity": {
                "max": max(hum),
                "min": min(hum),
                "rata_rata": round(sum(hum) / len(hum), 2)
            },
            "lux": {
                "max": max(lux),
                "min": min(lux),
                "rata_rata": round(sum(lux) / len(lux), 2)
            },
            "jumlah_data": len(rows)
        }
    }

    return jsonify(result)

# ------------------- MAIN -------------------
if __name__ == "__main__":
    init_db()

    mqtt_client = mqtt.Client()
    mqtt_client.on_connect = on_connect
    mqtt_client.on_message = on_message
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()

    print("🚀 Flask berjalan di http://127.0.0.1:5000")
    app.run(debug=True)
