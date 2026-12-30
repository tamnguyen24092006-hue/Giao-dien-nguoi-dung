"""Module đọc dữ liệu cảm biến (nhiệt độ, độ ẩm, gas) và gửi lệnh điều khiển qua API.

Khi USE_API = False hoặc kết nối server lỗi, module tự động chuyển sang chế độ
mô phỏng dữ liệu thực tế để giao diện luôn chạy ổn định.
"""

from __future__ import annotations

import math
import random
from typing import Dict, Tuple

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None

import config


class SensorAPIClient:
    """Quản lý giao tiếp REST API và dữ liệu mô phỏng dự phòng."""

    def __init__(self) -> None:
        self._step = 0
        self._temp = 29.5
        self._hum = 66.0
        self._gas = 175.0

    def _simulate_reading(self, device_states: Dict[int, bool] | None = None) -> Dict[str, float]:
        """Sinh dữ liệu giả lập mượt mà (có phản ứng nhẹ khi bật/tắt thiết bị)."""
        self._step += 1
        states = device_states or {}

        # Quạt bật -> nhiệt độ giảm nhẹ; Máy bơm bật -> độ ẩm tăng nhẹ
        fan_on = states.get(2, False)
        pump_on = states.get(3, False)

        temp_drift = -0.35 if fan_on else 0.12
        hum_drift = 0.6 if pump_on else -0.1

        self._temp = max(20.0, min(42.0, self._temp + temp_drift + math.sin(self._step * 0.28) * 0.45 + random.uniform(-0.25, 0.25)))
        self._hum = max(25.0, min(92.0, self._hum + hum_drift + math.cos(self._step * 0.22) * 0.7 + random.uniform(-0.4, 0.4)))
        self._gas = max(80.0, min(600.0, self._gas + math.sin(self._step * 0.18) * 14.0 + random.uniform(-10.0, 12.0)))

        return {
            "temperature": round(self._temp, 1),
            "humidity": round(self._hum, 1),
            "gas": round(self._gas, 1),
        }

    def fetch_latest(self, device_states: Dict[int, bool] | None = None) -> Tuple[Dict[str, float], str]:
        """Lấy dữ liệu mới nhất từ API (hoặc fallback về mô phỏng)."""
        if config.USE_API and requests is not None:
            try:
                resp = requests.get(config.SENSOR_API_URL, timeout=config.API_TIMEOUT_SECONDS)
                resp.raise_for_status()
                payload = resp.json()
                data = {
                    "temperature": float(payload["temperature"]),
                    "humidity": float(payload["humidity"]),
                    "gas": float(payload["gas"]),
                }
                return data, "API (Trực tuyến)"
            except Exception as exc:
                return self._simulate_reading(device_states), f"Mô phỏng (API lỗi: {type(exc).__name__})"

        return self._simulate_reading(device_states), "Mô phỏng (Sẵn sàng kết nối API)"

    def send_device_command(self, device_id: int, is_on: bool) -> Tuple[bool, str]:
        """Gửi lệnh ON/OFF cho thiết bị 1..4."""
        state_text = "ON" if is_on else "OFF"
        if config.USE_API and requests is not None:
            try:
                resp = requests.post(
                    config.DEVICE_CONTROL_URL,
                    json={"device_id": device_id, "state": state_text},
                    timeout=config.API_TIMEOUT_SECONDS,
                )
                resp.raise_for_status()
                return True, f"API OK: Thiết bị {device_id} -> {state_text}"
            except Exception as exc:
                return False, f"API lỗi ({type(exc).__name__}) - đã cập nhật cục bộ TB {device_id}: {state_text}"

        return True, f"Mô phỏng: Thiết bị {device_id} -> {state_text}"
