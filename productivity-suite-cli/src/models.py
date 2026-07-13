
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, 
    Float, ForeignKey, Table, JSON, Index
)
from sqlalchemy.orm import relationship, backref
from sqlalchemy.sql import func
from sqlalchemy_utils import URLType, EmailType
from datetime import datetime
from typing import List, Optional

from .database import Base
from .config import TASK_PRIORITIES, PROJECT_STATUSES

note_task_association = Table(
    'note_task_association',
    Base.metadata,
    Column('note_id', Integer, ForeignKey('notes.id', ondelete='CASCADE')),
    Column('task_id', Integer, ForeignKey('tasks.id', ondelete='CASCADE'))
)

note_project_association = Table(
    'note_project_association',
    Base.metadata,
    Column('note_id', Integer, ForeignKey('notes.id', ondelete='CASCADE')),
    Column('project_id', Integer, ForeignKey('projects.id', ondelete='CASCADE'))
)

class Note(Base):
    __tablename__ = 'notes'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)  
    tags = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_archived = Column(Boolean, default=False)
    
    tasks = relationship("Task", secondary=note_task_association, back_populates="notes")
    projects = relationship("Project", secondary=note_project_association, back_populates="notes")
    
    def __repr__(self):
        return f"<Note(id={self.id}, title='{self.title[:20]}...')>"

class Task(Base):
   
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    priority = Column(String(20), default="medium")
    due_date = Column(DateTime(timezone=True), nullable=True)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    project_id = Column(Integer, ForeignKey('projects.id', ondelete='SET NULL'), nullable=True)
    
    notes = relationship("Note", secondary=note_task_association, back_populates="tasks")
    project = relationship("Project", back_populates="tasks")
    
    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title[:20]}...', priority='{self.priority}')>"

class TimerSession(Base):
  
    __tablename__ = 'timer_sessions'
    
    id = Column(Integer, primary_key=True, index=True)
    session_type = Column(String(20), nullable=False)  
    duration_minutes = Column(Integer, nullable=False)  
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    ended_at = Column(DateTime(timezone=True), nullable=True)
    task_id = Column(Integer, ForeignKey('tasks.id', ondelete='SET NULL'), nullable=True)
    completed = Column(Boolean, default=False)
    
    task = relationship("Task", backref="timer_sessions")
    
    def __repr__(self):
        return f"<TimerSession(id={self.id}, type='{self.session_type}', duration={self.duration_minutes}m)>"

class Project(Base):
    
    __tablename__ = 'projects'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, unique=True)
    description = Column(Text, default="")
    status = Column(String(20), default="planning")
    start_date = Column(DateTime(timezone=True), server_default=func.now())
    end_date = Column(DateTime(timezone=True), nullable=True)
    progress = Column(Float, default=0.0)  # 0.0 to 100.0
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    color = Column(String(7), default="#3498db")  # Hex color code
    
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    notes = relationship("Note", secondary=note_project_association, back_populates="projects")
    
    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name[:20]}...', status='{self.status}')>"

Index('idx_task_completed', Task.completed)
Index('idx_task_due_date', Task.due_date)
Index('idx_note_created', Note.created_at)
Index('idx_timer_started', TimerSession.started_at)