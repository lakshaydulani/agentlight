"""USB serial driver for the AgentLight CH552G firmware."""
from __future__ import annotations

import logging
import threading
import time

from agentlight.states import Light

log = logging.getLogger(__name__)

HANDSHAKE = b"AGENTLIGHT"


def candidate_ports(vid: int, pid: int) -> list[str]:
    """COM ports whose USB VID/PID match the firmware (best first)."""
    from serial.tools import list_ports

    return [p.device for p in list_ports.comports() if p.vid == vid and p.pid == pid]


def all_ports() -> list[tuple[str, str]]:
    from serial.tools import list_ports

    return [(p.device, f"{p.description} [{p.hwid}]") for p in list_ports.comports()]


class LightDevice:
    """Thread-safe connection that reconnects automatically."""

    def __init__(self, port: str | None = None, vid: int = 0x1209, pid: int = 0xC550,
                 watchdog_s: int = 0, serial_factory=None):
        self._port = port
        self._vid = vid
        self._pid = pid
        self._watchdog_s = watchdog_s
        self._serial_factory = serial_factory
        self._ser = None
        self._lock = threading.Lock()
        self.version: str | None = None

    # -- connection ----------------------------------------------------
    def _open(self, port: str):
        if self._serial_factory:
            return self._serial_factory(port)
        import serial

        return serial.Serial(port, 115200, timeout=0.5, write_timeout=0.5)

    def _probe(self, ser) -> str | None:
        ser.reset_input_buffer()
        ser.write(b"?\n")
        ser.flush()
        deadline = time.monotonic() + 1.0
        while time.monotonic() < deadline:
            line = ser.readline().strip()
            if line.startswith(HANDSHAKE):
                return line.decode(errors="replace")
        return None

    def connect(self) -> bool:
        with self._lock:
            return self._connect_locked()

    def _connect_locked(self) -> bool:
        if self._ser is not None:
            return True
        ports = [self._port] if self._port else candidate_ports(self._vid, self._pid)
        for port in ports:
            try:
                ser = self._open(port)
                ident = self._probe(ser)
                if not ident:
                    ser.close()
                    continue
                self._ser = ser
                self.version = ident
                log.info("connected to %s on %s", ident, port)
                if self._watchdog_s:
                    self._send_locked(f"W{int(self._watchdog_s)}\n".encode())
                return True
            except Exception as exc:  # noqa: BLE001 - any serial error means "not this port"
                log.debug("port %s: %s", port, exc)
        return False

    def close(self) -> None:
        with self._lock:
            if self._ser is not None:
                try:
                    self._ser.close()
                finally:
                    self._ser = None

    @property
    def connected(self) -> bool:
        return self._ser is not None

    # -- commands ------------------------------------------------------
    def _send_locked(self, data: bytes) -> str:
        self._ser.write(data)
        self._ser.flush()
        return self._ser.readline().decode(errors="replace").strip()

    def send(self, data: bytes) -> str | None:
        with self._lock:
            for _ in range(2):
                if not self._connect_locked():
                    return None
                try:
                    return self._send_locked(data)
                except Exception as exc:  # noqa: BLE001
                    log.warning("serial error (%s); reconnecting", exc)
                    try:
                        self._ser.close()
                    except Exception:  # noqa: BLE001
                        pass
                    self._ser = None
            return None

    def set_light(self, light: Light) -> bool:
        reply = self.send(f"{light.value}\n".encode())
        return bool(reply and reply.startswith("OK"))

    def self_test(self) -> bool:
        reply = self.send(b"T\n")
        return bool(reply and reply.startswith("OK"))


class NullDevice:
    """Stand-in used with --dry-run: logs instead of driving hardware."""

    connected = True
    version = "dry-run"

    def connect(self) -> bool:
        return True

    def close(self) -> None:
        pass

    def set_light(self, light: Light) -> bool:
        log.info("[dry-run] light -> %s", light.name)
        return True

    def self_test(self) -> bool:
        log.info("[dry-run] self-test")
        return True
