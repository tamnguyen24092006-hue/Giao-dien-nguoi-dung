"""Điểm khởi chạy chính của ứng dụng PyQt5 Giám sát & Điều khiển 4 Thiết bị."""

from __future__ import annotations

import csv
import datetime
import os
import sys
from typing import Dict, List

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5 import QtCore, QtGui, QtWidgets

import config
from data_api import SensorAPIClient
from gui import Ui_MainWindow
from lstm_predictor import SensorPredictor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "images")


def load_pixmap(filename: str) -> QtGui.QPixmap:
    path = os.path.join(IMG_DIR, filename)
    if os.path.exists(path):
        return QtGui.QPixmap(path)
    return QtGui.QPixmap()


class SensorPlotCanvas(FigureCanvas):
    """Biểu đồ trục tọa độ X-Y có mũi tên theo phác thảo, vẽ giá trị thực + dự báo LSTM."""

    def __init__(self, label: str, unit: str, color: str, parent=None) -> None:
        self.fig = Figure(figsize=(5.6, 1.45), dpi=100, facecolor="#ffffff")
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)

        self.label = label
        self.unit = unit
        self.color = color
        self._style_axes()

    def _style_axes(self) -> None:
        ax = self.ax
        ax.set_facecolor("#f8fafc")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#0f172a")
        ax.spines["bottom"].set_color("#0f172a")
        ax.spines["left"].set_linewidth(1.4)
        ax.spines["bottom"].set_linewidth(1.4)
        ax.grid(True, linestyle="--", linewidth=0.5, color="#cbd5e1", alpha=0.8)
        ax.tick_params(axis="both", labelsize=8, colors="#334155")
        self.fig.subplots_adjust(left=0.09, right=0.96, top=0.86, bottom=0.22)

    def update_plot(self, values: List[float], forecast: List[float], timestamps: List[str]) -> None:
        ax = self.ax
        ax.clear()
        self._style_axes()

        n = len(values)
        if n == 0:
            self.draw_idle()
            return

        x_hist = list(range(n))
        ax.plot(x_hist, values, color=self.color, linewidth=2.0, marker="o", markersize=3.5, label=f"{self.label} thực tế")
        ax.fill_between(x_hist, values, min(values) - (max(values) - min(values) + 1) * 0.1, color=self.color, alpha=0.10)

        # Vẽ đường dự báo ML/LSTM (nét đứt nối tiếp từ điểm cuối cùng)
        if forecast:
            x_pred = [n - 1] + [n - 1 + i for i in range(1, len(forecast) + 1)]
            y_pred = [values[-1]] + list(forecast)
            ax.plot(x_pred, y_pred, color="#475569", linewidth=1.7, linestyle="--", marker="x", markersize=4, label="Dự báo LSTM")

        # Vẽ mũi tên trục X và trục Y giống hình phác thảo
        ax.plot(1.0, 0.0, ">", color="#0f172a", markersize=5, transform=ax.get_yaxis_transform(), clip_on=False)
        ax.plot(0.0, 1.0, "^", color="#0f172a", markersize=5, transform=ax.get_xaxis_transform(), clip_on=False)

        ax.set_ylabel(self.unit, fontsize=8, color="#334155", rotation=0, labelpad=14, loc="top")
        total_x = n + len(forecast) - 1
        ax.set_xlim(-0.3, max(total_x + 0.5, 5))

        all_y = list(values) + list(forecast)
        y_min, y_max = min(all_y), max(all_y)
        margin = max((y_max - y_min) * 0.25, 1.0)
        ax.set_ylim(y_min - margin, y_max + margin)

        # Hiển thị nhãn thời gian thưa cho gọn
        step = max(1, n // 6)
        tick_pos = list(range(0, n, step))
        tick_lbl = [timestamps[i] for i in tick_pos]
        ax.set_xticks(tick_pos)
        ax.set_xticklabels(tick_lbl, fontsize=7.5)

        ax.legend(loc="upper left", frameon=False, fontsize=7.5, ncol=2)
        self.draw_idle()


class FetchWorker(QtCore.QThread):
    """Worker thread đọc dữ liệu API để giao diện PyQt5 không bị đứng hình."""

    data_ready = QtCore.pyqtSignal(dict, str)

    def __init__(self, client: SensorAPIClient, device_states: Dict[int, bool]) -> None:
        super().__init__()
        self.client = client
        self.device_states = dict(device_states)

    def run(self) -> None:
        data, source = self.client.fetch_latest(self.device_states)
        self.data_ready.emit(data, source)


class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)

        self.titleLabel.setText(config.APP_TITLE)
        self.api_client = SensorAPIClient()
        self.predictor = SensorPredictor()
        self._worker: FetchWorker | None = None
        self._auto_running = True

        # Trạng thái ON/OFF của 4 thiết bị (mặc định OFF)
        self.device_states: Dict[int, bool] = {d["id"]: False for d in config.DEVICES}

        # Bộ nhớ lịch sử hiển thị trên 3 biểu đồ
        self.history: Dict[str, List[float]] = {"temperature": [], "humidity": [], "gas": []}
        self.timestamps: List[str] = []

        self._init_icons()
        self._init_charts()
        self._init_devices()
        self._init_history_csv()

        # Kết nối các nút chức năng cuối trang
        self.btnRefresh.clicked.connect(self.request_sensor_update)
        self.btnToggleAuto.clicked.connect(self.toggle_auto_update)

        # Bộ đếm thời gian cập nhật định kỳ
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(config.POLL_INTERVAL_MS)
        self.timer.timeout.connect(self.request_sensor_update)
        self.timer.start()

        # Nạp sẵn dữ liệu mẫu ban đầu ở chế độ mô phỏng; nếu dùng API thật thì gọi bất đồng bộ
        if not config.USE_API:
            for _ in range(8):
                data, src = self.api_client.fetch_latest(self.device_states)
                self._apply_sensor_data(data, src)
        else:
            self.request_sensor_update()

    def _init_icons(self) -> None:
        self.logoLabel.setPixmap(load_pixmap("logo.png"))
        self.tempIconLabel.setPixmap(load_pixmap("temp.png"))
        self.humIconLabel.setPixmap(load_pixmap("humidity.png"))
        self.gasIconLabel.setPixmap(load_pixmap("gas.png"))

    def _init_charts(self) -> None:
        self.temp_canvas = SensorPlotCanvas("Nhiệt độ", "°C", "#e11d48", self.tempChartContainer)
        self.tempChartLayout.addWidget(self.temp_canvas)

        self.hum_canvas = SensorPlotCanvas("Độ ẩm", "%", "#2563eb", self.humChartContainer)
        self.humChartLayout.addWidget(self.hum_canvas)

        self.gas_canvas = SensorPlotCanvas("Gas", "ppm", "#d97706", self.gasChartContainer)
        self.gasChartLayout.addWidget(self.gas_canvas)

    def _init_devices(self) -> None:
        for dev in config.DEVICES:
            dev_id = dev["id"]
            getattr(self, f"dev{dev_id}NameLabel").setText(dev["name"])
            btn_on = getattr(self, f"btn_dev{dev_id}_on")
            btn_off = getattr(self, f"btn_dev{dev_id}_off")
            btn_on.clicked.connect(lambda checked=False, i=dev_id: self.set_device_state(i, True))
            btn_off.clicked.connect(lambda checked=False, i=dev_id: self.set_device_state(i, False))
            self._refresh_device_ui(dev_id)

    def _init_history_csv(self) -> None:
        csv_path = os.path.join(BASE_DIR, config.HISTORY_CSV_PATH)
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        if not os.path.exists(csv_path):
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "temperature_c", "humidity_pct", "gas_ppm"])
        self._csv_path = csv_path

    def _append_csv(self, ts: str, data: Dict[str, float]) -> None:
        try:
            with open(self._csv_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([ts, data["temperature"], data["humidity"], data["gas"]])
        except OSError:
            pass

    def _repolish(self, widget: QtWidgets.QWidget) -> None:
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()

    def _refresh_device_ui(self, dev_id: int) -> None:
        is_on = self.device_states[dev_id]
        dev_cfg = next(d for d in config.DEVICES if d["id"] == dev_id)
        icon_file = dev_cfg["icon_on"] if is_on else dev_cfg["icon_off"]
        getattr(self, f"dev{dev_id}IconLabel").setPixmap(load_pixmap(icon_file))

        status_lbl = getattr(self, f"dev{dev_id}StatusLabel")
        if is_on:
            status_lbl.setText("Trạng thái: BẬT (ON)")
            status_lbl.setStyleSheet("font-size: 12px; color: #16a34a; font-weight: 700;")
        else:
            status_lbl.setText("Trạng thái: TẮT (OFF)")
            status_lbl.setStyleSheet("font-size: 12px; color: #64748b; font-weight: 600;")

        btn_on = getattr(self, f"btn_dev{dev_id}_on")
        btn_off = getattr(self, f"btn_dev{dev_id}_off")
        btn_on.setProperty("active", "true" if is_on else "false")
        btn_off.setProperty("active", "false" if is_on else "true")
        self._repolish(btn_on)
        self._repolish(btn_off)

    def set_device_state(self, dev_id: int, is_on: bool) -> None:
        self.device_states[dev_id] = is_on
        self._refresh_device_ui(dev_id)
        ok, msg = self.api_client.send_device_command(dev_id, is_on)
        self.statusbar.showMessage(msg, 4000)

    def toggle_auto_update(self) -> None:
        if self._auto_running:
            self.timer.stop()
            self._auto_running = False
            self.btnToggleAuto.setText("Tiếp tục")
            self.statusbar.showMessage("Đã tạm dừng tự động cập nhật.", 3000)
        else:
            self.timer.start()
            self._auto_running = True
            self.btnToggleAuto.setText("Tạm dừng")
            self.statusbar.showMessage("Đã tiếp tục tự động cập nhật.", 3000)

    def request_sensor_update(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        self._worker = FetchWorker(self.api_client, self.device_states)
        self._worker.data_ready.connect(self._apply_sensor_data)
        self._worker.start()

    def _apply_sensor_data(self, data: Dict[str, float], source: str) -> None:
        now_full = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        now_short = datetime.datetime.now().strftime("%H:%M:%S")

        self.timestamps.append(now_short)
        self.history["temperature"].append(data["temperature"])
        self.history["humidity"].append(data["humidity"])
        self.history["gas"].append(data["gas"])

        # Giữ độ dài buffer tối đa
        if len(self.timestamps) > config.MAX_POINTS:
            self.timestamps = self.timestamps[-config.MAX_POINTS:]
            for k in self.history:
                self.history[k] = self.history[k][-config.MAX_POINTS:]

        # Dự báo ML / LSTM
        forecast, ml_status = self.predictor.forecast(self.history, steps=config.FORECAST_STEPS)

        # Cập nhật chỉ số + cảnh báo màu nếu vượt ngưỡng
        t_val, h_val, g_val = data["temperature"], data["humidity"], data["gas"]
        self.tempValueLabel.setText(f"{t_val:.1f} °C")
        self.humValueLabel.setText(f"{h_val:.1f} %")
        self.gasValueLabel.setText(f"{g_val:.1f} ppm")

        self.tempValueLabel.setStyleSheet(
            f"font-size: 28px; font-weight: 800; color: {'#dc2626' if t_val >= config.TEMP_WARN_HIGH else '#e11d48'};"
        )
        self.humValueLabel.setStyleSheet(
            f"font-size: 28px; font-weight: 800; color: {'#b45309' if (h_val <= config.HUM_WARN_LOW or h_val >= config.HUM_WARN_HIGH) else '#2563eb'};"
        )
        self.gasValueLabel.setStyleSheet(
            f"font-size: 28px; font-weight: 800; color: {'#dc2626' if g_val >= config.GAS_WARN_HIGH else '#d97706'};"
        )

        self.tempPredLabel.setText(f"LSTM dự báo: {forecast['temperature'][0]:.1f} → {forecast['temperature'][-1]:.1f} °C")
        self.humPredLabel.setText(f"LSTM dự báo: {forecast['humidity'][0]:.1f} → {forecast['humidity'][-1]:.1f} %")
        self.gasPredLabel.setText(f"LSTM dự báo: {forecast['gas'][0]:.1f} → {forecast['gas'][-1]:.1f} ppm")

        # Vẽ lại 3 biểu đồ
        self.temp_canvas.update_plot(self.history["temperature"], forecast["temperature"], self.timestamps)
        self.hum_canvas.update_plot(self.history["humidity"], forecast["humidity"], self.timestamps)
        self.gas_canvas.update_plot(self.history["gas"], forecast["gas"], self.timestamps)

        # Cập nhật thanh trạng thái và log CSV
        self.apiStatusLabel.setText(f"Nguồn dữ liệu: {source}")
        self.mlStatusLabel.setText(ml_status)
        self._append_csv(now_full, data)


    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        self.timer.stop()
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(1500)
        event.accept()


def main() -> None:
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
