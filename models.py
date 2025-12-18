# models.py
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

Base = declarative_base()

class Problem(Base):
    __tablename__ = 'problems'

    id = Column(String, primary_key=True)
    content_latex = Column(Text, nullable=False)
    solution_latex = Column(Text)
    difficulty = Column(String, default="medium")  # 可选值: "easy", "medium", "hard"
    is_hard = Column(Boolean, default=False)
    is_error_prone = Column(Boolean, default=False)
    knowledge_path = Column(String)  # 存为 "代数/函数/一次函数" 字符串
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    def __repr__(self):
        return f"<Problem {self.id}>"