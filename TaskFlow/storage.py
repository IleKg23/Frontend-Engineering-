
import json
import os
from datetime import datetime
from models import Task

class TaskStorage:
    """Handles reading and writing tasks to JSON file"""
    
    def __init__(self, filename="tasks.json"):
        """
        Initialize storage with file path
        
        Args:
            filename (str): JSON file name for persistence
        """
        self.filename = filename
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create file if it doesn't exist"""
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                json.dump({"tasks": [], "metadata": {"created": datetime.now().isoformat()}}, f, indent=2)
    
    def load_tasks(self):
        """
        Load tasks from JSON file
        
        Returns:
            list: List of Task objects
            
        Raises:
            Exception: If file is corrupted or invalid
        """
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
                tasks = []
                for task_data in data.get("tasks", []):
                    try:
                        tasks.append(Task.from_dict(task_data))
                    except Exception as e:
                        print(f"⚠️ Skipping invalid task: {task_data.get('title', 'Unknown')} - {e}")
                return tasks
        except json.JSONDecodeError:
            print("❌ Storage file is corrupted. Starting fresh...")
            self._ensure_file_exists()
            return []
        except Exception as e:
            print(f"❌ Error loading tasks: {e}")
            return []
    
    def save_tasks(self, tasks):
        """
        Save tasks to JSON file with backup creation
        
        Args:
            tasks (list): List of Task objects
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create backup if file exists
            if os.path.exists(self.filename):
                backup_name = f"{self.filename}.backup"
                with open(self.filename, 'r') as src:
                    with open(backup_name, 'w') as dst:
                        dst.write(src.read())
            
            # Save new data
            data = {
                "tasks": [task.to_dict() for task in tasks],
                "metadata": {
                    "updated": datetime.now().isoformat(),
                    "total_tasks": len(tasks)
                }
            }
            
            with open(self.filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"❌ Error saving tasks: {e}")
            return False
    
    def get_task_count(self):
        """Get total number of tasks in storage"""
        tasks = self.load_tasks()
        return len(tasks)
