
import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax
from datetime import datetime
from typing import Optional, List
from sqlalchemy import or_, and_

from ..database import get_db
from ..models import Note, Task, Project
from ..utils.helpers import (
    parse_tags, format_tags_display, truncate_text,
    display_table, confirm_action, render_markdown
)
from ..config import DEFAULT_TAGS

console = Console()

@click.group()
def notes():
    
    pass

@notes.command()
@click.argument('title')
@click.option('--content', '-c', help='Note content (markdown)')
@click.option('--tags', '-t', help='Comma-separated tags')
@click.option('--task-id', help='Link to task ID')
@click.option('--project-id', help='Link to project ID')
def add(title: str, content: Optional[str], tags: Optional[str], 
        task_id: Optional[int], project_id: Optional[int]):
    
    if not content:
        content = Prompt.ask("Enter note content (markdown)", default="")
    
    
    tag_list = parse_tags(tags) if tags else []
    
    with get_db() as db:
        
        note = Note(
            title=title,
            content=content,
            tags=tag_list
        )
        db.add(note)
        db.flush()  
        
        
        if task_id:
            task = db.query(Task).filter(Task.id == task_id).first()
            if task:
                note.tasks.append(task)
                console.print(f"[green]✅ Linked to task: {task.title}[/green]")
            else:
                console.print(f"[red]❌ Task {task_id} not found[/red]")
        
        
        if project_id:
            project = db.query(Project).filter(Project.id == project_id).first()
            if project:
                note.projects.append(project)
                console.print(f"[green]✅ Linked to project: {project.name}[/green]")
            else:
                console.print(f"[red]❌ Project {project_id} not found[/red]")
        
        db.commit()
        
        console.print(Panel(
            f"[bold green]✅ Note added![/bold green]\n"
            f"📝 Title: {note.title}\n"
            f"🏷️ Tags: {format_tags_display(note.tags)}\n"
            f"📋 ID: {note.id}",
            title="Note Created"
        ))

@notes.command()
@click.argument('note_id', type=int)
def show(note_id: int):
    """Display a note with rendered markdown"""
    with get_db() as db:
        note = db.query(Note).filter(Note.id == note_id).first()
        if not note:
            console.print(f"[red]❌ Note {note_id} not found[/red]")
            return
        
        
        console.print(Panel(
            f"[bold cyan]{note.title}[/bold cyan]\n"
            f"[dim]Created: {note.created_at.strftime('%Y-%m-%d %H:%M')}[/dim]\n"
            f"[dim]Updated: {note.updated_at.strftime('%Y-%m-%d %H:%M') if note.updated_at else 'Never'}[/dim]\n"
            f"🏷️ {format_tags_display(note.tags)}\n"
            f"{'='*50}\n",
            title="📝 Note"
        ))
        
        
        rendered = render_markdown(note.content)
        console.print(rendered)
        
       
        if note.tasks:
            console.print("\n[bold]📋 Linked Tasks:[/bold]")
            for task in note.tasks:
                console.print(f"  • {task.title} [dim](#{task.id})[/dim]")
        
        if note.projects:
            console.print("\n[bold]📊 Linked Projects:[/bold]")
            for project in note.projects:
                console.print(f"  • {project.name} [dim](#{project.id})[/dim]")

@notes.command()
@click.option('--tags', '-t', help='Filter by tags (comma-separated)')
@click.option('--search', '-s', help='Search in title and content')
@click.option('--limit', '-l', default=20, help='Number of notes to show')
@click.option('--archived', is_flag=True, help='Show archived notes')
def list(tags: Optional[str], search: Optional[str], limit: int, archived: bool):
    """List all notes with filtering"""
    with get_db() as db:
        query = db.query(Note)
        
        
        query = query.filter(Note.is_archived == archived)
        
        
        if tags:
            tag_list = parse_tags(tags)
            
            for tag in tag_list:
                query = query.filter(Note.tags.contains([tag]))
        
       
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Note.title.ilike(search_term),
                    Note.content.ilike(search_term)
                )
            )
        
        
        query = query.order_by(Note.created_at.desc()).limit(limit)
        
        notes = query.all()
        
        if not notes:
            console.print("[yellow]No notes found[/yellow]")
            return
        
       
        rows = []
        for note in notes:
            rows.append([
                note.id,
                truncate_text(note.title, 30),
                format_tags_display(note.tags),
                note.created_at.strftime('%Y-%m-%d'),
                "📎" if note.tasks or note.projects else " "
            ])
        
        display_table(
            title="📝 Notes",
            columns=["ID", "Title", "Tags", "Created", "Links"],
            rows=rows,
            caption=f"Showing {len(notes)} notes"
        )

@notes.command()
@click.argument('note_id', type=int)
@click.option('--title', help='New title')
@click.option('--content', help='New content')
@click.option('--tags', help='New tags (comma-separated)')
def edit(note_id: int, title: Optional[str], content: Optional[str], tags: Optional[str]):
    """Edit a note"""
    with get_db() as db:
        note = db.query(Note).filter(Note.id == note_id).first()
        if not note:
            console.print(f"[red]❌ Note {note_id} not found[/red]")
            return
        
       
        if title:
            note.title = title
        if content:
            note.content = content
        if tags:
            note.tags = parse_tags(tags)
        
        db.commit()
        console.print(f"[green]✅ Note {note_id} updated![/green]")

@notes.command()
@click.argument('note_id', type=int)
def delete(note_id: int):
    
    if not confirm_action(f"Are you sure you want to delete note {note_id}?"):
        console.print("[yellow]Cancelled[/yellow]")
        return
    
    with get_db() as db:
        note = db.query(Note).filter(Note.id == note_id).first()
        if not note:
            console.print(f"[red]❌ Note {note_id} not found[/red]")
            return
        
        db.delete(note)
        db.commit()
        console.print(f"[green]✅ Note {note_id} deleted![/green]")

@notes.command()
@click.argument('note_id', type=int)
def archive(note_id: int):
   
    with get_db() as db:
        note = db.query(Note).filter(Note.id == note_id).first()
        if not note:
            console.print(f"[red]❌ Note {note_id} not found[/red]")
            return
        
        note.is_archived = True
        db.commit()
        console.print(f"[green]✅ Note {note_id} archived![/green]")

@notes.command()
@click.argument('note_id', type=int)
def unarchive(note_id: int):
    
    with get_db() as db:
        note = db.query(Note).filter(Note.id == note_id).first()
        if not note:
            console.print(f"[red]❌ Note {note_id} not found[/red]")
            return
        
        note.is_archived = False
        db.commit()
        console.print(f"[green]✅ Note {note_id} unarchived![/green]")