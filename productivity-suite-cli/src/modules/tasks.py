
import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import or_

from ..database import get_db
from ..models import Task, Project
from ..utils.helpers import (
    get_priority_emoji, get_priority_color, get_time_remaining,
    display_table, confirm_action, truncate_text
)
from ..config import TASK_PRIORITIES

console = Console()

@click.group()
def tasks():
    
    pass

@tasks.command()
@click.argument('title')
@click.option('--description', '-d', help='Task description')
@click.option('--priority', '-p', type=click.Choice(TASK_PRIORITIES), default='medium')
@click.option('--due', help='Due date (YYYY-MM-DD or YYYY-MM-DD HH:MM)')
@click.option('--project-id', help='Project ID to link to')
def add(title: str, description: Optional[str], priority: str, 
        due: Optional[str], project_id: Optional[int]):
    
    due_date = None
    if due:
        try:
            
            if ' ' in due:
                due_date = datetime.strptime(due, '%Y-%m-%d %H:%M')
            else:
                due_date = datetime.strptime(due, '%Y-%m-%d')
        except ValueError:
            console.print("[red]❌ Invalid date format. Use YYYY-MM-DD or YYYY-MM-DD HH:MM[/red]")
            return
    
    with get_db() as db:
      
        project = None
        if project_id:
            project = db.query(Project).filter(Project.id == project_id).first()
            if not project:
                console.print(f"[red]❌ Project {project_id} not found[/red]")
                return
        
        task = Task(
            title=title,
            description=description or "",
            priority=priority,
            due_date=due_date,
            project_id=project_id
        )
        db.add(task)
        db.commit()
        
        console.print(Panel(
            f"[bold green]✅ Task added![/bold green]\n"
            f"📋 Title: {task.title}\n"
            f"{get_priority_emoji(priority)} Priority: {priority}\n"
            f"📅 Due: {due_date.strftime('%Y-%m-%d %H:%M') if due_date else 'No deadline'}\n"
            f"📊 Project: {project.name if project else 'None'}\n"
            f"🔢 ID: {task.id}",
            title="Task Created"
        ))

@tasks.command()
@click.argument('task_id', type=int)
def show(task_id: int):
    """Display a task with all details"""
    with get_db() as db:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            console.print(f"[red]❌ Task {task_id} not found[/red]")
            return
        
        status_icon = "✅" if task.completed else "⏳"
        priority_emoji = get_priority_emoji(task.priority)
        
        panel_content = (
            f"{status_icon} [bold]{task.title}[/bold]\n"
            f"{priority_emoji} Priority: [bold {get_priority_color(task.priority)}]{task.priority}[/bold {get_priority_color(task.priority)}]\n"
            f"📅 Due: {task.due_date.strftime('%Y-%m-%d %H:%M') if task.due_date else 'No deadline'}\n"
            f"📊 Project: {task.project.name if task.project else 'None'}\n"
            f"🔢 ID: {task.id}\n"
            f"{'='*40}\n"
            f"{task.description or 'No description'}"
        )
        
        if task.completed:
            panel_content += f"\n\n✅ Completed at: {task.completed_at.strftime('%Y-%m-%d %H:%M')}"
        
        if task.due_date and not task.completed:
            panel_content += f"\n⏰ {get_time_remaining(task.due_date)}"
        
        console.print(Panel(panel_content, title="📋 Task Details"))
        
        if task.notes:
            console.print("\n[bold]📝 Linked Notes:[/bold]")
            for note in task.notes:
                console.print(f"  • {note.title} [dim](#{note.id})[/dim]")

@tasks.command()
@click.option('--priority', '-p', help='Filter by priority')
@click.option('--project-id', help='Filter by project ID')
@click.option('--show-completed', is_flag=True, help='Show completed tasks')
@click.option('--overdue', is_flag=True, help='Show only overdue tasks')
def list(priority: Optional[str], project_id: Optional[int], 
         show_completed: bool, overdue: bool):
    """List tasks with filters"""
    with get_db() as db:
        query = db.query(Task)
        
        if not show_completed:
            query = query.filter(Task.completed == False)
        
        if priority:
            query = query.filter(Task.priority == priority)
        
        if project_id:
            query = query.filter(Task.project_id == project_id)
        
        if overdue:
            now = datetime.now()
            query = query.filter(
                Task.due_date < now,
                Task.completed == False
            )
        
        query = query.order_by(
            Task.priority.desc(),
            Task.due_date.asc(),
            Task.created_at.desc()
        )
        
        tasks = query.all()
        
        if not tasks:
            console.print("[yellow]No tasks found[/yellow]")
            return
        
        rows = []
        for task in tasks:
            status = "✅" if task.completed else "⏳"
            due_str = task.due_date.strftime('%Y-%m-%d') if task.due_date else "-"
            rows.append([
                task.id,
                status,
                f"{get_priority_emoji(task.priority)} {task.priority}",
                truncate_text(task.title, 30),
                due_str,
                task.project.name[:15] if task.project else "-",
                get_time_remaining(task.due_date) if task.due_date and not task.completed else "-"
            ])
        
        display_table(
            title="📋 Tasks",
            columns=["ID", "Status", "Priority", "Title", "Due Date", "Project", "Time Left"],
            rows=rows,
            caption=f"Showing {len(tasks)} tasks"
        )

@tasks.command()
@click.argument('task_id', type=int)
def complete(task_id: int):
    
    with get_db() as db:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            console.print(f"[red]❌ Task {task_id} not found[/red]")
            return
        
        if task.completed:
            console.print("[yellow]Task already completed[/yellow]")
            return
        
        task.completed = True
        task.completed_at = datetime.now()
        db.commit()
        
        console.print(f"[green]✅ Task '{task.title}' completed![/green]")

@tasks.command()
@click.argument('task_id', type=int)
def uncomplete(task_id: int):
    """Mark a task as incomplete"""
    with get_db() as db:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            console.print(f"[red]❌ Task {task_id} not found[/red]")
            return
        
        if not task.completed:
            console.print("[yellow]Task already incomplete[/yellow]")
            return
        
        task.completed = False
        task.completed_at = None
        db.commit()
        
        console.print(f"[green]✅ Task '{task.title}' marked as incomplete[/green]")

@tasks.command()
@click.argument('task_id', type=int)
@click.option('--title', help='New title')
@click.option('--description', '-d', help='New description')
@click.option('--priority', '-p', type=click.Choice(TASK_PRIORITIES), help='New priority')
@click.option('--due', help='New due date (YYYY-MM-DD or YYYY-MM-DD HH:MM)')
def edit(task_id: int, title: Optional[str], description: Optional[str], 
         priority: Optional[str], due: Optional[str]):
    """Edit a task"""
    with get_db() as db:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            console.print(f"[red]❌ Task {task_id} not found[/red]")
            return
        
        due_date = None
        if due:
            try:
                if ' ' in due:
                    due_date = datetime.strptime(due, '%Y-%m-%d %H:%M')
                else:
                    due_date = datetime.strptime(due, '%Y-%m-%d')
            except ValueError:
                console.print("[red]❌ Invalid date format[/red]")
                return
        
        if title:
            task.title = title
        if description is not None:
            task.description = description
        if priority:
            task.priority = priority
        if due_date:
            task.due_date = due_date
        
        db.commit()
        console.print(f"[green]✅ Task {task_id} updated![/green]")

@tasks.command()
@click.argument('task_id', type=int)
def delete(task_id: int):
    if not confirm_action(f"Are you sure you want to delete task {task_id}?"):
        console.print("[yellow]Cancelled[/yellow]")
        return
    
    with get_db() as db:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            console.print(f"[red]❌ Task {task_id} not found[/red]")
            return
        
        db.delete(task)
        db.commit()
        console.print(f"[green]✅ Task {task_id} deleted![/green]")