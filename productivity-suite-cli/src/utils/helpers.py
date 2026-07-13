
import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import markdown
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

def parse_tags(tag_string: str) -> List[str]:
  
    if not tag_string:
        return []

    tags = [t.strip().lower() for t in tag_string.split(',') if t.strip()]
    return list(set(tags))  

def format_tags_display(tags: List[str]) -> str:
    
    if not tags:
        return "[]"
    return "[" + ", ".join(f"#{t}" for t in sorted(tags)) + "]"

def render_markdown(text: str) -> str:
    
    return markdown.markdown(
        text,
        extensions=['extra', 'codehilite', 'toc']
    )

def truncate_text(text: str, max_length: int = 50) -> str:
    
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def get_status_emoji(status: str) -> str:
    
    emoji_map = {
        "planning": "📋",
        "active": "🚀",
        "on-hold": "⏸️",
        "completed": "✅",
        "archived": "📦"
    }
    return emoji_map.get(status, "📌")

def get_priority_emoji(priority: str) -> str:
    
    emoji_map = {
        "low": "🟢",
        "medium": "🟡",
        "high": "🟠",
        "critical": "🔴"
    }
    return emoji_map.get(priority, "⚪")

def get_priority_color(priority: str) -> str:
    
    color_map = {
        "low": "green",
        "medium": "yellow",
        "high": "orange1",
        "critical": "red"
    }
    return color_map.get(priority, "white")

def display_table(title: str, columns: List[str], rows: List[List[Any]], caption: str = ""):
   
    table = Table(title=title, box=box.ROUNDED, caption=caption)
    for col in columns:
        table.add_column(col, style="bold")
    for row in rows:
      
        table.add_row(*[str(v) for v in row])
    console.print(table)

def confirm_action(prompt: str, default: bool = False) -> bool:
   
    from prompt_toolkit import prompt
    from prompt_toolkit.validation import Validator
    from prompt_toolkit.shortcuts import confirm
    
    return confirm(prompt)

def calculate_progress(completed_tasks: int, total_tasks: int) -> float:
   
    if total_tasks == 0:
        return 0.0
    return round((completed_tasks / total_tasks) * 100, 1)

def safe_json_loads(data: str) -> Dict:
    
    try:
        return json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return {}

def get_time_remaining(deadline: datetime) -> str:
    
    if not deadline:
        return "No deadline"
    
    now = datetime.now()
    diff = deadline - now
    
    if diff.total_seconds() < 0:
        return "⚠️ OVERDUE"
    
    days = diff.days
    hours = diff.seconds // 3600
    minutes = (diff.seconds % 3600) // 60
    
    if days > 0:
        return f"{days}d {hours}h remaining"
    elif hours > 0:
        return f"{hours}h {minutes}m remaining"
    else:
        return f"{minutes}m remaining"

def get_default_project_color(index: int) -> str:
    
    colors = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12", "#9b59b6", "#1abc9c"]
    return colors[index % len(colors)]