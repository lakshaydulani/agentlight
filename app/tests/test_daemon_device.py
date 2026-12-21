import json
import threading
import urllib.error
import urllib.request

import pytest

from agentlight.config import Config
from agentlight.daemon import LightService, make_handler
from agentlight.device import LightDevice
from agentlight.states import Light
from http.server import ThreadingHTTPServer


class RecordingDevice:
    connected = True
    version = "test"

    def __init__(self):
        self.lights = []

    def set_light(self, light):
        self.lights.append(light)
        return True

    def close(self):
        pass


@pytest.fixture
def server():
    service = LightService(Config(port=0), RecordingDevice())
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(service))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield service, f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


def post(url, body, headers=None):
    req = urllib.request.Request(url, json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=2) as r:
        return json.loads(r.read())


def test_event_override_and_sync(server):
    service, base = server
    assert post(base + "/event", {"agent": "copilot", "status": "working"})["light"] == "yellow"
    assert post(base + "/event", {"agent": "cursor", "status": "failed"})["light"] == "red"
    service.sync_once()
    assert service.device.lights[-1] is Light.RED
    assert post(base + "/override", {"light": "green"})["light"] == "green"
    assert post(base + "/override", {"light": None})["light"] == "red"
    assert post(base + "/clear", {})["light"] == "off"


def test_rejects_browser_and_bad_input(server):
    _, base = server
    with pytest.raises(urllib.error.HTTPError) as e:
        post(base + "/event", {"agent": "x", "status": "working"}, {"Origin": "https://evil.example"})
    assert e.value.code == 403
    with pytest.raises(urllib.error.HTTPError) as e:
        post(base + "/event", {"agent": "x", "status": "bogus"})
    assert e.value.code == 400


class FakeSerial:
    """Emulates the firmware's line protocol."""

    def __init__(self, port):
        self.state = "O"
        self.out = []

    def reset_input_buffer(self):
        pass

    def write(self, data):
        cmd = data.decode().strip()[:1].upper()
        if cmd == "?":
            self.out.append(f"AGENTLIGHT 1.0.0 {self.state}\r\n".encode())
        elif cmd in "RYBGO":
            self.state = cmd
            self.out.append(f"OK {cmd}\r\n".encode())
        else:
            self.out.append(f"OK {self.state}\r\n".encode())

    def flush(self):
        pass

    def readline(self):
        return self.out.pop(0) if self.out else b""

    def close(self):
        pass


def test_device_handshake_and_commands():
    dev = LightDevice(port="COM99", serial_factory=FakeSerial, watchdog_s=90)
    assert dev.set_light(Light.BLINK)
    assert dev.version.startswith("AGENTLIGHT")
    assert dev._ser.state == "B"
