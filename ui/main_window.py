from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTreeWidget, QTreeWidgetItem, QListWidget, QListWidgetItem,
    QPushButton, QLineEdit, QLabel, QMessageBox, QMenu, QMenuBar
)
from PyQt6.QtCore import Qt
import os
from database import SessionLocal
from models import Problem
from ui.new_problem_dialog import NewProblemDialog
from ui.problem_detail import ProblemDetailWindow

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("高中数学题库 (MVP)")
        self.resize(1000, 700)
        self.current_paper = []  # 存储试卷中的 problem.id 列表

        self.init_ui()
        self.load_knowledge_tree()
        self.load_filtered_problems()

        self.current_knowledge_path = None  # 初始为空，显示全部题目
        

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # 左侧：知识点树
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("知识点")
        self.tree.itemClicked.connect(self.on_tree_item_clicked)
        main_layout.addWidget(self.tree, 1)

        # 中部：搜索 + 题目列表
        middle_layout = QVBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索题目内容或知识点...")
        self.search_box.textChanged.connect(self.filter_problems)
        # 新增：清除筛选按钮
        self.clear_filter_btn = QPushButton("清除筛选")
        self.clear_filter_btn.setObjectName("clearFilterButton")
        self.clear_filter_btn.clicked.connect(self.clear_filters)
        self.problem_list = QListWidget()
        self.problem_list.itemDoubleClicked.connect(self.show_problem_detail)
        # 在 init_ui() 方法中，找到 self.problem_list 初始化后，添加：
        self.problem_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.problem_list.customContextMenuRequested.connect(self.show_problem_context_menu)
        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_box)
        search_layout.addWidget(self.clear_filter_btn)
        middle_layout.addLayout(search_layout)
        middle_layout.addWidget(self.problem_list)
        main_layout.addLayout(middle_layout, 2)

        # 右侧：试卷预览与操作
        right_layout = QVBoxLayout()
        right_layout.addWidget(QLabel("<b>当前试卷</b>"))
        self.paper_list = QListWidget()
        self.add_to_paper_btn = QPushButton("添加到试卷")
        self.add_to_paper_btn.clicked.connect(self.add_selected_to_paper)
        self.export_btn = QPushButton("导出为 .tex")
        self.export_btn.clicked.connect(self.export_paper)
        right_layout.addWidget(self.paper_list)
        right_layout.addWidget(self.add_to_paper_btn)
        right_layout.addWidget(self.export_btn)
        main_layout.addLayout(right_layout, 1)

        # 菜单栏
        menubar = self.menuBar()
        problem_menu = menubar.addMenu("题目")
        new_action = problem_menu.addAction("新增题目")
        new_action.triggered.connect(self.open_new_problem_dialog)

    def load_knowledge_tree(self):
        """MVP 阶段：加载预设静态知识点树"""
        algebra = QTreeWidgetItem(self.tree, ["代数"])
        functions = QTreeWidgetItem(algebra, ["函数"])
        QTreeWidgetItem(functions, ["一次函数"])
        QTreeWidgetItem(functions, ["二次函数"])
        QTreeWidgetItem(algebra, ["不等式"])

        trig = QTreeWidgetItem(self.tree, ["三角函数"])
        QTreeWidgetItem(trig, ["诱导公式"])
        QTreeWidgetItem(trig, ["图像与性质"])

        sequence = QTreeWidgetItem(self.tree, ["数列"])
        QTreeWidgetItem(sequence, ["等差数列"])
        QTreeWidgetItem(sequence, ["等比数列"])

        geo = QTreeWidgetItem(self.tree, ["解析几何"])
        QTreeWidgetItem(geo, ["直线方程"])
        QTreeWidgetItem(geo, ["圆的方程"])

        self.tree.expandAll()

    def on_tree_item_clicked(self, item, column):
        """点击知识点树节点时，筛选对应题目"""
        # 获取当前节点的完整路径（例如：代数 -> 函数 -> 一次函数）
        path = self.get_full_path(item)
        
        # 如果是根节点（无父节点），则显示全部
        if not path:
            self.filter_problems(self.search_box.text())  # 仅用搜索过滤
            return
        
        # 保存当前选中的知识点路径
        self.current_knowledge_path = path
        # 重新加载题目，但只显示匹配该路径的
        self.load_filtered_problems(path, self.search_box.text())

    def get_full_path(self, item):
        """递归获取从根到当前节点的完整路径"""
        path_parts = []
        current = item
        while current:
            path_parts.append(current.text(0))
            current = current.parent()
        return "/".join(reversed(path_parts))  # 反转后拼接成：代数/函数/一次函数

    def open_new_problem_dialog(self):
        dialog = NewProblemDialog(self)
        if dialog.exec():
            self.load_problems()  # 重新加载题目列表

    def load_filtered_problems(self, knowledge_path=None, keyword=""):
        """根据知识点路径和关键词加载题目"""
        db = SessionLocal()
        query = db.query(Problem)

        # 按知识点过滤（如果指定了路径）
        if knowledge_path:
            query = query.filter(Problem.knowledge_path.like(f"%{knowledge_path}%"))

        # 按关键词搜索（支持内容、解析、知识点）
        if keyword.strip():
            query = query.filter(
                (Problem.content_latex.ilike(f"%{keyword}%")) |
                (Problem.solution_latex.ilike(f"%{keyword}%")) |
                (Problem.knowledge_path.ilike(f"%{keyword}%"))
            )

        problems = query.all()
        db.close()

        # 清空并填充列表
        self.problem_list.clear()
        value_to_text = {"easy": "简单", "medium": "中等", "hard": "困难"}

        for prob in problems:
            difficulty_str = value_to_text.get(prob.difficulty, "?")
            content_preview = prob.content_latex.replace("$", "").replace("\n", " ")[:30] + "..."
            item_text = f"[{difficulty_str}] {content_preview}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, prob.id)
            self.problem_list.addItem(item)

    def filter_problems(self, keyword):
        """
        根据当前知识点路径（如果有）和搜索关键词（keyword）过滤题目列表。
        
        - 如果未选择知识点（current_knowledge_path 为 None），则只按关键词搜索全部题目；
        - 如果已选择知识点，则在该知识点下按关键词搜索。
        """
        # 获取当前知识点路径（可能为 None）
        knowledge_path = getattr(self, 'current_knowledge_path', None)
        
        # 调用统一的加载方法
        self.load_filtered_problems(knowledge_path=knowledge_path, keyword=keyword)

    def show_problem_detail(self, item):
        """双击题目显示详情"""
        problem_id = item.data(Qt.ItemDataRole.UserRole)
        db = SessionLocal()
        prob = db.query(Problem).filter(Problem.id == problem_id).first()
        db.close()
        if prob:
            detail_win = ProblemDetailWindow(prob, self)
            detail_win.problem_deleted.connect(self.load_filtered_problems)  # 连接信号
            detail_win.exec()

    def add_selected_to_paper(self):
        """将选中的题目添加到试卷"""
        current_item = self.problem_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "提示", "请先在题目列表中选择一道题！")
            return

        problem_id = current_item.data(Qt.ItemDataRole.UserRole)
        if problem_id in self.current_paper:
            QMessageBox.information(self, "提示", "该题目已在试卷中！")
            return

        # 获取题目摘要用于试卷列表显示
        db = SessionLocal()
        prob = db.query(Problem).filter(Problem.id == problem_id).first()
        db.close()

        if prob:
            self.current_paper.append(problem_id)
            difficulty_map = {"easy": "简单", "medium": "中等", "hard": "困难"}
            difficulty_str = difficulty_map.get(prob.difficulty, "?")
            preview = prob.content_latex.replace("$", "")[:25] + "..."
            paper_item = QListWidgetItem(f"[{difficulty_str}] {preview}")
            paper_item.setData(Qt.ItemDataRole.UserRole, problem_id)
            self.paper_list.addItem(paper_item)
            QMessageBox.information(self, "成功", "题目已添加到试卷！")

    def export_paper(self):
        """导出试卷为 LaTeX 源码（.tex 文件）"""
        if not self.current_paper:
            QMessageBox.warning(self, "提示", "试卷为空，请先添加题目！")
            return

        from jinja2 import Environment, FileSystemLoader

        db = SessionLocal()
        problems = db.query(Problem).filter(Problem.id.in_(self.current_paper)).all()
        db.close()

        # 确保模板目录存在
        template_dir = "templates"
        if not os.path.exists(template_dir):
            QMessageBox.critical(self, "错误", f"模板目录 '{template_dir}' 不存在！")
            return

        try:
            env = Environment(loader=FileSystemLoader(template_dir))
            template = env.get_template("exam.tex.j2")
            output = template.render(problems=problems)

            output_path = "paper.tex"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(output)

            QMessageBox.information(self, "成功", f"试卷已导出为 {os.path.abspath(output_path)}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"错误：{str(e)}")

    # 在 MainWindow 类中新增方法
    def show_problem_context_menu(self, position):
        item = self.problem_list.itemAt(position)
        if not item:
            return

        menu = QMenu(self)
        delete_action = menu.addAction("🗑️ 删除题目")
        
        action = menu.exec(self.problem_list.mapToGlobal(position))
        
        if action == delete_action:
            problem_id = item.data(Qt.ItemDataRole.UserRole)
            # 获取题目预览用于确认
            db = SessionLocal()
            prob = db.query(Problem).filter(Problem.id == problem_id).first()
            if prob:
                preview = prob.content_latex.replace("$", "")[:20] + "..."
                reply = QMessageBox.warning(
                    self,
                    "确认删除",
                    f"确定要删除以下题目吗？\n\n「{preview}」\n\n⚠️ 此操作不可恢复！",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.Yes:
                    db.delete(prob)
                    db.commit()
                    db.close()
                    self.load_problems()  # 刷新列表
                    # 同时从试卷中移除（如果存在）
                    if problem_id in self.current_paper:
                        self.current_paper.remove(problem_id)
                        self.paper_list.clear()
                        # 重新构建试卷列表（简单起见，直接重载）
                        for pid in self.current_paper:
                            p = SessionLocal().query(Problem).filter(Problem.id == pid).first()
                            if p:
                                d_map = {"easy": "简单", "medium": "中等", "hard": "困难"}
                                d_str = d_map.get(p.difficulty, "?")
                                txt = f"[{d_str}] {p.content_latex.replace('$', '')[:25]}..."
                                paper_item = QListWidgetItem(txt)
                                paper_item.setData(Qt.ItemDataRole.UserRole, pid)
                                self.paper_list.addItem(paper_item)
                    QMessageBox.information(self, "成功", "题目已删除。")
            else:
                db.close()
                QMessageBox.critical(self, "错误", "题目不存在。")

    def clear_filters(self):
        """清除所有筛选条件：重置知识点路径 + 清空搜索框"""
        self.current_knowledge_path = None
        self.search_box.clear()  # 触发 textChanged → 自动调用 filter_problems("")
        # 或者显式调用：
        # self.load_filtered_problems(None, "")