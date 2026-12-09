code = r'''import json
import threading
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template_string
import paho.mqtt.client as mqtt

BROKER_HOST = "192.168.232.253"
BROKER_PORT = 1883
TOPICS = ["arduino/thermo", "arduino/distance", "arduino/knob", "arduino/movement", "arduino/buttons"]

HTML_PAGE = """^<!doctype html^>^<html lang="en"^>^<head^>^<meta charset="utf-8"^>^<title^>Arduino MQTT Dashboard^</title^>^</head^>^<body^>^<h2^>Real-Time IoT Monitoring Dashboard^</h2^>^<div id="status"^>Connecting...^</div^>^<pre id="out"^>^</pre^>^<script^>async function refresh(^){const r=await fetch('/api/sensors'^);const d=await r.json(^);document.getElementById('status'^).textContent='Connected: '+d.connected+' | Broker: '+d.broker+':'+d.port+' | Note: '+(d.last_error||'OK'^);document.getElementById('out'^).textContent=JSON.stringify(d.sensors,null,2^);}refresh(^);setInterval(refresh,1500^);^</script^>^</body^>^</html^>"""

class SensorStore:
    def __init__(self, topics, broker=BROKER_HOST, port=BROKER_PORT):
        self.lock = threading.Lock()
        self.broker = broker
        self.port = port
        self.connected = False
        self.last_error = None
        self.sensors = {t: {"value": None, "raw": None, "updated_at": None} for t in topics}

    def set_connected(self, status, error=None):
        with self.lock:
            self.connected = bool(status)
            self.last_error = error

    def parse_payload(self, raw_bytes):
        text = raw_bytes.decode("utf-8", errors="replace").strip() if isinstance(raw_bytes, bytes) else str(raw_bytes).strip()
        if not text:
            raise ValueError("Empty payload")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text

    def update_from_mqtt(self, topic, raw_payload):
        if topic not in self.sensors:
            return False
        try:
            parsed = self.parse_payload(raw_payload)
        except Exception as exc:
            with self.lock:
                self.last_error = f"Malformed payload on {topic}: {exc}"
            return False
        now = datetime.now(timezone.utc).isoformat()
        with self.lock:
            self.sensors[topic] = {"value": parsed, "raw": raw_payload.decode("utf-8", errors="replace") if isinstance(raw_payload, bytes) else str(raw_payload), "updated_at": now}
        return True

    def snapshot(self):
        with self.lock:
            return {"connected": self.connected, "broker": self.broker, "port": self.port, "last_error": self.last_error, "sensors": {k: dict(v) for k, v in self.sensors.items()}}

store = SensorStore(TOPICS)

def create_app(sensor_store=store):
    app = Flask(__name__)
    @app.get("/"):
    def index():
        return render_template_string(HTML_PAGE)
    @app.get("/api/sensors"):
    def api_sensors():
        return jsonify(sensor_store.snapshot())
    return app

def start_mqtt_background(sensor_store=store, host=BROKER_HOST, port=BROKER_PORT, topics=TOPICS):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.reconnect_delay_set(min_delay=1, max_delay=10)
    def on_connect(c, userdata, flags, reason_code, properties=None):
        ok = (getattr(reason_code, "value", reason_code) == 0)
        sensor_store.set_connected(ok, None if ok else f"Connect reason: {reason_code}")
        if ok:
            for t in topics:
                c.subscribe(t)
    def on_disconnect(c, userdata, disconnect_flags, reason_code, properties=None):
        sensor_store.set_connected(False, f"Disconnected: {reason_code}")
    def on_message(c, userdata, msg):
        sensor_store.update_from_mqtt(msg.topic, msg.payload)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    try:
        client.connect(host, port, keepalive=60)
        client.loop_start()
    except Exception as exc:
        sensor_store.set_connected(False, f"Initial connect error: {exc}")
    return client

if __name__ == "__main__":
    start_mqtt_background()
    create_app().run(host="0.0.0.0", port=5000, debug=False)
'''
open("app.py", "w", encoding="utf-8").write(code.strip() + "\n")
print("Wrote app.py successfully")
