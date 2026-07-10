

from datetime import datetime
from enum import Enum
import json

class TaskStatus(Enum):
    """Task status enumeration"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    
    @classmethod
    def get_valid_statuses(cls):
        return [status.value for status in cls]
    
    @classmethod
    def from_string(cls, status_str):
        status_map = {
            "pending": cls.PENDING,
            "in_progress": cls.IN_PROGRESS,
            "completed": cls.COMPLETED
        }
        return status_map.get(status_str.lower(), cls.PENDING)

class Priority(Enum):
    """Task priority levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4
    
    @classmethod
    def from_string(cls, priority_str):
        priority_map = {
            "low": cls.LOW,
            "medium": cls.MEDIUM,
            "high": cls.HIGH,
            "urgent": cls.URGENT
        }
        return priority_map.get(priority_str.lower(), cls.MEDIUM)

class Task:
    """Task model with validation and business logic"""
    
    def __init__(self, title, description="", priority=Priority.MEDIUM, 
                 status=TaskStatus.PENDING, due_date=None):
        """
        Initialize a new task with validation
        
        Args:
            title (str): Task title (required)
            description (str): Task description (optional)
            priority (Priority): Task priority level
            status (TaskStatus): Current task status
            due_date (str): Due date in ISO format
        """
        if not title or not title.strip():
            raise ValueError("Task title is required and cannot be empty")
        
        self.id = self._generate_id()
        self.title = title.strip()
        self.description = description.strip() if description else ""
        self.priority = priority if isinstance(priority, Priority) else Priority.from_string(priority)
        self.status = status if isinstance(status, TaskStatus) else TaskStatus.from_string(status)
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self.due_date = due_date if due_date else None
        
    def _generate_id(self):
        """Generate a unique task ID"""
        import uuid
        return str(uuid.uuid4())[:8]  # Short UUID for readability
    
    def update(self, title=None, description=None, priority=None, 
              status=None, due_date=None):
        """
        Update task attributes with validation
        """
        if title is not None and title.strip():
            self.title = title.strip()
        
        if description is not None:
            self.description = description.strip()
        
        if priority is not None:
            self.priority = priority if isinstance(priority, Priority) else Priority.from_string(priority)
        
        if status is not None:
            self.status = status if isinstance(status, TaskStatus) else TaskStatus.from_string(status)
        
        if due_date is not None:
            self.due_date = due_date
        
        self.updated_at = datetime.now().isoformat()
        return self
    
    def to_dict(self):
        """Convert task to dictionary for JSON serialization"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "due_date": self.due_date
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create Task instance from dictionary"""
        task = cls(
            title=data['title'],
            description=data.get('description', ''),
            priority=data.get('priority', 'medium'),
            status=data.get('status', 'pending'),
            due_date=data.get('due_date')
        )
        task.id = data['id']
        task.created_at = data['created_at']
        task.updated_at = data['updated_at']
        return task
    
    def __str__(self):
        """String representation for display"""
        status_emoji = {
            "pending": "⏳",
            "in_progress": "🔄",
            "completed": "✅"
        }
        priority_emoji = {
            1: "⚪",
            2: "🟡",
            3: "🟠",
            4: "🔴"
        }
        
        return f"{status_emoji[self.status.value]} [{priority_emoji[self.priority.value]}] {self.title}"
