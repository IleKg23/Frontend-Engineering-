
import click
import sys
from rich.console import Console
from rich.panel import Panel
from pathlib import Path
import os

try:
    from . import __version__
except ImportError:
    __version__ = "1.0.0"

from .database import init_db
from .config import BASE_DIR, DB_PATH
from .modules import notes, tasks, timer, projects

console = Console()

@click.group()
@click.version_option(version=__version__, prog_name="Productivity Suite")
@click.option('--init', is_flag=True, help="Initialize database")
def cli(init: bool):
    """🖤 Productivity Suite - Your CLI productivity ecosystem"""
    
    if init:
        init_db()
        console.print("[green]✅ Database initialized![/green]")
        console.print(f"[dim]Database location: {DB_PATH}[/dim]")
        return

cli.add_command(notes.notes)
cli.add_command(tasks.tasks)
cli.add_command(timer.timer)
cli.add_command(projects.projects)

@cli.command()
def info():
    console.print(Panel(
        f"[bold cyan]Productivity Suite v{__version__}[/bold cyan]\n"
        f"Created by: Keatlegile Kgaboesele\n"
        f"Database: {DB_PATH}\n"
        f"Data Directory: {BASE_DIR}\n"
        f"\n[bold]Features:[/bold]\n"
        f"📝 Notes - Markdown with tags\n"
        f"✅ Tasks - Priorities and due dates\n"
        f"⏱️ Timer - Pomodoro sessions\n"
        f"📊 Projects - Multi-project tracking",
        title="System Info"
    ))

def main():
    try:
        if not DB_PATH.exists():
            init_db()
        
        cli()
    except KeyboardInterrupt:
        console.print("\n[yellow]👋 Goodbye![/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()