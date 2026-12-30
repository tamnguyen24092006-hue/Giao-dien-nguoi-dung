"""Module dự báo chuỗi thời gian (ML / LSTM) cho 3 cảm biến.

Sinh viên thực hiện: Nguyễn Đặng Thanh Tâm | MSSV: 24119190

- Nếu phát hiện file mô hình thật tại `config.LSTM_MODEL_PATH` (TensorFlow/Keras hoặc PyTorch)
  và thư viện tương ứng đã cài đặt, module sẽ nạp model để dự báo.
- Nếu chưa có file model đã huấn luyện, module sử dụng thuật toán dự báo nhanh
  bằng hồi quy xu hướng tuyến tính + làm mượt (numpy) để biểu đồ luôn hiển thị
  đường dự báo (nét đứt) mượt mà.
"""

from __future__ import annotations

import os
from typing import Dict, List, Sequence, Tuple

import numpy as np

import config


class SensorPredictor:
    """Bộ dự báo đa kênh (temperature, humidity, gas)."""

    def __init__(self, model_path: str | None = None, seq_len: int = 10) -> None:
        self.model_path = model_path or config.LSTM_MODEL_PATH
        self.seq_len = seq_len
        self.model = None
        self.backend = "none"
        self._try_load_lstm()

    def _try_load_lstm(self) -> None:
        """Tự động kiểm tra và nạp model LSTM nếu file tồn tại."""
        if not os.path.exists(self.model_path):
            return

        ext = os.path.splitext(self.model_path)[1].lower()
        if ext in (".keras", ".h5"):
            try:
                from tensorflow.keras.models import load_model  # type: ignore
                self.model = load_model(self.model_path)
                self.backend = "keras_lstm"
            except Exception:
                self.model = None
        elif ext in (".pt", ".pth"):
            try:
                import torch  # type: ignore
                self.model = torch.load(self.model_path, map_location="cpu")
                self.model.eval()
                self.backend = "pytorch_lstm"
            except Exception:
                self.model = None

    @property
    def status_label(self) -> str:
        if self.backend == "keras_lstm":
            return "ML: Keras LSTM (Đang chạy)"
        if self.backend == "pytorch_lstm":
            return "ML: PyTorch LSTM (Đang chạy)"
        return "ML/LSTM: Dự báo xu hướng dự phòng (Chưa có file model)"

    def _fallback_forecast(
        self,
        series: Sequence[float],
        steps: int,
        vmin: float,
        vmax: float,
    ) -> List[float]:
        """Dự báo xu hướng tuyến tính giảm chấn khi chưa nạp LSTM model."""
        if len(series) < 2:
            val = float(series[-1]) if series else 0.0
            return [round(val, 1)] * steps

        window = np.asarray(series[-min(len(series), 10):], dtype=float)
        x = np.arange(len(window), dtype=float)
        slope, intercept = np.polyfit(x, window, 1)

        preds: List[float] = []
        last_val = float(window[-1])
        # Hệ số giảm chấn để tránh đường dự báo văng quá xa
        for k in range(1, steps + 1):
            damped_step = slope * (0.65 ** k)
            next_val = last_val + damped_step
            next_val = float(np.clip(next_val, vmin, vmax))
            preds.append(round(next_val, 1))
            last_val = next_val
        return preds

    def _predict_with_lstm(self, history: Dict[str, List[float]], steps: int) -> Dict[str, List[float]] | None:
        """Khung gọi suy luận LSTM thật (cần khớp scaler & input shape khi bạn huấn luyện).

        Giả sử model nhận input shape (1, seq_len, 3) gồm [temperature, humidity, gas].
        Hãy thay phần chuẩn hóa min-max/StandardScaler cho đúng với quá trình train của bạn.
        """
        if self.model is None:
            return None
        if min(len(history["temperature"]), len(history["humidity"]), len(history["gas"])) < self.seq_len:
            return None

        try:
            seq = np.column_stack([
                history["temperature"][-self.seq_len:],
                history["humidity"][-self.seq_len:],
                history["gas"][-self.seq_len:],
            ]).astype(np.float32)

            if self.backend == "keras_lstm":
                # TODO: Chuẩn hóa `seq` theo scaler lúc train nếu có
                x_in = np.expand_dims(seq, axis=0)  # (1, seq_len, 3)
                y_out = np.asarray(self.model.predict(x_in, verbose=0)).reshape(-1, 3)
                # Hỗ trợ model trả 1 bước hoặc nhiều bước
                out_temp, out_hum, out_gas = [], [], []
                for i in range(steps):
                    row = y_out[min(i, len(y_out) - 1)]
                    out_temp.append(round(float(row[0]), 1))
                    out_hum.append(round(float(row[1]), 1))
                    out_gas.append(round(float(row[2]), 1))
                return {"temperature": out_temp, "humidity": out_hum, "gas": out_gas}

            if self.backend == "pytorch_lstm":
                import torch  # type: ignore
                with torch.no_grad():
                    x_in = torch.tensor(seq, dtype=torch.float32).unsqueeze(0)
                    y_out = self.model(x_in).detach().cpu().numpy().reshape(-1, 3)
                out_temp, out_hum, out_gas = [], [], []
                for i in range(steps):
                    row = y_out[min(i, len(y_out) - 1)]
                    out_temp.append(round(float(row[0]), 1))
                    out_hum.append(round(float(row[1]), 1))
                    out_gas.append(round(float(row[2]), 1))
                return {"temperature": out_temp, "humidity": out_hum, "gas": out_gas}
        except Exception:
            return None

        return None

    def forecast(
        self,
        history: Dict[str, List[float]],
        steps: int | None = None,
    ) -> Tuple[Dict[str, List[float]], str]:
        """Trả về dự báo cho 3 đại lượng (temperature, humidity, gas)."""
        n_steps = steps or config.FORECAST_STEPS

        lstm_out = self._predict_with_lstm(history, n_steps)
        if lstm_out is not None:
            return lstm_out, self.status_label

        fallback = {
            "temperature": self._fallback_forecast(history["temperature"], n_steps, 15.0, 50.0),
            "humidity": self._fallback_forecast(history["humidity"], n_steps, 10.0, 100.0),
            "gas": self._fallback_forecast(history["gas"], n_steps, 0.0, 1000.0),
        }
        return fallback, self.status_label
