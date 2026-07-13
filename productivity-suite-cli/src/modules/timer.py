
import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.live import Live
from rich.table import Table
from rich.layout import Layout
from datetime import datetime, timedelta
from rich import box
import time
import threading
import signal
import sys
from typing import Optional

from ..database import get_db
from ..models import TimerSession, Task
from ..config import (
    TIMER_WORK_MINUTES, TIMER_BREAK_MINUTES, 
    TIMER_LONG_BREAK_MINUTES, TIMER_SESSIONS_BEFORE_LONG
)
from ..utils.helpers import display_table, confirm_action

console = Console()

class TimerController:
    
    def __init__(self, work_minutes: int = TIMER_WORK_MINUTES, 
                 break_minutes: int = TIMER_BREAK_MINUTES,
                 long_break_minutes: int = TIMER_LONG_BREAK_MINUTES,
                 sessions_before_long: int = TIMER_SESSIONS_BEFORE_LONG):
        self.work_minutes = work_minutes
        self.break_minutes = break_minutes
        self.long_break_minutes = long_break_minutes
        self.sessions_before_long = sessions_before_long
        
        self.current_session = 0
        self.total_sessions = 0
        self.is_running = False
        self.is_paused = False
        self.current_mode = 'idle'  
        self.remaining_seconds = 0
        self.current_task_id = None
        self.timer_thread = None
        self.stop_timer = False
        
        self._stats_loaded = False
    
    def _ensure_stats_loaded(self):
        """Lazy load stats from database - only when needed"""
        if not self._stats_loaded:
            try:
                self._load_stats()
            except Exception as e:
                pass
            self._stats_loaded = True
    
    def _load_stats(self):
        try:
            with get_db() as db:
                completed = db.query(TimerSession).filter(
                    TimerSession.completed == True,
                    TimerSession.session_type == 'work'
                ).count()
                self.total_sessions = completed
        except Exception as e:
            self.total_sessions = 0
    
    def start_timer(self, mode: str, minutes: int, task_id: Optional[int] = None):
        self._ensure_stats_loaded()  
        
        if self.is_running:
            console.print("[red]Timer is already running![/red]")
            return
        
        self.current_mode = mode
        self.remaining_seconds = minutes * 60
        self.current_task_id = task_id
        self.is_running = True
        self.stop_timer = False
        self.is_paused = False
        
        self.timer_thread = threading.Thread(target=self._run_timer, daemon=True)
        self.timer_thread.start()
        
        console.print(f"[green]▶️ Timer started: {mode} for {minutes} minutes[/green]")
        self._display_timer()
    
    def _run_timer(self):
        while self.remaining_seconds > 0 and not self.stop_timer:
            if not self.is_paused:
                time.sleep(1)
                self.remaining_seconds -= 1
            else:
                time.sleep(0.1)  
        
        if not self.stop_timer and self.remaining_seconds <= 0:
            self.is_running = False
            self._on_timer_complete()
    
    def _on_timer_complete(self):
        self._ensure_stats_loaded()  
        
        try:
            with get_db() as db:
                duration_minutes = 0
                if self.current_mode == 'work':
                    duration_minutes = self.work_minutes
                    self.total_sessions += 1
                elif self.current_mode == 'break':
                    duration_minutes = self.break_minutes
                elif self.current_mode == 'long_break':
                    duration_minutes = self.long_break_minutes
                
                session = TimerSession(
                    session_type=self.current_mode,
                    duration_minutes=duration_minutes,
                    actual_minutes=duration_minutes,  # Completed fully
                    task_id=self.current_task_id,
                    completed=True
                )
                db.add(session)
                db.commit()
        except Exception as e:
            console.print(f"[red]Error saving session: {e}[/red]")
        
        console.print(f"\n[bold green]✅ {self.current_mode.upper()} completed![/bold green]")
        
        if self.current_mode == 'work':
            self.current_session += 1
            console.print(f"[dim]Sessions completed: {self.total_sessions}[/dim]")
        
        if self.current_mode == 'work':
            if self.current_session % self.sessions_before_long == 0:
                console.print(f"[yellow]💡 Take a long break ({self.long_break_minutes} minutes)[/yellow]")
            else:
                console.print(f"[yellow]💡 Take a short break ({self.break_minutes} minutes)[/yellow]")
        else:
            console.print(f"[yellow]💡 Ready for a work session?[/yellow]")
    
    def _display_timer(self):
        with Live(console=console, refresh_per_second=4) as live:
            while self.is_running:
                minutes = self.remaining_seconds // 60
                seconds = self.remaining_seconds % 60
                
                time_str = f"{minutes:02d}:{seconds:02d}"
                
                total = 0
                if self.current_mode == 'work':
                    total = self.work_minutes * 60
                elif self.current_mode == 'break':
                    total = self.break_minutes * 60
                elif self.current_mode == 'long_break':
                    total = self.long_break_minutes * 60
                
                progress = (total - self.remaining_seconds) / total if total > 0 else 0
                
                display = Panel(
                    f"[bold cyan]{self.current_mode.upper()}[/bold cyan]\n"
                    f"[bold white]{time_str}[/bold white]\n"
                    f"{'█' * int(progress * 20)}{'░' * (20 - int(progress * 20))}\n"
                    f"[dim]{int(progress * 100)}% complete[/dim]"
                    f"{' ⏸️ PAUSED' if self.is_paused else ''}",
                    title="⏱️ Timer"
                )
                live.update(display)
                
                if not self.is_running:
                    break
                time.sleep(0.25)
    
    def pause_timer(self):
        if not self.is_running:
            console.print("[yellow]No timer running[/yellow]")
            return
        self.is_paused = True
        console.print("[yellow]⏸️ Timer paused[/yellow]")
    
    def resume_timer(self):
        if not self.is_running:
            console.print("[yellow]No timer running[/yellow]")
            return
        self.is_paused = False
        console.print("[green]▶️ Timer resumed[/green]")
    
    def stop_timer_force(self):
        if not self.is_running:
            console.print("[yellow]No timer running[/yellow]")
            return
        
        self.stop_timer = True
        self.is_running = False
        
        try:
            with get_db() as db:
                duration_minutes = 0
                if self.current_mode == 'work':
                    duration_minutes = self.work_minutes
                elif self.current_mode == 'break':
                    duration_minutes = self.break_minutes
                elif self.current_mode == 'long_break':
                    duration_minutes = self.long_break_minutes
                
                actual = duration_minutes - (self.remaining_seconds / 60)
                
                session = TimerSession(
                    session_type=self.current_mode,
                    duration_minutes=duration_minutes,
                    actual_minutes=max(0, actual),
                    task_id=self.current_task_id,
                    completed=False
                )
                db.add(session)
                db.commit()
        except Exception as e:
            console.print(f"[red]Error saving session: {e}[/red]")
        
        console.print("[red]⏹️ Timer stopped[/red]")
    
    def get_stats(self):
        self._ensure_stats_loaded()
        
        try:
            with get_db() as db:
                total_sessions = db.query(TimerSession).count()
                completed_sessions = db.query(TimerSession).filter(
                    TimerSession.completed == True
                ).count()
                work_sessions = db.query(TimerSession).filter(
                    TimerSession.session_type == 'work',
                    TimerSession.completed == True
                ).count()
                
                sessions = db.query(TimerSession).filter(
                    TimerSession.completed == True
                ).all()
                
                total_work_minutes = sum(
                    s.actual_minutes or s.duration_minutes 
                    for s in sessions 
                    if s.session_type == 'work'
                )
                total_break_minutes = sum(
                    s.actual_minutes or s.duration_minutes 
                    for s in sessions 
                    if s.session_type in ['break', 'long_break']
                )
                
                return {
                    'total_sessions': total_sessions,
                    'completed_sessions': completed_sessions,
                    'work_sessions': work_sessions,
                    'total_work_minutes': total_work_minutes,
                    'total_break_minutes': total_break_minutes,
                }
        except Exception as e:
            return {
                'total_sessions': 0,
                'completed_sessions': 0,
                'work_sessions': 0,
                'total_work_minutes': 0,
                'total_break_minutes': 0,
            }

timer_controller = TimerController()

@click.group()
def timer():
    pass

@timer.command()
@click.option('--task-id', help='Task ID to associate with this session')
def start(task_id: Optional[int]):
    if task_id:
        with get_db() as db:
            task = db.query(Task).filter(Task.id == task_id).first()
            if not task:
                console.print(f"[red]❌ Task {task_id} not found[/red]")
                return
    
    timer_controller.start_timer('work', timer_controller.work_minutes, task_id)

@timer.command()
def break_start():
    timer_controller.start_timer('break', timer_controller.break_minutes)

@timer.command()
def long_break():
    timer_controller.start_timer('long_break', timer_controller.long_break_minutes)

@timer.command()
def pause():
    timer_controller.pause_timer()

@timer.command()
def resume():
    timer_controller.resume_timer()

@timer.command()
def stop():
    timer_controller.stop_timer_force()

@timer.command()
def status():
    if timer_controller.is_running:
        minutes = timer_controller.remaining_seconds // 60
        seconds = timer_controller.remaining_seconds % 60
        
        console.print(Panel(
            f"Status: [bold green]Running[/bold green]\n"
            f"Mode: [bold cyan]{timer_controller.current_mode}[/bold cyan]\n"
            f"Time remaining: {minutes:02d}:{seconds:02d}\n"
            f"Paused: {'Yes' if timer_controller.is_paused else 'No'}",
            title="⏱️ Timer Status"
        ))
    else:
        console.print("[yellow]No timer running[/yellow]")

@timer.command()
def stats():
    stats_data = timer_controller.get_stats()
    
    stats_table = Table(title="Timer Statistics", box=box.ROUNDED)
    stats_table.add_column("Metric", style="cyan")
    stats_table.add_column("Value", style="white")
    
    stats_table.add_row("Total Sessions", str(stats_data['total_sessions']))
    stats_table.add_row("Completed Sessions", str(stats_data['completed_sessions']))
    stats_table.add_row("Work Sessions", str(stats_data['work_sessions']))
    
    total_work = stats_data['total_work_minutes']
    total_break = stats_data['total_break_minutes']
    
    stats_table.add_row("Total Work Time", f"{total_work // 60}h {total_work % 60}m")
    stats_table.add_row("Total Break Time", f"{total_break // 60}h {total_break % 60}m")
    
    work_sessions = stats_data['work_sessions']
    if work_sessions > 0:
        avg = total_work / work_sessions
        stats_table.add_row("Average Session", f"{avg:.1f}m")
    else:
        stats_table.add_row("Average Session", "N/A")
    
    console.print(stats_table)