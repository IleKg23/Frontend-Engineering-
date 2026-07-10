#!/usr/bin/env python3


import sys
import os
from datetime import datetime
from models import Task, TaskStatus, Priority
from storage import TaskStorage
from utils import Colors, TaskDisplay, validate_input, confirm_action

class TaskFlow:
    """Main application class with all functionality"""
    
    def __init__(self):
        """Initialize the application"""
        self.storage = TaskStorage()
        self.tasks = []
        self.load_data()
        self.show_welcome()
    
    def load_data(self):
        """Load tasks from storage"""
        self.tasks = self.storage.load_tasks()
    
    def save_data(self):
        """Save tasks to storage"""
        success = self.storage.save_tasks(self.tasks)
        if success:
            print(f"{Colors.GREEN}✅ Tasks saved successfully!{Colors.END}")
        else:
            print(f"{Colors.RED}❌ Error saving tasks!{Colors.END}")
    
    def show_welcome(self):
        """Display welcome message"""
        print(f"{Colors.HEADER}{Colors.BOLD}")
        print("╔════════════════════════════════════════════════════════════════╗")
        print("║  🚀  TASKFLOW - Task Management System                         ║")
        print("║  ✨  By Keatlegile - Code like a boss, manage like a pro       ║")
        print("║  📊                                                            ║")
        print("╚════════════════════════════════════════════════════════════════╝")
        print(f"{Colors.END}")
        print(f"{Colors.CYAN}📌 {len(self.tasks)} tasks loaded. Let's get organised!{Colors.END}\n")
    
    def main_menu(self):
        """Display main menu and handle user choices"""
        while True:
            self._show_menu()
            choice = input(f"{Colors.BOLD}Select option: {Colors.END}").strip()
            
            if choice == '1':
                self.create_task()
            elif choice == '2':
                self.view_tasks()
            elif choice == '3':
                self.update_task()
            elif choice == '4':
                self.delete_task()
            elif choice == '5':
                self.search_tasks()
            elif choice == '6':
                self.show_statistics()
            elif choice == '7':
                self.export_tasks()
            elif choice == '8':
                if confirm_action("Are you sure you want to exit?"):
                    self.save_data()
                    print(f"{Colors.GREEN}👋 See you later! Keep being productive!{Colors.END}")
                    break
            else:
                print(f"{Colors.RED}❌ Invalid option. Please choose 1-8.{Colors.END}")
    
    def _show_menu(self):
        """Display main menu"""
        print(f"\n{Colors.BOLD}╔══ MAIN MENU ═══════════════════════════════════════════════════╗{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}1.{Colors.END} ✨ Create New Task                           {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}2.{Colors.END} 📋 View All Tasks                          {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}3.{Colors.END} 🔄 Update Task Status                     {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}4.{Colors.END} 🗑️  Delete Task                             {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}5.{Colors.END} 🔍 Search Tasks                           {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}6.{Colors.END} 📊 Show Statistics                        {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}7.{Colors.END} 💾 Export Tasks to File                   {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}║{Colors.END} {Colors.CYAN}8.{Colors.END} 🚪 Exit                                     {Colors.BOLD}║{Colors.END}")
        print(f"{Colors.BOLD}╚═════════════════════════════════════════════════════════════╝{Colors.END}")
    
    def create_task(self):
        """Create a new task with user input"""
        print(f"\n{Colors.HEADER}✨ CREATE NEW TASK{Colors.END}")
        print("─" * 40)
        
        
        title = validate_input("📝 Enter task title: ", 
                              lambda x: len(x.strip()) > 0, 
                              "Title cannot be empty!")
        
        description = input("📄 Enter description (optional): ").strip()
        
        
        print("\nPriority levels:")
        print("  ⚪ 1. Low")
        print("  🟡 2. Medium (default)")
        print("  🟠 3. High")
        print("  🔴 4. Urgent")
        
        priority_choice = input("🎯 Select priority (1-4, default 2): ").strip()
        priority_map = {"1": Priority.LOW, "2": Priority.MEDIUM, 
                       "3": Priority.HIGH, "4": Priority.URGENT}
        priority = priority_map.get(priority_choice, Priority.MEDIUM)
        
       
        print("\nStatus options:")
        print("  ⏳ 1. Pending")
        print("  🔄 2. In Progress")
        print("  ✅ 3. Completed")
        
        status_choice = input("📊 Select status (1-3, default 1): ").strip()
        status_map = {"1": TaskStatus.PENDING, "2": TaskStatus.IN_PROGRESS, 
                     "3": TaskStatus.COMPLETED}
        status = status_map.get(status_choice, TaskStatus.PENDING)
        
        
        due_date = input("📅 Due date (YYYY-MM-DD, optional): ").strip()
        if due_date and len(due_date) == 10:
            try:
                datetime.fromisoformat(due_date)
            except ValueError:
                print(f"{Colors.YELLOW}⚠️ Invalid date format. Skipping due date.{Colors.END}")
                due_date = None
        else:
            due_date = None
        
        
        try:
            task = Task(title, description, priority, status, due_date)
            self.tasks.append(task)
            self.save_data()
            print(f"\n{Colors.GREEN}✅ Task created successfully!{Colors.END}")
            print(TaskDisplay.format_task(task))
        except Exception as e:
            print(f"{Colors.RED}❌ Error creating task: {e}{Colors.END}")
    
    def view_tasks(self):
        """Display tasks with filtering options"""
        if not self.tasks:
            print(f"{Colors.YELLOW}📭 No tasks found!{Colors.END}")
            return
        
        print(f"\n{Colors.HEADER}📋 ALL TASKS ({len(self.tasks)}){Colors.END}")
        
        # Filter options
        print("\nFilter by:")
        print("  1. All tasks")
        print("  2. Pending")
        print("  3. In Progress")
        print("  4. Completed")
        print("  5. High Priority")
        print("  6. Urgent")
        
        filter_choice = input("Select filter (1-6, default 1): ").strip()
        
        filtered_tasks = self._filter_tasks(filter_choice)
        
        if filtered_tasks:
            TaskDisplay.list_tasks(filtered_tasks)
            
            
            if confirm_action("View full details of a task?"):
                task_id = input("Enter task ID: ").strip()
                task = self._find_task(task_id)
                if task:
                    print("\n" + TaskDisplay.format_task(task))
                else:
                    print(f"{Colors.RED}❌ Task not found!{Colors.END}")
        else:
            print(f"{Colors.YELLOW}📭 No tasks match the filter.{Colors.END}")
    
    def _filter_tasks(self, filter_choice):
        """Filter tasks based on user choice"""
        if filter_choice == '2':
            return [t for t in self.tasks if t.status == TaskStatus.PENDING]
        elif filter_choice == '3':
            return [t for t in self.tasks if t.status == TaskStatus.IN_PROGRESS]
        elif filter_choice == '4':
            return [t for t in self.tasks if t.status == TaskStatus.COMPLETED]
        elif filter_choice == '5':
            return [t for t in self.tasks if t.priority == Priority.HIGH]
        elif filter_choice == '6':
            return [t for t in self.tasks if t.priority == Priority.URGENT]
        else:
            return self.tasks
    
    def update_task(self):
        """Update task status"""
        if not self.tasks:
            print(f"{Colors.YELLOW}📭 No tasks to update.{Colors.END}")
            return
        
        print(f"\n{Colors.HEADER}🔄 UPDATE TASK STATUS{Colors.END}")
        TaskDisplay.list_tasks(self.tasks)
        
        task_id = input("\nEnter task ID to update: ").strip()
        task = self._find_task(task_id)
        
        if not task:
            print(f"{Colors.RED}❌ Task not found!{Colors.END}")
            return
        
        print(f"\nCurrent status: {task.status.value}")
        print("New status options:")
        print("  ⏳ 1. Pending")
        print("  🔄 2. In Progress")
        print("  ✅ 3. Completed")
        
        status_choice = input("Select new status (1-3): ").strip()
        status_map = {"1": TaskStatus.PENDING, "2": TaskStatus.IN_PROGRESS, 
                     "3": TaskStatus.COMPLETED}
        new_status = status_map.get(status_choice)
        
        if not new_status:
            print(f"{Colors.RED}❌ Invalid status choice.{Colors.END}")
            return
        
        task.update(status=new_status)
        self.save_data()
        print(f"{Colors.GREEN}✅ Task status updated!{Colors.END}")
        print(TaskDisplay.format_task(task))
    
    def delete_task(self):
        """Delete a task"""
        if not self.tasks:
            print(f"{Colors.YELLOW}📭 No tasks to delete.{Colors.END}")
            return
        
        print(f"\n{Colors.HEADER}🗑️ DELETE TASK{Colors.END}")
        TaskDisplay.list_tasks(self.tasks)
        
        task_id = input("\nEnter task ID to delete: ").strip()
        task = self._find_task(task_id)
        
        if not task:
            print(f"{Colors.RED}❌ Task not found!{Colors.END}")
            return
        
        print("\n" + TaskDisplay.format_task(task))
        if confirm_action(f"Delete task '{task.title}'?"):
            self.tasks.remove(task)
            self.save_data()
            print(f"{Colors.GREEN}✅ Task deleted successfully!{Colors.END}")
    
    def search_tasks(self):
        """Search for tasks by keyword"""
        if not self.tasks:
            print(f"{Colors.YELLOW}📭 No tasks to search.{Colors.END}")
            return
        
        print(f"\n{Colors.HEADER}🔍 SEARCH TASKS{Colors.END}")
        keyword = input("Enter search keyword: ").strip().lower()
        
        if not keyword:
            print(f"{Colors.YELLOW}⚠️ Please enter a search term.{Colors.END}")
            return
        
        results = [t for t in self.tasks if keyword in t.title.lower() or 
                  keyword in t.description.lower()]
        
        if results:
            print(f"\n{Colors.GREEN}Found {len(results)} tasks:{Colors.END}")
            TaskDisplay.list_tasks(results)
        else:
            print(f"{Colors.YELLOW}🔍 No tasks found matching '{keyword}'{Colors.END}")
    
    def show_statistics(self):
        """Display task statistics"""
        if not self.tasks:
            print(f"{Colors.YELLOW}📊 No tasks to analyze. Create some first!{Colors.END}")
            return
        
        total = len(self.tasks)
        pending = len([t for t in self.tasks if t.status == TaskStatus.PENDING])
        in_progress = len([t for t in self.tasks if t.status == TaskStatus.IN_PROGRESS])
        completed = len([t for t in self.tasks if t.status == TaskStatus.COMPLETED])
        
        
        low = len([t for t in self.tasks if t.priority == Priority.LOW])
        medium = len([t for t in self.tasks if t.priority == Priority.MEDIUM])
        high = len([t for t in self.tasks if t.priority == Priority.HIGH])
        urgent = len([t for t in self.tasks if t.priority == Priority.URGENT])
        
        print(f"\n{Colors.HEADER}{Colors.BOLD}📊 TASK STATISTICS{Colors.END}")
        print("─" * 50)
        print(f"📌 Total Tasks:     {Colors.BOLD}{total}{Colors.END}")
        print(f"{Colors.YELLOW}⏳ Pending:        {pending} ({self._percentage(pending, total)}%){Colors.END}")
        print(f"{Colors.CYAN}🔄 In Progress:    {in_progress} ({self._percentage(in_progress, total)}%){Colors.END}")
        print(f"{Colors.GREEN}✅ Completed:      {completed} ({self._percentage(completed, total)}%){Colors.END}")
        
        print(f"\n{Colors.BOLD}Priority Distribution:{Colors.END}")
        print(f"⚪ Low:           {low} ({self._percentage(low, total)}%)")
        print(f"🟡 Medium:        {medium} ({self._percentage(medium, total)}%)")
        print(f"🟠 High:          {high} ({self._percentage(high, total)}%)")
        print(f"🔴 Urgent:        {urgent} ({self._percentage(urgent, total)}%)")
        
    
        if total > 0:
            completion_rate = (completed / total) * 100
            in_progress_rate = (in_progress / total) * 100 * 0.5  # Half credit for progress
            productivity_score = min(100, completion_rate + in_progress_rate)
            
            print(f"\n{Colors.BOLD}🎯 Productivity Score: {Colors.END}", end="")
            if productivity_score >= 80:
                print(f"{Colors.GREEN}🌟 Excellent! ({productivity_score:.1f}%){Colors.END}")
            elif productivity_score >= 60:
                print(f"{Colors.BLUE}👍 Good! ({productivity_score:.1f}%){Colors.END}")
            elif productivity_score >= 40:
                print(f"{Colors.YELLOW}📈 On track! ({productivity_score:.1f}%){Colors.END}")
            else:
                print(f"{Colors.RED}⏰ Needs attention! ({productivity_score:.1f}%){Colors.END}")
    
    def _percentage(self, part, total):
        """Calculate percentage"""
        if total == 0:
            return 0
        return round((part / total) * 100, 1)
    
    def export_tasks(self):
        """Export tasks to a text file"""
        if not self.tasks:
            print(f"{Colors.YELLOW}📭 No tasks to export.{Colors.END}")
            return
        
        filename = f"task_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        try:
            with open(filename, 'w') as f:
                f.write("TASKFLOW - Task Export\n")
                f.write("=" * 60 + "\n")
                f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total tasks: {len(self.tasks)}\n")
                f.write("=" * 60 + "\n\n")
                
                for task in self.tasks:
                    f.write(f"ID: {task.id}\n")
                    f.write(f"Title: {task.title}\n")
                    f.write(f"Status: {task.status.value.upper()}\n")
                    f.write(f"Priority: {task.priority.name}\n")
                    if task.description:
                        f.write(f"Description: {task.description}\n")
                    if task.due_date:
                        f.write(f"Due Date: {task.due_date}\n")
                    f.write(f"Created: {task.created_at}\n")
                    f.write("-" * 40 + "\n\n")
            
            print(f"{Colors.GREEN}✅ Tasks exported to: {filename}{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}❌ Error exporting tasks: {e}{Colors.END}")
    
    def _find_task(self, task_id):
        """Find a task by ID"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

def main():
    """Application entry point"""
    try:
        app = TaskFlow()
        app.main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠️ Interrupted. Saving data...{Colors.END}")
        app.save_data()
        print(f"{Colors.GREEN}👋 Goodbye!{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}❌ Unexpected error: {e}{Colors.END}")
        sys.exit(1)

if __name__ == "__main__":
    main()
