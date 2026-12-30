"""Cấu hình trung tâm cho ứng dụng Giám sát & Điều khiển 4 Thiết bị (PyQt5)."""

APP_TITLE = "HỆ THỐNG GIÁM SÁT CẢM BIẾN & ĐIỀU KHIỂN 4 THIẾT BỊ"

# Cấu hình nguồn dữ liệu (API)
# Đặt USE_API = True khi đã có server trả JSON theo định dạng:
# {"temperature": 29.5, "humidity": 65.0, "gas": 180.0}
USE_API = False
SENSOR_API_URL = "http://localhost:5000/api/sensors"
DEVICE_CONTROL_URL = "http://localhost:5000/api/devices"
API_TIMEOUT_SECONDS = 2.0

# Chu kỳ lấy mẫu và hiển thị biểu đồ
POLL_INTERVAL_MS = 2000
MAX_POINTS = 30          # Số điểm lịch sử tối đa trên mỗi biểu đồ
FORECAST_STEPS = 5       # Số bước dự báo ML / LSTM (đường nét đứt)

# Đường dẫn file log và model LSTM tùy chọn
HISTORY_CSV_PATH = "data/sensor_history.csv"
LSTM_MODEL_PATH = "models/lstm_model.keras"   # Hoặc .h5 / .pt nếu dùng PyTorch

# Ngưỡng cảnh báo để đổi màu chỉ số trên giao diện
TEMP_WARN_HIGH = 35.0    # °C
HUM_WARN_LOW = 30.0      # %
HUM_WARN_HIGH = 85.0     # %
GAS_WARN_HIGH = 400.0    # ppm

# Danh sách 4 thiết bị điều khiển ON / OFF
DEVICES = [
    {"id": 1, "name": "Thiết bị 1: Đèn",       "icon_on": "lamp_on.png",  "icon_off": "lamp_off.png"},
    {"id": 2, "name": "Thiết bị 2: Quạt",      "icon_on": "fan_on.png",   "icon_off": "fan_off.png"},
    {"id": 3, "name": "Thiết bị 3: Máy bơm",   "icon_on": "pump_on.png",  "icon_off": "pump_off.png"},
    {"id": 4, "name": "Thiết bị 4: Còi báo",   "icon_on": "alarm_on.png", "icon_off": "alarm_off.png"},
]
