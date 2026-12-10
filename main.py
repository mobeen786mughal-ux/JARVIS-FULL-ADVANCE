# main.py
import sys
from PyQt5.QtWidgets import QApplication
from ui import JarvisUI

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = JarvisUI()
    window.show()
    sys.exit(app.exec_())
