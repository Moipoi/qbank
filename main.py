# main.py
import sys
import os

# 确保 data 目录存在
os.makedirs("data", exist_ok=True)

from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow


def load_stylesheet(file_path):
    """从指定路径加载 QSS 样式表"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def main():
    app = QApplication(sys.argv)
    
    # 构建样式表路径（相对于 main.py）
    base_dir = os.path.dirname(os.path.abspath(__file__))
    qss_path = os.path.join(base_dir, 'assets', 'styles.qss')
    
    if os.path.exists(qss_path):
        app.setStyleSheet(load_stylesheet(qss_path))
    else:
        print(f"⚠️ 警告：未找到样式表文件 {qss_path}，将使用默认外观。")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()