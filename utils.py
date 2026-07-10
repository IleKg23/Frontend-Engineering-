
import sys
from datetime import datetime

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    
    PENDING = YELLOW
    IN_PROGRESS = CYAN
    COMPLETED = GREEN
    
    
    LOW = BLUE
    MEDIUM = YELLOW
    HIGH = ORANGE = '\033[38;5;208m'
    URGENT = RED

class TaskDisplay:
    """Formatted task display utilities"""
    
    @staticmethod
    def color_status(status):
        """Get color for status"""
        colors = {
            "pending": Colors.PENDING,
            "in_progress": Colors.IN_PROGRESS,
            "completed": Colors.COMPLETED
        }
        return colors.get(status, Colors.END)
    
    @staticmethod
    def color_priority(priority):
        """Get color for priority"""
        colors = {
            1: Colors.LOW,
            2: Colors.MEDIUM,
            3: Colors.ORANGE,
            4: Colors.URGENT
        }
        return colors.get(priority, Colors.END)
    
    @staticmethod
    def format_task(task):
        """Format a single task for display"""
        status_color = TaskDisplay.color_status(task.status.value)
        priority_color = TaskDisplay.color_priority(task.priority.value)
        
        status_icon = {
            "pending": "⏳",
            "in_progress": "🔄",
            "completed": "✅"
        }
        
        priority_icon = {
            1: "⚪",
            2: "🟡",
            3: "🟠",
            4: "🔴"
        }
        
        lines = []
        lines.append(f"{Colors.BOLD}📋 TASK #{task.id}{Colors.END}")
        lines.append(f"  {Colors.BOLD}Title:{Colors.END} {task.title}")
        if task.description:
            lines.append(f"  {Colors.BOLD}Description:{Colors.END} {task.description}")
        
        status_str = f"{status_color}{status_icon[task.status.value]} {task.status.value.upper()}{Colors.END}"
        priority_str = f"{priority_color}{priority_icon[task.priority.value]} {task.priority.name}{Colors.END}"
        
        lines.append(f"  {Colors.BOLD}Status:{Colors.END} {status_str}")
        lines.append(f"  {Colors.BOLD}Priority:{Colors.END} {priority_str}")
        
        if task.due_date:
            lines.append(f"  {Colors.BOLD}Due:{Colors.END} {task.due_date}")
        
        created = datetime.fromisoformat(task.created_at).strftime("%Y-%m-%d %H:%M")
        lines.append(f"  {Colors.BOLD}Created:{Colors.END} {created}")
        
        if task.updated_at != task.created_at:
            updated = datetime.fromisoformat(task.updated_at).strftime("%Y-%m-%d %H:%M")
            lines.append(f"  {Colors.BOLD}Updated:{Colors.END} {updated}")
        
        lines.append("─" * 50)
        return "\n".join(lines)
    
    @staticmethod
    def list_tasks(tasks):
        """Display list of tasks in a table format"""
        if not tasks:
            print(f"{Colors.YELLOW}📭 No tasks found. Time to create some!{Colors.END}")
            return
        
        # Table header
        header = f"{Colors.BOLD}{'ID':<10} {'STATUS':<12} {'PRIORITY':<10} {'TITLE'}{Colors.END}"
        print(header)
        print("─" * 60)
        
        for task in tasks:
            status_color = TaskDisplay.color_status(task.status.value)
            priority_color = TaskDisplay.color_priority(task.priority.value)
            
            status_icon = {
                "pending": "⏳",
                "in_progress": "🔄",
                "completed": "✅"
            }
            
            status_display = f"{status_color}{status_icon[task.status.value]} {task.status.value[:8].upper()}{Colors.END}"
            priority_display = f"{priority_color}{'★' * task.priority.value}{Colors.END}"
            title_display = task.title[:40] + "..." if len(task.title) > 40 else task.title
            
            print(f"{task.id:<10} {status_display:<15} {priority_display:<10} {title_display}")

def validate_input(prompt, validation_func=None, error_msg="Invalid input"):
    """Validate user input with optional validation function"""
    while True:
        user_input = input(prompt).strip()
        if validation_func and not validation_func(user_input):
            print(f"{Colors.RED}❌ {error_msg}{Colors.END}")
            continue
        return user_input

def confirm_action(prompt):
    """Get user confirmation"""
    response = input(f"{Colors.YELLOW}⚠️  {prompt} (y/n): {Colors.END}").strip().lower()
    return response in ['y', 'yes', 'yeah', 'yep']
