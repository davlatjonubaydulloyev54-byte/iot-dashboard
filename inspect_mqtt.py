import paho.mqtt.client as mqtt

BROKER = "192.168.232.253"
PORT = 1883
TOPICS = ["arduino/thermo", "arduino/distance", "arduino/knob", "arduino/movement", "arduino/buttons"]

def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"Connected: {reason_code}")
    for topic in TOPICS:
        client.subscribe(topic)
        print(f"Subscribed: {topic}")

def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8", errors="replace")
    print(f"[{msg.topic}] {payload}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, keepalive=60)
client.loop_forever()
