import sys
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon, QFont

from mainwindow import MainWindow

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Глобальный шрифт по руководству по стилю (Приложение 3)
    app.setFont(QFont("Times New Roman", 12))

    # Иконка приложения (требование Модуля 2)
    icon_path = os.path.join(BASE_DIR, "Icon.png")
    if os.path.isfile(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()