# ui.py - Photo wali UI, HTML nahi, Pure Python PyQt
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import Qt

class JarvisUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S - FULL ADVANCE")
        self.setGeometry(100, 100, 1200, 720)
        self.setStyleSheet("background-color: #010408; color: #00e5ff;")

        main = QVBoxLayout()

        # Top Title
        title = QLabel("J.A.R.V.I.S  -  FULL ADVANCE")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: white;")
        main.addWidget(title)

        # Middle - Core
        core = QLabel("◉\nARC REACTOR - STABLE\nOrange + Blue Ring Active")
        core.setAlignment(Qt.AlignCenter)
        core.setStyleSheet("font-size: 30px; color: #00e5ff; border: 3px solid #00e5ff; border-radius: 150px; padding: 40px;")
        main.addWidget(core)

        # Left + Right
        mid = QHBoxLayout()
        left = QLabel("🎤 VOICE: Listening... Sir\n👤 FACE SCAN: Sir Detected ✅\n⚡ POWER: 98%")
        left.setStyleSheet("font-size: 16px; border: 1px solid #00e5ff; padding: 15px;")
        right = QLabel("✋ HAND CONTROL: ON\n🛡️ SECURITY: Safe\n👁️ UNKNOWN: None")
        right.setStyleSheet("font-size: 16px; color: #ff8c00; border: 1px solid #ff8c00; padding: 15px;")
        mid.addWidget(left)
        mid.addWidget(right)
        main.addLayout(mid)

        # Bottom - Project + Guide
        bottom = QHBoxLayout()
        proj = QLabel("📁 PROJECT: MARK-45\nStatus: Folder Ban Gaya ✅\nNext: Design Shuru Karo Sir")
        proj.setStyleSheet("font-size: 15px; border: 1px solid #00e5ff; padding: 15px;")
        guide = QLabel("📖 GUIDE MODE\nBolo 'Drone banana hai'\nMain full details dunga - kya chahiye, kitne ka, kaise banega")
        guide.setStyleSheet("font-size: 15px; border: 1px solid #00e5ff; padding: 15px;")
        bottom.addWidget(proj)
        bottom.addWidget(guide)
        main.addLayout(bottom)

        self.setLayout(main)
