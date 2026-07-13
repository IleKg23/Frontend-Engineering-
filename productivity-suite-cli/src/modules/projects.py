

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.progress import Progress, BarColumn, TextColumn
from datetime import datetime, timedelta
from typing import Optional, List
from rich import box
from sqlalchemy import func

from ..database import get_db
from ..models import Project, Task, Note
from ..utils.helpers import (
    get_status_emoji, get_default_project_color,
    display_table, confirm_action, calculate_progress, truncate_text
)
from ..config import PROJECT_STATUSES

console = Console()

@click.group()
def projects():
    
    pass

@projects.command()
@click.argument('name')
@click.option('--description', '-d', help='Project description')
@click.option('--status', '-s', type=click.Choice(PROJECT_STATUSES), default='planning')
@click.option('--color', help='Hex color code (e.g., #3498db)')
def add(name: str, description: Optional[str], status: str, color: Optional[str]):
    
    with get_db() as db:
        
        existing = db.query(Project).filter(Project.name == name).first()
        if existing:
            console.print(f"[red]❌ Project '{name}' already exists![/red]")
            return
        
        if not color:
            
            count = db.query(Project).count()
            color = get_default_project_color(count)
        
        project = Project(
            name=name,
            description=description or "",
            status=status,
            color=color
        )
        db.add(project)
        db.commit()
        
        console.print(Panel(
            f"[bold green]✅ Project created![/bold green]\n"
            f"📊 Name: {project.name}\n"
            f"{get_status_emoji(status)} Status: {status}\n"
            f"🎨 Color: {color}\n"
            f"🔢 ID: {project.id}",
            title="Project Created"
        ))

@projects.command()
@click.argument('project_id', type=int)
def show(project_id: int):
    """Show detailed project information"""
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            console.print(f"[red]❌ Project {project_id} not found[/red]")
            return
        
        tasks = db.query(Task).filter(Task.project_id == project_id).all()
        completed_tasks = sum(1 for t in tasks if t.completed)
        total_tasks = len(tasks)
        progress = calculate_progress(completed_tasks, total_tasks)
        
        project.progress = progress
        db.commit()
        
        panel_content = (
            f"[bold]{project.name}[/bold]\n"
            f"{get_status_emoji(project.status)} Status: {project.status}\n"
            f"📈 Progress: {progress:.1f}%\n"
            f"📋 Tasks: {completed_tasks}/{total_tasks} completed\n"
            f"📝 Description: {project.description or 'No description'}\n"
            f"📅 Started: {project.start_date.strftime('%Y-%m-%d')}\n"
            f"🎨 Color: {project.color}"
        )
        
        if project.end_date:
            panel_content += f"\n📅 End Date: {project.end_date.strftime('%Y-%m-%d')}"
        
        console.print(Panel(panel_content, title="📊 Project Details"))
        
        if tasks:
            console.print("\n[bold]📋 Tasks:[/bold]")
            
            task_table = Table(box=box.MINIMAL)
            task_table.add_column("ID", style="dim")
            task_table.add_column("Title")
            task_table.add_column("Priority")
            task_table.add_column("Due Date")
            task_table.add_column("Status")
            
            for task in tasks[:10]: 
                status_icon = "✅" if task.completed else "⏳"
                due_str = task.due_date.strftime('%Y-%m-%d') if task.due_date else "-"
                task_table.add_row(
                    str(task.id),
                    truncate_text(task.title, 30),
                    task.priority,
                    due_str,
                    status_icon
                )
            
            if len(tasks) > 10:
                console.print(f"\n[dim]... and {len(tasks) - 10} more tasks[/dim]")
            
            console.print(task_table)
        
        if project.notes:
            console.print("\n[bold]📝 Linked Notes:[/bold]")
            for note in project.notes[:5]:
                console.print(f"  • {note.title} [dim](#{note.id})[/dim]")

@projects.command()
@click.option('--status', '-s', help='Filter by status')
@click.option('--active-only', is_flag=True, help='Show only active projects')
def list(status: Optional[str], active_only: bool):
    """List all projects"""
    with get_db() as db:
        query = db.query(Project)
        
        if status:
            query = query.filter(Project.status == status)
        
        if active_only:
            query = query.filter(Project.status.in_(['planning', 'active']))
        
        query = query.order_by(Project.status.desc(), Project.name.asc())
        projects = query.all()
        
        if not projects:
            console.print("[yellow]No projects found[/yellow]")
            return
        
        rows = []
        for project in projects:
            
            tasks = db.query(Task).filter(Task.project_id == project.id).all()
            completed = sum(1 for t in tasks if t.completed)
            
            rows.append([
                project.id,
                f"{get_status_emoji(project.status)} {project.status}",
                truncate_text(project.name, 25),
                f"{project.progress:.0f}%",
                f"{len(tasks)}",
                project.start_date.strftime('%Y-%m-%d'),
                project.color
            ])
        
        display_table(
            title="📊 Projects",
            columns=["ID", "Status", "Name", "Progress", "Tasks", "Started", "Color"],
            rows=rows,
            caption=f"Showing {len(projects)} projects"
        )

@projects.command()
@click.argument('project_id', type=int)
@click.option('--status', '-s', type=click.Choice(PROJECT_STATUSES), help='Update status')
@click.option('--name', help='Update name')
@click.option('--description', '-d', help='Update description')
@click.option('--color', help='Update color')
def edit(project_id: int, status: Optional[str], name: Optional[str], 
         description: Optional[str], color: Optional[str]):
    
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            console.print(f"[red]❌ Project {project_id} not found[/red]")
            return
        
        if name and name != project.name:
            existing = db.query(Project).filter(Project.name == name).first()
            if existing:
                console.print(f"[red]❌ Project '{name}' already exists![/red]")
                return
            project.name = name
        
        if description is not None:
            project.description = description
        if status:
            project.status = status
        if color:
            project.color = color
        
        db.commit()
        console.print(f"[green]✅ Project {project_id} updated![/green]")

@projects.command()
@click.argument('project_id', type=int)
def update_progress(project_id: int):
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            console.print(f"[red]❌ Project {project_id} not found[/red]")
            return
        
        tasks = db.query(Task).filter(Task.project_id == project_id).all()
        completed_tasks = sum(1 for t in tasks if t.completed)
        total_tasks = len(tasks)
        
        progress = calculate_progress(completed_tasks, total_tasks)
        project.progress = progress
        db.commit()
        
        console.print(f"[green]✅ Progress updated to {progress:.1f}% ({completed_tasks}/{total_tasks} tasks)[/green]")

@projects.command()
@click.argument('project_id', type=int)
def delete(project_id: int):
    if not confirm_action(f"Are you sure you want to delete project {project_id}? All tasks will be deleted!"):
        console.print("[yellow]Cancelled[/yellow]")
        return
    
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            console.print(f"[red]❌ Project {project_id} not found[/red]")
            return
        
        db.delete(project)
        db.commit()
        console.print(f"[green]✅ Project {project_id} deleted![/green]")