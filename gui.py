"""Giao diện PyQt5 tương ứng 1-1 với file Qt Designer `gui.ui`.

Nếu bạn chỉnh sửa `gui.ui` bằng Qt Designer, có thể chạy:
    pyuic5 -x gui.ui -o gui.py
rồi dán lại phần `STYLESHEET` nếu muốn giữ giao diện hiện đại.
"""

from PyQt5 import QtCore, QtGui, QtWidgets

STYLESHEET = """
QMainWindow, QWidget#centralwidget {
    background-color: #f1f5f9;
    font-family: "Segoe UI", "DejaVu Sans", Arial, sans-serif;
    color: #0f172a;
}
QFrame#headerFrame {
    background-color: #0f172a;
    border-radius: 12px;
    padding: 8px;
}
QFrame#titleBoxFrame {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 6px;
}
QLabel#titleLabel {
    color: #f8fafc;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0.5px;
}
QFrame#studentInfoFrame {
    background-color: #1e293b;
    border: 1px solid #38bdf8;
    border-radius: 10px;
    padding: 6px 12px;
}
QLabel#studentNameLabel {
    color: #f8fafc;
    font-size: 13px;
    font-weight: 700;
}
QLabel#studentIdLabel {
    color: #38bdf8;
    font-size: 12px;
    font-weight: 600;
}
QLabel#subtitleLabel {
    color: #94a3b8;
    font-size: 12px;
}
QFrame#tempRowFrame, QFrame#humRowFrame, QFrame#gasRowFrame {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    padding: 6px 10px;
}
QLabel#tempTitleLabel, QLabel#humTitleLabel, QLabel#gasTitleLabel {
    font-size: 16px;
    font-weight: 700;
    color: #1e293b;
}
QLabel#tempValueLabel {
    font-size: 28px;
    font-weight: 800;
    color: #e11d48;
}
QLabel#humValueLabel {
    font-size: 28px;
    font-weight: 800;
    color: #2563eb;
}
QLabel#gasValueLabel {
    font-size: 28px;
    font-weight: 800;
    color: #d97706;
}
QLabel#tempPredLabel, QLabel#humPredLabel, QLabel#gasPredLabel {
    font-size: 12px;
    color: #475569;
    font-weight: 600;
}
QGroupBox#controlGroupBox {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    margin-top: 10px;
    padding: 10px 8px 8px 8px;
    font-size: 13px;
    font-weight: 700;
    color: #0f172a;
}
QGroupBox#controlGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 6px;
    background-color: #f1f5f9;
    border-radius: 4px;
}
QFrame#deviceCard1, QFrame#deviceCard2, QFrame#deviceCard3, QFrame#deviceCard4 {
    background-color: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 6px;
}
QPushButton {
    background-color: #e2e8f0;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 10px;
    font-weight: 700;
    font-size: 12px;
}
QPushButton:hover {
    background-color: #cbd5e1;
}
QPushButton[role="on"][active="true"] {
    background-color: #16a34a;
    color: #ffffff;
    border: 1px solid #15803d;
}
QPushButton[role="off"][active="true"] {
    background-color: #dc2626;
    color: #ffffff;
    border: 1px solid #b91c1c;
}
QFrame#footerFrame {
    background-color: #e2e8f0;
    border-radius: 8px;
    padding: 4px 10px;
}
QLabel#apiStatusLabel, QLabel#mlStatusLabel {
    font-size: 12px;
    color: #334155;
    font-weight: 600;
}
"""


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1180, 780)
        MainWindow.setMinimumSize(QtCore.QSize(980, 680))
        MainWindow.setStyleSheet(STYLESHEET)

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.mainLayout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.mainLayout.setContentsMargins(16, 14, 16, 10)
        self.mainLayout.setSpacing(10)

        # ---- Header (Logo vuông + Thanh TIÊU ĐỀ) ----
        self.headerFrame = QtWidgets.QFrame(self.centralwidget)
        self.headerFrame.setObjectName("headerFrame")
        self.headerLayout = QtWidgets.QHBoxLayout(self.headerFrame)
        self.headerLayout.setSpacing(14)

        self.logoLabel = QtWidgets.QLabel(self.headerFrame)
        self.logoLabel.setObjectName("logoLabel")
        self.logoLabel.setMinimumSize(QtCore.QSize(72, 72))
        self.logoLabel.setMaximumSize(QtCore.QSize(72, 72))
        self.logoLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.logoLabel.setScaledContents(True)
        self.headerLayout.addWidget(self.logoLabel)

        self.titleBoxFrame = QtWidgets.QFrame(self.headerFrame)
        self.titleBoxFrame.setObjectName("titleBoxFrame")
        self.titleBoxLayout = QtWidgets.QVBoxLayout(self.titleBoxFrame)
        self.titleLabel = QtWidgets.QLabel(self.titleBoxFrame)
        self.titleLabel.setObjectName("titleLabel")
        self.titleLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.titleLabel.setWordWrap(True)
        self.subtitleLabel = QtWidgets.QLabel(self.titleBoxFrame)
        self.subtitleLabel.setObjectName("subtitleLabel")
        self.subtitleLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.subtitleLabel.setWordWrap(True)
        self.titleBoxLayout.addWidget(self.titleLabel)
        self.titleBoxLayout.addWidget(self.subtitleLabel)
        self.headerLayout.addWidget(self.titleBoxFrame, 1)

        # ---- Thông tin sinh viên (Góc trên bên phải) ----
        self.studentInfoFrame = QtWidgets.QFrame(self.headerFrame)
        self.studentInfoFrame.setObjectName("studentInfoFrame")
        self.studentInfoFrame.setMinimumSize(QtCore.QSize(220, 0))
        self.studentInfoFrame.setMaximumSize(QtCore.QSize(270, 16777215))
        self.studentInfoLayout = QtWidgets.QVBoxLayout(self.studentInfoFrame)
        self.studentInfoLayout.setContentsMargins(6, 4, 6, 4)
        self.studentInfoLayout.setSpacing(2)

        self.studentNameLabel = QtWidgets.QLabel(self.studentInfoFrame)
        self.studentNameLabel.setObjectName("studentNameLabel")
        self.studentNameLabel.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)

        self.studentIdLabel = QtWidgets.QLabel(self.studentInfoFrame)
        self.studentIdLabel.setObjectName("studentIdLabel")
        self.studentIdLabel.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)

        self.studentInfoLayout.addStretch(1)
        self.studentInfoLayout.addWidget(self.studentNameLabel)
        self.studentInfoLayout.addWidget(self.studentIdLabel)
        self.studentInfoLayout.addStretch(1)
        self.headerLayout.addWidget(self.studentInfoFrame)

        self.mainLayout.addWidget(self.headerFrame)

        # ---- 3 Hàng cảm biến giống phác thảo: Icon vuông | Tên & giá trị | Biểu đồ X-Y ----
        self._build_sensor_row("temp", "Nhiệt độ", "°C")
        self._build_sensor_row("hum", "Độ ẩm", "%")
        self._build_sensor_row("gas", "Gas", "ppm")

        # ---- Khu vực điều khiển ON / OFF 4 thiết bị ----
        self.controlGroupBox = QtWidgets.QGroupBox(self.centralwidget)
        self.controlGroupBox.setObjectName("controlGroupBox")
        self.devicesLayout = QtWidgets.QHBoxLayout(self.controlGroupBox)
        self.devicesLayout.setSpacing(12)

        default_names = [
            "Thiết bị 1: Đèn",
            "Thiết bị 2: Quạt",
            "Thiết bị 3: Máy bơm",
            "Thiết bị 4: Còi báo",
        ]
        for idx, name in enumerate(default_names, start=1):
            self._build_device_card(idx, name)

        self.mainLayout.addWidget(self.controlGroupBox)

        # ---- Thanh trạng thái API / ML / Điều khiển cập nhật ----
        self.footerFrame = QtWidgets.QFrame(self.centralwidget)
        self.footerFrame.setObjectName("footerFrame")
        self.footerLayout = QtWidgets.QHBoxLayout(self.footerFrame)
        self.footerLayout.setContentsMargins(10, 4, 10, 4)

        self.apiStatusLabel = QtWidgets.QLabel(self.footerFrame)
        self.apiStatusLabel.setObjectName("apiStatusLabel")
        self.mlStatusLabel = QtWidgets.QLabel(self.footerFrame)
        self.mlStatusLabel.setObjectName("mlStatusLabel")

        self.btnRefresh = QtWidgets.QPushButton("Cập nhật ngay", self.footerFrame)
        self.btnRefresh.setObjectName("btnRefresh")
        self.btnToggleAuto = QtWidgets.QPushButton("Tạm dừng", self.footerFrame)
        self.btnToggleAuto.setObjectName("btnToggleAuto")

        self.footerLayout.addWidget(self.apiStatusLabel, 2)
        self.footerLayout.addWidget(self.mlStatusLabel, 2)
        self.footerLayout.addStretch(1)
        self.footerLayout.addWidget(self.btnRefresh)
        self.footerLayout.addWidget(self.btnToggleAuto)
        self.mainLayout.addWidget(self.footerFrame)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def _build_sensor_row(self, prefix: str, title: str, unit: str):
        frame = QtWidgets.QFrame(self.centralwidget)
        frame.setObjectName(f"{prefix}RowFrame")
        layout = QtWidgets.QHBoxLayout(frame)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(14)

        icon_label = QtWidgets.QLabel(frame)
        icon_label.setObjectName(f"{prefix}IconLabel")
        icon_label.setMinimumSize(QtCore.QSize(84, 84))
        icon_label.setMaximumSize(QtCore.QSize(84, 84))
        icon_label.setAlignment(QtCore.Qt.AlignCenter)
        icon_label.setScaledContents(True)

        info_widget = QtWidgets.QWidget(frame)
        info_widget.setMinimumWidth(195)
        info_widget.setMaximumWidth(220)
        info_layout = QtWidgets.QVBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 4, 0, 4)
        info_layout.setSpacing(2)

        title_label = QtWidgets.QLabel(title, info_widget)
        title_label.setObjectName(f"{prefix}TitleLabel")
        val_label = QtWidgets.QLabel(f"-- {unit}", info_widget)
        val_label.setObjectName(f"{prefix}ValueLabel")
        pred_label = QtWidgets.QLabel(f"LSTM dự báo: -- {unit}", info_widget)
        pred_label.setObjectName(f"{prefix}PredLabel")

        info_layout.addStretch(1)
        info_layout.addWidget(title_label)
        info_layout.addWidget(val_label)
        info_layout.addWidget(pred_label)
        info_layout.addStretch(1)

        chart_container = QtWidgets.QWidget(frame)
        chart_container.setObjectName(f"{prefix}ChartContainer")
        chart_container.setMinimumSize(QtCore.QSize(420, 128))
        chart_layout = QtWidgets.QVBoxLayout(chart_container)
        chart_layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(icon_label)
        layout.addWidget(info_widget)
        layout.addWidget(chart_container, 1)

        self.mainLayout.addWidget(frame, 1)

        setattr(self, f"{prefix}RowFrame", frame)
        setattr(self, f"{prefix}IconLabel", icon_label)
        setattr(self, f"{prefix}TitleLabel", title_label)
        setattr(self, f"{prefix}ValueLabel", val_label)
        setattr(self, f"{prefix}PredLabel", pred_label)
        setattr(self, f"{prefix}ChartContainer", chart_container)
        setattr(self, f"{prefix}ChartLayout", chart_layout)

    def _build_device_card(self, dev_id: int, name: str):
        card = QtWidgets.QFrame(self.controlGroupBox)
        card.setObjectName(f"deviceCard{dev_id}")
        card_layout = QtWidgets.QHBoxLayout(card)
        card_layout.setContentsMargins(8, 8, 8, 8)
        card_layout.setSpacing(10)

        icon_label = QtWidgets.QLabel(card)
        icon_label.setObjectName(f"dev{dev_id}IconLabel")
        icon_label.setMinimumSize(QtCore.QSize(56, 56))
        icon_label.setMaximumSize(QtCore.QSize(56, 56))
        icon_label.setAlignment(QtCore.Qt.AlignCenter)
        icon_label.setScaledContents(True)

        info_layout = QtWidgets.QVBoxLayout()
        info_layout.setSpacing(4)
        name_label = QtWidgets.QLabel(name, card)
        name_label.setObjectName(f"dev{dev_id}NameLabel")
        name_label.setStyleSheet("font-weight: 700; font-size: 13px; color: #0f172a;")

        status_label = QtWidgets.QLabel("Trạng thái: TẮT", card)
        status_label.setObjectName(f"dev{dev_id}StatusLabel")
        status_label.setStyleSheet("font-size: 12px; color: #64748b; font-weight: 600;")

        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(6)
        btn_on = QtWidgets.QPushButton("ON", card)
        btn_on.setObjectName(f"btn_dev{dev_id}_on")
        btn_on.setProperty("role", "on")
        btn_on.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

        btn_off = QtWidgets.QPushButton("OFF", card)
        btn_off.setObjectName(f"btn_dev{dev_id}_off")
        btn_off.setProperty("role", "off")
        btn_off.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

        btn_layout.addWidget(btn_on)
        btn_layout.addWidget(btn_off)

        info_layout.addWidget(name_label)
        info_layout.addWidget(status_label)
        info_layout.addLayout(btn_layout)

        card_layout.addWidget(icon_label)
        card_layout.addLayout(info_layout, 1)
        self.devicesLayout.addWidget(card, 1)

        setattr(self, f"deviceCard{dev_id}", card)
        setattr(self, f"dev{dev_id}IconLabel", icon_label)
        setattr(self, f"dev{dev_id}NameLabel", name_label)
        setattr(self, f"dev{dev_id}StatusLabel", status_label)
        setattr(self, f"btn_dev{dev_id}_on", btn_on)
        setattr(self, f"btn_dev{dev_id}_off", btn_off)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "Hệ thống Giám sát Cảm biến & Điều khiển 4 Thiết bị (PyQt5)"))
        self.titleLabel.setText(_translate("MainWindow", "HỆ THỐNG GIÁM SÁT CẢM BIẾN & ĐIỀU KHIỂN 4 THIẾT BỊ"))
        self.subtitleLabel.setText(_translate("MainWindow", "Dữ liệu (API / Mô phỏng)  •  Dự báo ML / LSTM  •  Điều khiển ON / OFF thời gian thực"))
        self.studentNameLabel.setText(_translate("MainWindow", "Nguyễn Đặng Thanh Tâm"))
        self.studentIdLabel.setText(_translate("MainWindow", "MSSV: 24119190"))
        self.controlGroupBox.setTitle(_translate("MainWindow", "ĐIỀU KHIỂN 4 THIẾT BỊ (ON / OFF)"))
