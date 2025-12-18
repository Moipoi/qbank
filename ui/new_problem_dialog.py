# ui/new_problem_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QSpinBox, QCheckBox, QPushButton, QLineEdit, QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt
import uuid
from database import SessionLocal
from models import Problem


class NewProblemDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("新增题目")
        self.resize(600, 500)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 题目 LaTeX 输入
        layout.addWidget(QLabel("题目（LaTeX）："))
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText(r"例如：求函数 $f(x) = x^2$ 的最小值。")
        layout.addWidget(self.content_edit)

        # 解析 LaTeX 输入
        layout.addWidget(QLabel("解析（LaTeX，可选）："))
        self.solution_edit = QTextEdit()
        self.solution_edit.setPlaceholderText(r"例如：因为 $x^2 \geq 0$，所以最小值为 0。")
        layout.addWidget(self.solution_edit)

        # 难度选择
        difficulty_layout = QHBoxLayout()
        difficulty_layout.addWidget(QLabel("难度："))
        self.difficulty_combo = QComboBox()
        self.difficulty_combo.addItems(["简单", "中等", "困难"])
        self.difficulty_combo.setCurrentIndex(1)  # 默认中等
        difficulty_layout.addWidget(self.difficulty_combo)
        difficulty_layout.addStretch()
        layout.addLayout(difficulty_layout)

        # 标签复选框
        self.hard_check = QCheckBox("难题")
        self.error_prone_check = QCheckBox("易错题")
        layout.addWidget(self.hard_check)
        layout.addWidget(self.error_prone_check)

        # 知识点路径（MVP：预设选项 + 可手动输入）
        layout.addWidget(QLabel("知识点路径（格式：代数/函数/二次函数）："))
        self.knowledge_combo = QComboBox()
        # 预设常见路径（便于用户快速选择）
        preset_paths = [
            "代数/函数/一次函数",
            "代数/函数/二次函数",
            "代数/不等式/一元二次不等式",
            "三角函数/诱导公式",
            "三角函数/图像与性质",
            "数列/等差数列",
            "数列/等比数列",
            "解析几何/直线方程",
            "解析几何/圆的方程"
        ]
        self.knowledge_combo.setEditable(True)  # 允许手动输入
        self.knowledge_combo.addItems(preset_paths)
        layout.addWidget(self.knowledge_combo)

        # 按钮
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("保存")
        self.cancel_btn = QPushButton("取消")
        self.save_btn.clicked.connect(self.save_problem)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def save_problem(self):
        content = self.content_edit.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "输入错误", "题目内容不能为空！")
            return

        solution = self.solution_edit.toPlainText().strip()
        difficulty_text = self.difficulty_combo.currentText()
        text_to_value = {"简单": "easy", "中等": "medium", "困难": "hard"}
        difficulty = text_to_value[difficulty_text]
        is_hard = self.hard_check.isChecked()
        is_error_prone = self.error_prone_check.isChecked()
        knowledge_path = self.knowledge_combo.currentText().strip()

        if not knowledge_path:
            QMessageBox.warning(self, "输入错误", "请填写知识点路径！")
            return

        # 生成唯一 ID
        problem_id = str(uuid.uuid4())

        # 保存到数据库
        try:
            db = SessionLocal()
            new_problem = Problem(
                id=problem_id,
                content_latex=content,
                solution_latex=solution,
                difficulty=difficulty,
                is_hard=is_hard,
                is_error_prone=is_error_prone,
                knowledge_path=knowledge_path
            )
            db.add(new_problem)
            db.commit()
            db.close()
            QMessageBox.information(self, "成功", "题目已保存！")
            self.accept()  # 关闭对话框
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败：{str(e)}")