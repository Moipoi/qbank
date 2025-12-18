# ui/problem_detail.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QFrame, QMessageBox
)
from PyQt6.QtGui import QFont, QClipboard, QTextOption
from PyQt6.QtCore import Qt
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QApplication


class ProblemDetailWindow(QDialog):

    problem_deleted = pyqtSignal()  # 自定义信号

    def __init__(self, problem, parent=None):
        """
        :param problem: models.Problem 实例
        """
        super().__init__(parent)
        self.problem = problem
        self.setWindowTitle(f"题目详情 - ID: {problem.id[:8]}")
        self.resize(700, 600)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 元信息区域
        meta_frame = QFrame()
        meta_frame.setFrameShape(QFrame.Shape.StyledPanel)
        meta_layout = QVBoxLayout(meta_frame)

        # 知识点路径
        knowledge_label = QLabel(f"知识点路径：{self.problem.knowledge_path}")
        knowledge_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        # 难度与标签
        value_to_text = {"easy": "简单", "medium": "中等", "hard": "困难"}
        difficulty_text = f"难度：{value_to_text.get(self.problem.difficulty, '未知')}"
        tags = []
        if self.problem.is_hard:
            tags.append("难题")
        if self.problem.is_error_prone:
            tags.append("易错题")
        tags_text = "标签：" + (", ".join(tags) if tags else "无")

        meta_layout.addWidget(QLabel(f"创建时间：{self.problem.created_at.strftime('%Y-%m-%d %H:%M')}"))
        meta_layout.addWidget(QLabel(difficulty_text))
        meta_layout.addWidget(QLabel(tags_text))
        meta_layout.addWidget(knowledge_row := QLabel())
        knowledge_row.setText(knowledge_label.text())
        knowledge_row.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        layout.addWidget(meta_frame)

        # 题目内容（只读文本框）
        layout.addWidget(QLabel("题目（LaTeX 源码）："))
        self.content_edit = QTextEdit()
        self.content_edit.setPlainText(self.problem.content_latex)
        self.content_edit.setReadOnly(True)
        self.content_edit.setFont(QFont("Courier New", 10))
        self.content_edit.setWordWrapMode(QTextOption.WrapMode.NoWrap)
        layout.addWidget(self.content_edit)

        # 解析（只读文本框）
        layout.addWidget(QLabel("解析（LaTeX 源码）："))
        self.solution_edit = QTextEdit()
        self.solution_edit.setPlainText(self.problem.solution_latex or "")
        self.solution_edit.setReadOnly(True)
        self.solution_edit.setFont(QFont("Courier New", 10))
        self.solution_edit.setWordWrapMode(QTextOption.WrapMode.NoWrap)
        layout.addWidget(self.solution_edit)

        # 按钮区
        button_layout = QHBoxLayout()
        copy_content_btn = QPushButton("复制题目 LaTeX")
        copy_solution_btn = QPushButton("复制解析 LaTeX")
        close_btn = QPushButton("关闭")

        # --- 新增删除按钮 ---
        delete_btn = QPushButton("删除题目")
        delete_btn.setStyleSheet("background-color: #e74c3c; color: white;")  # 红色警示
        delete_btn.clicked.connect(self.delete_problem)

        copy_content_btn.clicked.connect(self.copy_content_latex)
        copy_solution_btn.clicked.connect(self.copy_solution_latex)
        close_btn.clicked.connect(self.accept)

        # --- 重新组织按钮顺序 ---
        button_layout.addWidget(copy_content_btn)
        button_layout.addWidget(copy_solution_btn)
        button_layout.addWidget(delete_btn)  # 放在中间或靠左均可
        button_layout.addStretch()
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def copy_content_latex(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.problem.content_latex)
        QMessageBox.information(self, "已复制", "题目 LaTeX 已复制到剪贴板！")

    def copy_solution_latex(self):
        if not self.problem.solution_latex:
            QMessageBox.warning(self, "提示", "解析为空，无法复制。")
            return
        clipboard = QApplication.clipboard()
        clipboard.setText(self.problem.solution_latex)
        QMessageBox.information(self, "已复制", "解析 LaTeX 已复制到剪贴板！")

    def delete_problem(self):
        # 显示题目前20字符作为预览
        preview = self.problem.content_latex.replace("$", "").replace("\n", " ")[:20] + "..."
        reply = QMessageBox.warning(
            self,
            "确认删除",
            f"确定要删除以下题目吗？\n\n「{preview}」\n\n⚠️ 此操作不可恢复！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            from database import SessionLocal
            db = SessionLocal()
            db.delete(self.problem)
            db.commit()
            db.close()
            QMessageBox.information(self, "成功", "题目已删除。")
            self.accept()  # 关闭窗口
            # 通知主窗口刷新列表
            if reply == QMessageBox.StandardButton.Yes:
            # ...（删除数据库）...
                self.accept()
                self.problem_deleted.emit()  # 发出信号