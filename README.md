# LampControl - Giao diện Giám sát Cảm biến & Điều khiển 4 Thiết bị (PyQt5)

Dự án mẫu Python + PyQt5 được thiết kế theo bản phác thảo gồm:
- **Thanh tiêu đề**: Logo vuông bên trái + Khung `TIÊU ĐỀ` bên phải.
- **3 hàng giám sát**: Icon vuông | Tên & giá trị hiện tại (**Nhiệt độ**, **Độ ẩm**, **Gas**) | Biểu đồ trục tọa độ X-Y thời gian thực kèm đường dự báo **ML / LSTM** nét đứt.
- **Điều khiển 4 thiết bị (ON / OFF)**: Đèn, Quạt, Máy bơm, Còi báo với icon đổi trạng thái trực quan.
- **Sẵn sàng mở rộng Data (API) & ML/LSTM**: tự chạy bằng dữ liệu mô phỏng và dự báo xu hướng khi chưa có server/model thật.

> Lưu ý: Cấu trúc thư mục này theo chuẩn dự án PyQt5 + Qt Designer thông dụng (do không truy cập trực tiếp được vào liên kết GitHub bạn cung cấp). Bạn có thể chỉnh sửa `gui.ui` bằng Qt Designer nếu muốn đổi bố cục chi tiết giống hoàn toàn repo gốc.

## Cấu trúc thư mục

```text
LampControl/
├── main.py              # Điểm khởi chạy, logic điều khiển 4 thiết bị, vẽ biểu đồ, QTimer & QThread
├── gui.ui               # File thiết kế giao diện Qt Designer (mở trực tiếp bằng Qt Designer)
├── gui.py               # Code UI PyQt5 tương ứng gui.ui + QSS theme hiện đại
├── config.py            # Cấu hình tiêu đề, URL API, chu kỳ lấy mẫu, ngưỡng cảnh báo, 4 thiết bị
├── data_api.py          # Module gọi REST API (tự fallback dữ liệu mô phỏng nếu API tắt/lỗi)
├── lstm_predictor.py    # Module ML/LSTM (nạp .keras/.h5/.pt nếu có, ngược lại dùng dự báo dự phòng)
├── resources.qrc        # File tài nguyên Qt cho thư mục images/
├── requirements.txt     # Danh sách thư viện Python cần cài
├── images/              # Bộ icon PNG tạo sẵn (logo, nhiệt độ, độ ẩm, gas, 4 thiết bị ON/OFF)
├── data/                # Tự động lưu file sensor_history.csv khi chạy ứng dụng
└── models/              # Nơi đặt file model LSTM đã huấn luyện
```

## Cài đặt & chạy

```bash
cd LampControl
pip install -r requirements.txt
python main.py
```

## Chỉnh sửa giao diện bằng Qt Designer

1. Mở `gui.ui` bằng Qt Designer.
2. Sau khi lưu, xuất lại file Python:
   ```bash
   pyuic5 -x gui.ui -o gui.py
   ```
   *(Lưu ý: sao lưu lại phần `STYLESHEET` trong `gui.py` nếu muốn giữ giao diện màu sắc.)*
3. Nếu biên dịch `resources.qrc` để dùng đường dẫn `:/images/...`:
   ```bash
   pyrcc5 resources.qrc -o resources_rc.py
   ```

## Tích hợp API thật

Mở `config.py` và sửa:
```python
USE_API = True
SENSOR_API_URL = "http://<dia-chi-server>/api/sensors"
DEVICE_CONTROL_URL = "http://<dia-chi-server>/api/devices"
```
Server cảm biến cần trả JSON dạng:
```json
{"temperature": 29.5, "humidity": 65.0, "gas": 180.0}
```
Khi bấm `ON`/`OFF`, ứng dụng sẽ gửi `POST` tới `DEVICE_CONTROL_URL` với body JSON:
```json
{"device_id": 1, "state": "ON"}
```

## Tích hợp mô hình LSTM thật

1. Huấn luyện mô hình nhận đầu vào shape `(batch, seq_len=10, features=3)` theo thứ tự `[temperature, humidity, gas]`.
2. Lưu file thành `models/lstm_model.keras` (hoặc `.h5` / `.pt`).
3. Cập nhật `LSTM_MODEL_PATH` trong `config.py` và thêm phần chuẩn hóa `scaler` trong `lstm_predictor.py`.
