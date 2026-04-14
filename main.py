import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkcalendar import Calendar
import json
import os
from datetime import datetime, timedelta
import math
import threading
import time
from plyer import notification
from tkinter import font

class ThemeManager:
    """Class to manage application theming and colors"""
    # Color palette
    PRIMARY = "#3498db"       # Blue
    SECONDARY = "#2ecc71"     # Green
    ACCENT = "#e74c3c"        # Red
    BACKGROUND = "#f5f6fa"    # Light gray
    TEXT = "#2c3e50"          # Dark blue
    
    # Priority colors
    PRIORITY_HIGH = "#e74c3c"  # Red
    PRIORITY_MEDIUM = "#f39c12"  # Orange
    PRIORITY_LOW = "#2ecc71"  # Green
    
    # Other colors
    COMPLETED = "#27ae60"  # Darker green
    INCOMPLETE = "#7f8c8d"  # Gray
    TIMER_WORK = "#3498db"  # Blue
    TIMER_BREAK = "#2ecc71"  # Green
    TIMER_PAUSED = "#f39c12"  # Orange
    
    @staticmethod
    def configure_styles(root):
        """Configure ttk styles for the application"""
        style = ttk.Style(root)
        
        # Create custom fonts
        default_font = font.nametofont("TkDefaultFont")
        default_font.configure(family="Arial", size=10)
        heading_font = font.Font(family="Arial", size=12, weight="bold")
        
        # Configure ttk theme
        style.theme_use('clam')  # Use clam theme as base
        
        # Configure frame styles
        style.configure("TFrame", background=ThemeManager.BACKGROUND)
        style.configure("TLabelframe", background=ThemeManager.BACKGROUND, foreground=ThemeManager.TEXT)
        style.configure("TLabelframe.Label", background=ThemeManager.BACKGROUND, foreground=ThemeManager.TEXT, font=heading_font)
        
        # Configure button styles
        style.configure("TButton", background=ThemeManager.PRIMARY, foreground="white", font=default_font)
        style.map("TButton", 
                 background=[('active', ThemeManager.SECONDARY), ('pressed', ThemeManager.SECONDARY)],
                 foreground=[('active', 'white'), ('pressed', 'white')])
        
        # Primary action button
        style.configure("Action.TButton", background=ThemeManager.SECONDARY, foreground="white")
        style.map("Action.TButton", 
                 background=[('active', "#27ae60"), ('pressed', "#27ae60")])
        
        # Accent button (for delete, etc.)
        style.configure("Accent.TButton", background=ThemeManager.ACCENT, foreground="white")
        style.map("Accent.TButton", 
                 background=[('active', "#c0392b"), ('pressed', "#c0392b")])
        
        # Configure label styles
        style.configure("TLabel", background=ThemeManager.BACKGROUND, foreground=ThemeManager.TEXT, font=default_font)
        
        # Configure entry styles
        style.configure("TEntry", fieldbackground="white", font=default_font)
        style.map("TEntry", 
                 fieldbackground=[('focus', "white")],
                 bordercolor=[('focus', ThemeManager.PRIMARY)])
        
        # Configure treeview styles
        style.configure("Treeview", 
                       background="white", 
                       foreground=ThemeManager.TEXT, 
                       rowheight=25, 
                       fieldbackground="white",
                       font=default_font)
        style.configure("Treeview.Heading", 
                       background=ThemeManager.PRIMARY, 
                       foreground="white", 
                       font=heading_font)
        style.map("Treeview", 
                 background=[('selected', ThemeManager.PRIMARY)],
                 foreground=[('selected', "white")])
        
        # Configure radio button styles
        style.configure("TRadiobutton", background=ThemeManager.BACKGROUND, foreground=ThemeManager.TEXT, font=default_font)
        
        # Configure checkbutton styles
        style.configure("TCheckbutton", background=ThemeManager.BACKGROUND, foreground=ThemeManager.TEXT, font=default_font)
        
        # Configure spinbox styles
        style.configure("TSpinbox", fieldbackground="white", font=default_font)
        
        # Configure progress bar styles (for timer)
        style.configure("Timer.Horizontal.TProgressbar", 
                       background=ThemeManager.TIMER_WORK, 
                       troughcolor="#e0e0e0")
        
        # Configure special labels
        style.configure("Timer.TLabel", 
                       font=font.Font(family="Arial", size=18, weight="bold"),
                       foreground=ThemeManager.TIMER_WORK,
                       background=ThemeManager.BACKGROUND)
        
        style.configure("Stats.TLabel", 
                       font=font.Font(family="Arial", size=10, weight="bold"),
                       foreground=ThemeManager.PRIMARY,
                       background=ThemeManager.BACKGROUND)
        
        # Configure panedwindow styles
        style.configure("TPanedwindow", background=ThemeManager.BACKGROUND)

class StudyTask:
    def __init__(self, title, description, date, duration, priority):
        self.title = title
        self.description = description
        self.date = date
        self.duration = duration  # in minutes
        self.priority = priority  # 1-3 (high, medium, low)
        self.completed = False
        
        # Spaced repetition properties
        self.is_repeatable = False
        self.repetition_number = 0
        self.easiness_factor = 2.5
        self.interval = 0
        self.next_review_date = ""
        self.last_review_quality = 0
    
    def to_dict(self):
        return {
            "title": self.title,
            "description": self.description,
            "date": self.date,
            "duration": self.duration,
            "priority": self.priority,
            "completed": self.completed,
            "is_repeatable": self.is_repeatable,
            "repetition_number": self.repetition_number,
            "easiness_factor": self.easiness_factor,
            "interval": self.interval,
            "next_review_date": self.next_review_date,
            "last_review_quality": self.last_review_quality
        }
    
    @classmethod
    def from_dict(cls, data):
        task = cls(
            data["title"],
            data["description"],
            data["date"],
            data["duration"],
            data["priority"]
        )
        task.completed = data.get("completed", False)
        task.is_repeatable = data.get("is_repeatable", False)
        task.repetition_number = data.get("repetition_number", 0)
        task.easiness_factor = data.get("easiness_factor", 2.5)
        task.interval = data.get("interval", 0)
        task.next_review_date = data.get("next_review_date", "")
        task.last_review_quality = data.get("last_review_quality", 0)
        return task
        
    def calculate_next_review(self, quality):
        """
        Implements the SuperMemo 2 algorithm to calculate the next review date
        quality: 0-5 scale (0=worst, 5=perfect)
        """
        # Save quality rating
        self.last_review_quality = quality
        
        # If quality < 3, start over
        if quality < 3:
            self.repetition_number = 0
            self.interval = 1
        else:
            # Update easiness factor
            self.easiness_factor = max(1.3, self.easiness_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
            
            # Update interval
            if self.repetition_number == 0:
                self.interval = 1
            elif self.repetition_number == 1:
                self.interval = 6
            else:
                self.interval = math.ceil(self.interval * self.easiness_factor)
                
            self.repetition_number += 1
        
        # Calculate next review date
        today = datetime.strptime(self.date, "%m/%d/%y")
        next_review = today + timedelta(days=self.interval)
        self.next_review_date = next_review.strftime("%m/%d/%y")
        
        return self.next_review_date

class PomodoroTimer:
    """Class to handle Pomodoro timer functionality"""
    def __init__(self, callback=None):
        # Timer settings
        self.work_minutes = 25
        self.short_break_minutes = 5
        self.long_break_minutes = 15
        self.pomodoro_count = 0
        self.long_break_after = 4  # Long break after 4 pomodoros
        
        # Timer state
        self.running = False
        self.paused = False
        self.is_work_period = True
        self.remaining_seconds = self.work_minutes * 60
        self.timer_thread = None
        self.callback = callback
        
    def start_timer(self):
        """Start the timer if it's not already running"""
        if not self.running:
            self.running = True
            self.paused = False
            self.timer_thread = threading.Thread(target=self._timer_loop)
            self.timer_thread.daemon = True
            self.timer_thread.start()
    
    def pause_timer(self):
        """Pause the timer"""
        self.paused = not self.paused
        return not self.paused  # Return True if resumed, False if paused
    
    def reset_timer(self):
        """Reset the timer to its initial state"""
        self.running = False
        self.paused = False
        self.is_work_period = True
        self.remaining_seconds = self.work_minutes * 60
        if self.callback:
            self.callback(self.format_time(), self.is_work_period, True)
    
    def _timer_loop(self):
        """Main timer loop running in a separate thread"""
        while self.running and self.remaining_seconds >= 0:
            if not self.paused:
                # Update the UI
                if self.callback:
                    self.callback(self.format_time(), self.is_work_period, False)
                
                # Check if timer completed
                if self.remaining_seconds == 0:
                    self._period_completed()
                    
                # Wait for 1 second
                time.sleep(1)
                self.remaining_seconds -= 1
            else:
                # If paused, just wait
                time.sleep(0.1)
    
    def _period_completed(self):
        """Handle completion of a work or break period"""
        # Send notification
        title = "Work Period Completed!" if self.is_work_period else "Break Time Over!"
        message = "Time to take a break!" if self.is_work_period else "Back to work!"
        self._send_notification(title, message)
        
        # Update state
        if self.is_work_period:
            self.pomodoro_count += 1
            # Determine if it should be a long break
            if self.pomodoro_count % self.long_break_after == 0:
                self.remaining_seconds = self.long_break_minutes * 60
                message = f"Take a longer break ({self.long_break_minutes} minutes)"
            else:
                self.remaining_seconds = self.short_break_minutes * 60
                message = f"Take a short break ({self.short_break_minutes} minutes)"
        else:
            # Start a new work period
            self.remaining_seconds = self.work_minutes * 60
            message = f"Starting work period ({self.work_minutes} minutes)"
        
        self.is_work_period = not self.is_work_period
        
        # Send notification about the next period
        self._send_notification("Next Period", message)
    
    def _send_notification(self, title, message):
        """Send a desktop notification"""
        try:
            notification.notify(
                title=title,
                message=message,
                app_name="Smart Study Scheduler",
                timeout=10
            )
        except Exception as e:
            print(f"Notification error: {e}")
    
    def format_time(self):
        """Format the remaining time as MM:SS"""
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        return f"{minutes:02d}:{seconds:02d}"
    
    def get_status(self):
        """Get the current timer status"""
        status = "Working" if self.is_work_period else "Break"
        if self.paused:
            status += " (Paused)"
        return status

class SmartStudyScheduler:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Study Scheduler")
        self.root.geometry("1000x650")
        self.root.configure(bg=ThemeManager.BACKGROUND)
        
        # Create logo
        self.create_logo()
        
        # Apply theme styles
        ThemeManager.configure_styles(root)
    
    def create_logo(self):
        """Setup window title and icon"""
        # Just set a window title - no custom icon
        self.root.title("Smart Study Scheduler")
        try:
            # Set window icon if on specific platforms
            if os.name == 'nt':  # Windows
                self.root.iconbitmap(default='')
        except Exception as e:
            print(f"Could not set window icon: {e}")
            # Not critical, application will still run
        # Apply theme styles
        ThemeManager.configure_styles(root)
        
        # Data storage
        self.tasks = []
        self.data_file = "study_tasks.json"
        self.load_tasks()
        
        # Create main frames
        self.create_widgets()
        
    def create_header_with_logo(self):
        """Create a header with the application logo and title"""
        header_frame = ttk.Frame(self.root, padding="10")
        header_frame.pack(fill=tk.X, padx=10, pady=5)
        
        try:
            # Create canvas for logo
            logo_canvas = tk.Canvas(
                header_frame,
                width=60, 
                height=60, 
                bg=ThemeManager.BACKGROUND,
                highlightthickness=0
            )
            logo_canvas.pack(side=tk.LEFT, padx=10)
            
            # Draw circular background
            logo_canvas.create_oval(
                5, 5, 55, 55, 
                fill=ThemeManager.PRIMARY,
                outline=ThemeManager.SECONDARY,
                width=2
            )
            
            # Draw "SSS" text (Smart Study Scheduler)
            logo_canvas.create_text(
                30, 30,  # Center position
                text="SSS",
                fill="white",
                font=("Arial", 20, "bold")
            )
        except Exception as e:
            print(f"Could not create logo canvas: {e}")
            # Continue without the logo
        
        # Create title label with custom font
        title_font = font.Font(family="Arial", size=18, weight="bold")
        title_label = ttk.Label(
            header_frame, 
            text="Smart Study Scheduler", 
            font=title_font, 
            foreground=ThemeManager.PRIMARY,
            background=ThemeManager.BACKGROUND
        )
        title_label.pack(side=tk.LEFT, padx=10)
        
        # Create subtitle with custom font
        subtitle_font = font.Font(family="Arial", size=12, slant="italic")
        subtitle_label = ttk.Label(
            header_frame, 
            text="Organize your studies efficiently", 
            font=subtitle_font,
            foreground=ThemeManager.SECONDARY,
            background=ThemeManager.BACKGROUND
        )
        subtitle_label.pack(side=tk.LEFT, padx=20)
    
    def create_widgets(self):
        # Create header with logo
        self.create_header_with_logo()
        # Create main container with two frames
        self.main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left frame for calendar and adding tasks
        self.left_frame = ttk.Frame(self.main_container, padding="10")
        self.main_container.add(self.left_frame, weight=1)
        
        # Right frame for task list and details
        self.right_frame = ttk.Frame(self.main_container, padding="10")
        self.main_container.add(self.right_frame, weight=1)
        
        # Set up the calendar
        self.setup_calendar()
        
        # Set up task input form
        self.setup_task_form()
        
        # Bottom frame for statistics
        self.bottom_frame = ttk.Frame(self.root, padding="10")
        self.bottom_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.setup_stats_panel()
        
        # Set up task list display
        self.setup_task_list()
        
        # Set up Pomodoro timer
        self.setup_pomodoro_timer()
        
    def setup_calendar(self):
        # Calendar frame
        calendar_frame = ttk.LabelFrame(self.left_frame, text="Study Calendar", padding="10")
        calendar_frame.pack(fill=tk.BOTH, expand=True)
        
        # Calendar widget with custom colors
        self.calendar = Calendar(calendar_frame, selectmode="day", 
                               year=datetime.now().year, 
                               month=datetime.now().month,
                               day=datetime.now().day,
                               background=ThemeManager.BACKGROUND,
                               foreground=ThemeManager.TEXT,
                               bordercolor=ThemeManager.PRIMARY,
                               headersbackground=ThemeManager.PRIMARY,
                               headersforeground="white",
                               selectbackground=ThemeManager.SECONDARY,
                               selectforeground="white",
                               normalbackground="white",
                               normalforeground=ThemeManager.TEXT,
                               weekendbackground="#f4f4f4",
                               weekendforeground=ThemeManager.TEXT,
                               othermonthbackground="#f9f9f9",
                               othermonthforeground="#cccccc")
        self.calendar.pack(fill=tk.BOTH, expand=True)
        self.calendar.bind("<<CalendarSelected>>", self.on_date_selected)
        
    def setup_task_form(self):
        # Task input form
        form_frame = ttk.LabelFrame(self.left_frame, text="Add New Study Task", padding="10")
        form_frame.pack(fill=tk.X, pady=10)
        
        # Task title
        ttk.Label(form_frame, text="Title:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.title_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.title_var, width=30).grid(row=0, column=1, columnspan=2, sticky=tk.W+tk.E, pady=5)
        
        # Task description
        ttk.Label(form_frame, text="Description:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.desc_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.desc_var, width=30).grid(row=1, column=1, columnspan=2, sticky=tk.W+tk.E, pady=5)
        
        # Duration
        ttk.Label(form_frame, text="Duration (min):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.duration_var = tk.IntVar(value=30)
        ttk.Spinbox(form_frame, from_=5, to=240, increment=5, textvariable=self.duration_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Priority
        ttk.Label(form_frame, text="Priority:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.priority_var = tk.IntVar(value=2)
        priority_frame = ttk.Frame(form_frame)
        priority_frame.grid(row=3, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(priority_frame, text="High", variable=self.priority_var, value=1).pack(side=tk.LEFT)
        ttk.Radiobutton(priority_frame, text="Medium", variable=self.priority_var, value=2).pack(side=tk.LEFT)
        ttk.Radiobutton(priority_frame, text="Low", variable=self.priority_var, value=3).pack(side=tk.LEFT)
        
        # Spaced Repetition checkbox
        self.repeatable_var = tk.BooleanVar(value=False)
        ttk.Label(form_frame, text="Spaced Repetition:").grid(row=4, column=0, sticky=tk.W, pady=5)
        ttk.Checkbutton(form_frame, text="Enable", variable=self.repeatable_var).grid(row=4, column=1, sticky=tk.W, pady=5)
        
        # Add button with action styling
        ttk.Button(form_frame, text="Add Task", command=self.add_task, style="Action.TButton").grid(row=5, column=0, columnspan=3, pady=10)
        
    def setup_task_list(self):
        # Task list display
        task_frame = ttk.LabelFrame(self.right_frame, text="Tasks", padding="10")
        task_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create Treeview for tasks
        columns = ('title', 'date', 'duration', 'priority', 'completed', 'spaced', 'next_review')
        self.task_tree = ttk.Treeview(task_frame, columns=columns, show='headings')
        
        # Define headings
        self.task_tree.heading('title', text='Title')
        self.task_tree.heading('date', text='Date')
        self.task_tree.heading('duration', text='Duration (min)')
        self.task_tree.heading('priority', text='Priority')
        self.task_tree.heading('completed', text='Completed')
        self.task_tree.heading('spaced', text='Repeatable')
        self.task_tree.heading('next_review', text='Next Review')
        
        # Define columns
        self.task_tree.column('title', width=150)
        self.task_tree.column('date', width=100)
        self.task_tree.column('duration', width=80)
        self.task_tree.column('priority', width=60)
        self.task_tree.column('completed', width=80)
        self.task_tree.column('spaced', width=80)
        self.task_tree.column('next_review', width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(task_frame, orient=tk.VERTICAL, command=self.task_tree.yview)
        self.task_tree.configure(yscroll=scrollbar.set)
        
        # Pack widgets
        self.task_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind double-click for editing task
        self.task_tree.bind("<Double-1>", self.edit_task)
        
        # Button frame
        button_frame = ttk.Frame(self.right_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # Buttons for task operations with appropriate styling
        ttk.Button(button_frame, text="Mark Complete", command=self.mark_task_complete, style="Action.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete Task", command=self.delete_task, style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Rate & Review", command=self.rate_review_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Show Due Reviews", command=self.show_due_reviews).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Start Pomodoro", command=self.start_task_timer, style="Action.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.refresh_task_list).pack(side=tk.RIGHT, padx=5)
        
        # Load initial tasks
        self.refresh_task_list()
    
    def setup_stats_panel(self):
        # Statistics panel
        stats_frame = ttk.LabelFrame(self.bottom_frame, text="Study Statistics", padding="10")
        stats_frame.pack(fill=tk.X)
        
        # Stats display
        self.total_tasks_var = tk.StringVar(value="Total Tasks: 0")
        self.completed_tasks_var = tk.StringVar(value="Completed: 0")
        self.total_hours_var = tk.StringVar(value="Total Study Hours: 0")
        self.reviews_due_var = tk.StringVar(value="Reviews Due: 0")
        
        ttk.Label(stats_frame, textvariable=self.total_tasks_var, style="Stats.TLabel").pack(side=tk.LEFT, padx=20)
        ttk.Label(stats_frame, textvariable=self.completed_tasks_var, style="Stats.TLabel").pack(side=tk.LEFT, padx=20)
        ttk.Label(stats_frame, textvariable=self.total_hours_var, style="Stats.TLabel").pack(side=tk.LEFT, padx=20)
        ttk.Label(stats_frame, textvariable=self.reviews_due_var, style="Stats.TLabel").pack(side=tk.LEFT, padx=20)
        
        self.update_stats()
    
    def setup_pomodoro_timer(self):
        """Set up the Pomodoro timer panel"""
        # Create timer frame
        timer_frame = ttk.LabelFrame(self.bottom_frame, text="Pomodoro Timer", padding="10")
        timer_frame.pack(fill=tk.X, pady=10)
        
        # Timer display
        self.timer_var = tk.StringVar(value="25:00")
        self.timer_status_var = tk.StringVar(value="Ready to start")
        self.active_task_var = tk.StringVar(value="No task selected")
        
        # Current task label
        ttk.Label(timer_frame, text="Current Task:").pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(timer_frame, textvariable=self.active_task_var, width=20, foreground=ThemeManager.PRIMARY).pack(side=tk.LEFT, padx=5)
        
        # Timer display with custom style
        self.timer_display = ttk.Label(timer_frame, textvariable=self.timer_var, style="Timer.TLabel")
        self.timer_display.pack(side=tk.LEFT, padx=20)
        
        # Create progress bar for visual timer
        self.timer_progress = ttk.Progressbar(timer_frame, orient=tk.HORIZONTAL, 
                                           length=200, mode='determinate', 
                                           style="Timer.Horizontal.TProgressbar")
        self.timer_progress.pack(side=tk.LEFT, padx=10)
        
        # Status display
        self.status_label = ttk.Label(timer_frame, textvariable=self.timer_status_var)
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        # Control buttons
        self.start_pause_btn = ttk.Button(timer_frame, text="Start", command=self.toggle_timer, style="Action.TButton")
        self.start_pause_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(timer_frame, text="Reset", command=self.reset_timer).pack(side=tk.LEFT, padx=5)
        
        # Initialize Pomodoro timer
        self.pomodoro = PomodoroTimer(callback=self.update_timer_display)
        self.active_task = None
    
    def on_date_selected(self, event):
        self.refresh_task_list()
    
    def add_task(self):
        # Validate input
        if not self.title_var.get().strip():
            messagebox.showerror("Error", "Task title cannot be empty!")
            return
        
        # Get selected date
        selected_date = self.calendar.get_date()
        
        # Create new task
        task = StudyTask(
            self.title_var.get(),
            self.desc_var.get(),
            selected_date,
            self.duration_var.get(),
            self.priority_var.get()
        )
        
        # Set spaced repetition flag
        task.is_repeatable = self.repeatable_var.get()
        
        # Add to list and save
        self.tasks.append(task)
        self.save_tasks()
        
        # Clear form
        self.title_var.set("")
        self.desc_var.set("")
        self.duration_var.set(30)
        self.priority_var.set(2)
        self.repeatable_var.set(False)
        
        # Refresh task list
        self.refresh_task_list()
        messagebox.showinfo("Success", f"Task '{task.title}' added successfully!")
    
    def edit_task(self, event):
        # Get selected item
        selected_item = self.task_tree.selection()
        if not selected_item:
            return
        
        # Get task index
        task_index = int(selected_item[0])
        task = self.tasks[task_index]
        
        # Create a dialog for editing
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Task")
        edit_window.geometry("400x300")
        edit_window.grab_set()  # Make window modal
        
        # Form elements
        ttk.Label(edit_window, text="Title:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        title_var = tk.StringVar(value=task.title)
        ttk.Entry(edit_window, textvariable=title_var, width=30).grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(edit_window, text="Description:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        desc_var = tk.StringVar(value=task.description)
        ttk.Entry(edit_window, textvariable=desc_var, width=30).grid(row=1, column=1, padx=10, pady=5)
        
        ttk.Label(edit_window, text="Date:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        date_var = tk.StringVar(value=task.date)
        ttk.Entry(edit_window, textvariable=date_var, width=30).grid(row=2, column=1, padx=10, pady=5)
        
        ttk.Label(edit_window, text="Duration (min):").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        duration_var = tk.IntVar(value=task.duration)
        ttk.Spinbox(edit_window, from_=5, to=240, increment=5, textvariable=duration_var).grid(row=3, column=1, padx=10, pady=5)
        
        ttk.Label(edit_window, text="Priority:").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        priority_var = tk.IntVar(value=task.priority)
        priority_frame = ttk.Frame(edit_window)
        priority_frame.grid(row=4, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Radiobutton(priority_frame, text="High", variable=priority_var, value=1).pack(side=tk.LEFT)
        ttk.Radiobutton(priority_frame, text="Medium", variable=priority_var, value=2).pack(side=tk.LEFT)
        ttk.Radiobutton(priority_frame, text="Low", variable=priority_var, value=3).pack(side=tk.LEFT)
        
        # Spaced Repetition
        ttk.Label(edit_window, text="Spaced Repetition:").grid(row=5, column=0, sticky=tk.W, padx=10, pady=5)
        repeatable_var = tk.BooleanVar(value=task.is_repeatable)
        ttk.Checkbutton(edit_window, text="Enable", variable=repeatable_var).grid(row=5, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Save function
        def save_changes():
            task.title = title_var.get()
            task.description = desc_var.get()
            task.date = date_var.get()
            task.duration = duration_var.get()
            task.priority = priority_var.get()
            task.is_repeatable = repeatable_var.get()
            self.save_tasks()
            self.refresh_task_list()
            edit_window.destroy()
            messagebox.showinfo("Success", "Task updated successfully!")
        
        # Buttons
        button_frame = ttk.Frame(edit_window)
        button_frame.grid(row=6, column=0, columnspan=2, pady=15)
        ttk.Button(button_frame, text="Save", command=save_changes, style="Action.TButton").pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Cancel", command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
    
    def mark_task_complete(self):
        selected_item = self.task_tree.selection()
        if not selected_item:
            messagebox.showinfo("Info", "Please select a task to mark as complete.")
            return
            
        task_index = int(selected_item[0])
        task = self.tasks[task_index]
        task.completed = not task.completed  # Toggle completion status
        
        # If it's a repeatable task and being marked complete, ask for quality rating
        if task.is_repeatable and task.completed:
            self.rate_review_task(task_index)
        else:
            self.save_tasks()
            self.refresh_task_list()
            
            status = "completed" if task.completed else "incomplete"
            messagebox.showinfo("Success", f"Task '{task.title}' marked as {status}.")
    
    def delete_task(self):
        selected_item = self.task_tree.selection()
        if not selected_item:
            messagebox.showinfo("Info", "Please select a task to delete.")
            return
            
        task_index = int(selected_item[0])
        task = self.tasks[task_index]
        
        # Confirm deletion
        confirm = messagebox.askyesno("Confirm", f"Are you sure you want to delete task '{task.title}'?")
        if confirm:
            del self.tasks[task_index]
            self.save_tasks()
            self.refresh_task_list()
            messagebox.showinfo("Success", "Task deleted successfully!")
    
    def refresh_task_list(self):
        # Clear current items
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        
        # Get selected date
        selected_date = self.calendar.get_date()
        
        # Add tasks for selected date
        for i, task in enumerate(self.tasks):
            if task.date == selected_date:
                # Convert priority number to text
                priority_text = {1: "High", 2: "Medium", 3: "Low"}.get(task.priority, "Medium")
                
                # Convert completed boolean to text
                completed_text = "Yes" if task.completed else "No"
                
                # Convert repeatable boolean to text
                repeatable_text = "Yes" if task.is_repeatable else "No"
                
                # Next review date (if applicable)
                next_review = task.next_review_date if task.is_repeatable else "-"
                
                # Insert with tag for priority-based coloring
                task_id = self.task_tree.insert('', tk.END, iid=str(i), values=(
                    task.title,
                    task.date,
                    task.duration,
                    priority_text,
                    completed_text,
                    repeatable_text,
                    next_review
                ))
                
                # Apply tag based on priority
                if task.priority == 1:  # High
                    self.task_tree.tag_configure('priority_high', foreground=ThemeManager.PRIORITY_HIGH)
                    self.task_tree.item(task_id, tags=('priority_high',))
                elif task.priority == 2:  # Medium
                    self.task_tree.tag_configure('priority_medium', foreground=ThemeManager.PRIORITY_MEDIUM)
                    self.task_tree.item(task_id, tags=('priority_medium',))
                else:  # Low
                    self.task_tree.tag_configure('priority_low', foreground=ThemeManager.PRIORITY_LOW)
                    self.task_tree.item(task_id, tags=('priority_low',))
                
                # If completed, add strikethrough or gray out
                if task.completed:
                    self.task_tree.tag_configure('completed', foreground=ThemeManager.COMPLETED)
                    current_tags = self.task_tree.item(task_id, 'tags')
                    self.task_tree.item(task_id, tags=current_tags + ('completed',))
        
        # Update statistics
        self.update_stats()
    
    def update_stats(self):
        total_tasks = len(self.tasks)
        completed_tasks = sum(1 for task in self.tasks if task.completed)
        total_minutes = sum(task.duration for task in self.tasks)
        total_hours = round(total_minutes / 60, 1)
        
        # Count due reviews
        today = datetime.now().strftime("%m/%d/%y")
        reviews_due = sum(1 for task in self.tasks if task.is_repeatable and 
                         task.next_review_date and task.next_review_date <= today)
        
        self.total_tasks_var.set(f"Total Tasks: {total_tasks}")
        self.completed_tasks_var.set(f"Completed: {completed_tasks}")
        self.total_hours_var.set(f"Total Study Hours: {total_hours}")
        self.reviews_due_var.set(f"Reviews Due: {reviews_due}")
    
    def load_tasks(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as file:
                    tasks_data = json.load(file)
                    self.tasks = [StudyTask.from_dict(task_data) for task_data in tasks_data]
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load tasks: {str(e)}")
                self.tasks = []
        else:
            self.tasks = []
    
    def save_tasks(self):
        try:
            tasks_data = [task.to_dict() for task in self.tasks]
            with open(self.data_file, 'w') as file:
                json.dump(tasks_data, file, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save tasks: {str(e)}")

    def rate_review_task(self, task_index=None):
        """Rate the quality of recall for spaced repetition tasks"""
        # If no task index provided, get from selection
        if task_index is None:
            selected_item = self.task_tree.selection()
            if not selected_item:
                messagebox.showinfo("Info", "Please select a task to review.")
                return
            task_index = int(selected_item[0])
        
        task = self.tasks[task_index]
        
        # Only allow rating repeatable tasks
        if not task.is_repeatable:
            messagebox.showinfo("Info", "Only spaced repetition tasks can be rated.")
            return
        
        # Create rating dialog
        rating_window = tk.Toplevel(self.root)
        rating_window.title("Rate Recall Quality")
        rating_window.geometry("400x250")
        rating_window.grab_set()
        
        ttk.Label(rating_window, text=f"Task: {task.title}", font=("Arial", 12, "bold")).pack(pady=10)
        ttk.Label(rating_window, text="How well did you remember this material?").pack(pady=5)
        
        # Rating descriptions
        descriptions = [
            "0 - Complete blackout, total failure to recall",
            "1 - Incorrect response, but upon seeing answer recognized it",
            "2 - Incorrect response, but correct upon seeing a hint",
            "3 - Correct response, but required significant effort to recall",
            "4 - Correct response, after some hesitation",
            "5 - Perfect recall, no hesitation"
        ]
        
        for desc in descriptions:
            ttk.Label(rating_window, text=desc).pack(anchor="w", padx=20)
        
        quality_var = tk.IntVar(value=3)
        ttk.Spinbox(rating_window, from_=0, to=5, textvariable=quality_var, width=5).pack(pady=10)
        
        def submit_rating():
            quality = quality_var.get()
            next_date = task.calculate_next_review(quality)
            
            self.save_tasks()
            self.refresh_task_list()
            rating_window.destroy()
            
            messagebox.showinfo("Success", 
                               f"Review recorded! Next review scheduled for {next_date}.")
        
        ttk.Button(rating_window, text="Submit Rating", command=submit_rating, style="Action.TButton").pack(pady=10)
    
    def show_due_reviews(self):
        """Show all tasks that are due for review today or earlier"""
        today = datetime.now().strftime("%m/%d/%y")
        
        # Clear current items
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        
        # Find and display due tasks
        due_found = False
        for i, task in enumerate(self.tasks):
            if task.is_repeatable and task.next_review_date and task.next_review_date <= today:
                due_found = True
                
                # Convert priority number to text
                priority_text = {1: "High", 2: "Medium", 3: "Low"}.get(task.priority, "Medium")
                
                # Convert completed boolean to text
                completed_text = "Yes" if task.completed else "No"
                
                self.task_tree.insert('', tk.END, iid=str(i), values=(
                    task.title,
                    task.date,
                    task.duration,
                    priority_text,
                    completed_text,
                    "Yes",  # is_repeatable
                    task.next_review_date
                ))
        
        if not due_found:
            messagebox.showinfo("Reviews", "No reviews are currently due.")
        else:
            messagebox.showinfo("Reviews", "Showing all tasks due for review.")
    
    def start_task_timer(self):
        """Start Pomodoro timer for the selected task"""
        selected_item = self.task_tree.selection()
        if not selected_item:
            messagebox.showinfo("Info", "Please select a task to start the timer.")
            return
            
        task_index = int(selected_item[0])
        task = self.tasks[task_index]
        
        # Reset the timer
        self.reset_timer()
        
        # Set the active task
        self.active_task = task
        self.active_task_var.set(task.title)
        
        # Start the timer
        self.pomodoro.start_timer()
        self.start_pause_btn.config(text="Pause")
        
        messagebox.showinfo("Pomodoro Started", 
                          f"Started Pomodoro timer for '{task.title}'.\n"
                          f"Work period: {self.pomodoro.work_minutes} minutes")
    
    def toggle_timer(self):
        """Toggle between start and pause for the timer"""
        if not self.active_task:
            messagebox.showinfo("Info", "Please select a task first.")
            return
            
        if not self.pomodoro.running:
            # Start the timer
            self.pomodoro.start_timer()
            self.start_pause_btn.config(text="Pause")
        else:
            # Pause/resume the timer
            is_running = self.pomodoro.pause_timer()
            self.start_pause_btn.config(text="Resume" if not is_running else "Pause")
    
    def reset_timer(self):
        """Reset the Pomodoro timer"""
        self.pomodoro.reset_timer()
        self.start_pause_btn.config(text="Start")
        self.active_task = None
        self.active_task_var.set("No task selected")
    
    def update_timer_display(self, time_str, is_work_period, is_reset):
        """Update the timer display (called by the PomodoroTimer)"""
        self.timer_var.set(time_str)
        
        # Update progress bar
        if not is_reset:
            total_seconds = self.pomodoro.work_minutes * 60 if is_work_period else \
                          (self.pomodoro.short_break_minutes * 60 if self.pomodoro.pomodoro_count % self.pomodoro.long_break_after != 0 
                           else self.pomodoro.long_break_minutes * 60)
            remaining = self.pomodoro.remaining_seconds
            progress = (total_seconds - remaining) / total_seconds * 100
            self.timer_progress['value'] = progress
        else:
            self.timer_progress['value'] = 0
        
        # Update style based on timer state
        timer_style = ttk.Style()
        if is_reset:
            self.timer_status_var.set("Ready to start")
            self.timer_display.configure(foreground=ThemeManager.PRIMARY)
            timer_style.configure("Timer.Horizontal.TProgressbar", background=ThemeManager.PRIMARY)
        else:
            if is_work_period:
                status = "Working" if not self.pomodoro.paused else "Working (Paused)"
                self.timer_display.configure(foreground=ThemeManager.TIMER_WORK)
                timer_style.configure("Timer.Horizontal.TProgressbar", background=ThemeManager.TIMER_WORK)
            else:
                status = "Break Time" if not self.pomodoro.paused else "Break Time (Paused)"
                self.timer_display.configure(foreground=ThemeManager.TIMER_BREAK)
                timer_style.configure("Timer.Horizontal.TProgressbar", background=ThemeManager.TIMER_BREAK)
                
            if self.pomodoro.paused:
                self.timer_display.configure(foreground=ThemeManager.TIMER_PAUSED)
                timer_style.configure("Timer.Horizontal.TProgressbar", background=ThemeManager.TIMER_PAUSED)
                
            self.timer_status_var.set(status)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartStudyScheduler(root)
    root.mainloop()
