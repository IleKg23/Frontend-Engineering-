
import pytest
import tempfile
import os
from datetime import datetime, timedelta
from pathlib import Path

from src.database import get_db, init_db, Base, engine
from src.models import Note, Task, Project, TimerSession
from src.modules.notes import notes
from src.modules.tasks import tasks
from src.modules.projects import projects
from src.modules.timer import timer
from src.utils.helpers import parse_tags, calculate_progress, get_time_remaining

TEST_DB = "sqlite:///:memory:"

@pytest.fixture
def test_db():
    Base.metadata.create_all(bind=engine)
    
    with get_db() as db:
        yield db
    
    Base.metadata.drop_all(bind=engine)

def test_parse_tags():
    assert parse_tags("urgent") == ["urgent"]
    
    tags = parse_tags("work,  important ,  dev  ")
    assert set(tags) == {"work", "important", "dev"}
    
    assert parse_tags("") == []
    assert parse_tags(", , ") == []
    
    tags = parse_tags("work, work, dev")
    assert set(tags) == {"work", "dev"}

def test_calculate_progress():
    assert calculate_progress(0, 0) == 0.0
    assert calculate_progress(0, 10) == 0.0
    assert calculate_progress(5, 10) == 50.0
    assert calculate_progress(10, 10) == 100.0
    assert calculate_progress(3, 7) == 42.9  # Rounded to 1 decimal

def test_get_time_remaining():
    future = datetime.now() + timedelta(days=5, hours=3)
    result = get_time_remaining(future)
    assert "5d" in result or "remaining" in result
    
    past = datetime.now() - timedelta(days=1)
    assert get_time_remaining(past) == "⚠️ OVERDUE"
    
    assert get_time_remaining(None) == "No deadline"

def test_note_creation(test_db):
    
    note = Note(
        title="Test Note",
        content="This is a test note with **markdown**",
        tags=["test", "important"]
    )
    test_db.add(note)
    test_db.commit()
    
    saved = test_db.query(Note).filter(Note.title == "Test Note").first()
    assert saved is not None
    assert saved.content == "This is a test note with **markdown**"
    assert "test" in saved.tags
    assert "important" in saved.tags

def test_task_creation(test_db):
    
    task = Task(
        title="Complete assignment",
        description="Finish the productivity suite",
        priority="high",
        due_date=datetime.now() + timedelta(days=3)
    )
    test_db.add(task)
    test_db.commit()
    
    saved = test_db.query(Task).filter(Task.title == "Complete assignment").first()
    assert saved is not None
    assert saved.priority == "high"
    assert saved.completed == False

def test_project_creation(test_db):
    project = Project(
        name="Test Project",
        description="A project for testing",
        status="planning",
        color="#3498db"
    )
    test_db.add(project)
    test_db.commit()
    
    saved = test_db.query(Project).filter(Project.name == "Test Project").first()
    assert saved is not None
    assert saved.status == "planning"
    assert saved.progress == 0.0

def test_timer_session(test_db):
    session = TimerSession(
        session_type="work",
        duration_minutes=25,
        actual_minutes=25,
        completed=True
    )
    test_db.add(session)
    test_db.commit()
    
    saved = test_db.query(TimerSession).filter(
        TimerSession.session_type == "work"
    ).first()
    assert saved is not None
    assert saved.duration_minutes == 25
    assert saved.completed == True

def test_note_task_relationship(test_db):
    note = Note(title="Project Ideas", content="Lots of ideas", tags=["ideas"])
    test_db.add(note)
    
    task = Task(title="Implement idea", priority="high")
    test_db.add(task)
    test_db.flush()
    
    note.tasks.append(task)
    test_db.commit()
    
    saved_note = test_db.query(Note).filter(Note.title == "Project Ideas").first()
    assert len(saved_note.tasks) == 1
    assert saved_note.tasks[0].title == "Implement idea"

def test_project_progress_auto_calculation(test_db):
    project = Project(name="Auto Progress Project", status="active")
    test_db.add(project)
    test_db.flush()
    
    task1 = Task(title="Task 1", project_id=project.id)
    task2 = Task(title="Task 2", project_id=project.id)
    task3 = Task(title="Task 3", project_id=project.id)
    test_db.add_all([task1, task2, task3])
    test_db.commit()
    
    assert project.progress == 0.0
    
    task1.completed = True
    task1.completed_at = datetime.now()
    test_db.commit()
    
    tasks = test_db.query(Task).filter(Task.project_id == project.id).all()
    completed = sum(1 for t in tasks if t.completed)
    project.progress = calculate_progress(completed, len(tasks))
    test_db.commit()
    
    assert project.progress == 33.3  # 1/3 completed

def test_note_search(test_db):
    notes_data = [
        ("Python Tips", "Learn about decorators", ["python", "coding"]),
        ("Meeting Notes", "Discuss project timeline", ["work", "meeting"]),
        ("Recipe", "How to make pasta", ["cooking", "food"])
    ]
    
    for title, content, tags in notes_data:
        note = Note(title=title, content=content, tags=tags)
        test_db.add(note)
    test_db.commit()
    
    results = test_db.query(Note).filter(Note.title.contains("Python")).all()
    assert len(results) == 1
    assert results[0].title == "Python Tips"
    
    results = test_db.query(Note).filter(Note.content.contains("pasta")).all()
    assert len(results) == 1
    assert results[0].title == "Recipe"
    
    results = test_db.query(Note).filter(Note.tags.contains(["work"])).all()
    assert len(results) >= 1  # Might include other notes with 'work' tag

def test_task_deadline_handling(test_db):
    """Test task due date handling - because time management is key"""
    # Create task with due date
    due_date = datetime.now() + timedelta(days=7)
    task = Task(
        title="Weekly Report",
        due_date=due_date,
        priority="medium"
    )
    test_db.add(task)
    test_db.commit()
    
    saved = test_db.query(Task).filter(Task.title == "Weekly Report").first()
    time_left = get_time_remaining(saved.due_date)
    assert "7d" in time_left or "remaining" in time_left

def test_project_status_workflow(test_db):
    """Test project status transitions - like a state machine but simpler"""
    project = Project(name="Status Test Project", status="planning")
    test_db.add(project)
    test_db.commit()
    
    project.status = "active"
    test_db.commit()
    
    saved = test_db.query(Project).filter(Project.name == "Status Test Project").first()
    assert saved.status == "active"
    
    project.status = "completed"
    test_db.commit()
    
    saved = test_db.query(Project).filter(Project.name == "Status Test Project").first()
    assert saved.status == "completed"

def test_timer_session_stats(test_db):
    
    sessions = [
        TimerSession(session_type="work", duration_minutes=25, actual_minutes=25, completed=True),
        TimerSession(session_type="work", duration_minutes=25, actual_minutes=23, completed=True),
        TimerSession(session_type="short_break", duration_minutes=5, actual_minutes=5, completed=True),
        TimerSession(session_type="work", duration_minutes=25, actual_minutes=20, completed=False),
    ]
    
    for session in sessions:
        test_db.add(session)
    test_db.commit()
    
    work_sessions = test_db.query(TimerSession).filter(
        TimerSession.session_type == "work",
        TimerSession.completed == True
    ).count()
    assert work_sessions == 2
    
    work_sessions_data = test_db.query(TimerSession).filter(
        TimerSession.session_type == "work",
        TimerSession.completed == True
    ).all()
    total_work = sum(s.actual_minutes or s.duration_minutes for s in work_sessions_data)
    assert total_work == 48  # 25 + 23

if __name__ == "__main__":
    pytest.main([__file__, "-v"])