import json
from app import SensorStore, create_app

TOPICS = ["arduino/thermo", "arduino/distance", "arduino/knob", "arduino/movement", "arduino/buttons"]

def test_valid_json_and_plain_payload_storage():
    store = SensorStore(TOPICS)
    assert store.update_from_mqtt("arduino/thermo", b'{"temp_c": 24.5}') is True
    assert store.update_from_mqtt("arduino/buttons", b"PRESSED") is True
    snap = store.snapshot()
    assert snap["sensors"]["arduino/thermo"]["value"] == {"temp_c": 24.5}
    assert snap["sensors"]["arduino/buttons"]["value"] == "PRESSED"
    assert snap["sensors"]["arduino/thermo"]["updated_at"] is not None

def test_malformed_or_empty_payload_rejected():
    store = SensorStore(TOPICS)
    assert store.update_from_mqtt("arduino/distance", b"   ") is False
    snap = store.snapshot()
    assert snap["sensors"]["arduino/distance"]["value"] is None
    assert snap["last_error"] is not None

def test_unsupported_topic_ignored():
    store = SensorStore(TOPICS)
    assert store.update_from_mqtt("arduino/unknown", b"123") is False
    assert "arduino/unknown" not in store.snapshot()["sensors"]

def test_flask_index_and_json_api():
    store = SensorStore(TOPICS)
    store.set_connected(True)
    store.update_from_mqtt("arduino/knob", json.dumps({"position": 512}).encode("utf-8"))
    client = create_app(store).test_client()
    assert client.get("/").status_code == 200
    res_api = client.get("/api/sensors")
    assert res_api.status_code == 200
    body = res_api.get_json()
    assert body["connected"] is True
    assert body["sensors"]["arduino/knob"]["value"] == {"position": 512}
