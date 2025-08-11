#!/usr/bin/env python3
"""
System Cleaner GUI Application
Automatically cleans system files, temp files, and unused files on startup
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import subprocess
import threading
import os
import sys
import time
from datetime import datetime
import glob

class SystemCleanerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("System Cleaner - Auto Cleanup")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Set window icon and styling
        self.root.configure(bg='#2c3e50')
        
        # Variables
        self.is_cleaning = False
        self.sudo_password = None
        
        self.setup_ui()
        self.start_auto_cleanup()
        
    def setup_ui(self):
        """Set up the GUI interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="System Cleaner", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(1, weight=1)
        
        ttk.Label(status_frame, text="Status:").grid(row=0, column=0, sticky=tk.W)
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, 
                                     foreground="green")
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(status_frame, text="Last Cleanup:").grid(row=1, column=0, sticky=tk.W)
        self.last_cleanup_var = tk.StringVar(value="Never")
        ttk.Label(status_frame, textvariable=self.last_cleanup_var).grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        # Progress bar
        self.progress = ttk.Progressbar(status_frame, mode='indeterminate')
        self.progress.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Cleanup Log", padding="5")
        log_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=(0, 10))
        
        self.manual_clean_btn = ttk.Button(button_frame, text="Manual Cleanup", 
                                          command=self.start_manual_cleanup)
        self.manual_clean_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.auto_toggle_btn = ttk.Button(button_frame, text="Disable Auto Cleanup", 
                                         command=self.toggle_auto_cleanup)
        self.auto_toggle_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="Clear Log", 
                  command=self.clear_log).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="Exit", 
                  command=self.exit_app).pack(side=tk.RIGHT)
        
        # Auto cleanup settings
        self.auto_cleanup_enabled = True
        
    def log_message(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
    def clear_log(self):
        """Clear the log text area"""
        self.log_text.delete(1.0, tk.END)
        
    def get_sudo_password(self):
        """Prompt user for sudo password"""
        if self.sudo_password is None:
            password = simpledialog.askstring("Admin Password Required", 
                                             "Please enter your admin (sudo) password:", 
                                             show='*')
            if password:
                self.sudo_password = password
                return True
            else:
                messagebox.showwarning("Password Required", 
                                     "Admin password is required for system cleanup operations.")
                return False
        return True
        
    def run_sudo_command(self, command):
        """Run command with sudo using the user-provided password"""
        if not self.get_sudo_password():
            return False, "", "No password provided"
            
        try:
            # Use echo to pipe password to sudo
            full_command = f'echo "{self.sudo_password}" | sudo -S {command}'
            result = subprocess.run(full_command, shell=True, capture_output=True, 
                                   text=True, timeout=30)
            
            # If sudo fails due to wrong password, reset password and ask again
            if result.returncode == 1 and "incorrect password" in result.stderr.lower():
                self.sudo_password = None
                messagebox.showerror("Incorrect Password", 
                                   "The admin password was incorrect. Please try again.")
                return self.run_sudo_command(command)
            
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def cleanup_system(self):
        """Perform comprehensive system cleanup"""
        if self.is_cleaning:
            return
            
        self.is_cleaning = True
        self.status_var.set("Cleaning...")
        self.status_label.configure(foreground="orange")
        self.progress.start()
        self.manual_clean_btn.configure(state='disabled')
        
        try:
            self.log_message("Starting comprehensive system cleanup...")
            
            # 1. Clean package cache and unused packages
            self.log_message("Cleaning package cache...")
            success, stdout, stderr = self.run_sudo_command("apt-get clean")
            if success:
                self.log_message("✓ Package cache cleaned")
            else:
                self.log_message(f"✗ Failed to clean package cache: {stderr}")
            
            self.log_message("Removing unused packages...")
            success, stdout, stderr = self.run_sudo_command("apt-get autoremove -y")
            if success:
                self.log_message("✓ Unused packages removed")
            else:
                self.log_message(f"✗ Failed to remove unused packages: {stderr}")
            
            # 2. Clean temporary files
            temp_dirs = [
                "/tmp/*",
                "/var/tmp/*",
                f"{os.path.expanduser('~')}/.cache/*",
                f"{os.path.expanduser('~')}/.local/share/Trash/*",
                "/var/cache/apt/archives/*.deb"
            ]
            
            for temp_dir in temp_dirs:
                self.log_message(f"Cleaning {temp_dir}...")
                try:
                    if temp_dir.startswith("/var") or temp_dir.startswith("/tmp"):
                        success, _, stderr = self.run_sudo_command(f"rm -rf {temp_dir}")
                    else:
                        # User directories don't need sudo
                        result = subprocess.run(f"rm -rf {temp_dir}", shell=True, 
                                               capture_output=True, text=True)
                        success = result.returncode == 0
                        stderr = result.stderr
                    
                    if success:
                        self.log_message(f"✓ Cleaned {temp_dir}")
                    else:
                        self.log_message(f"✗ Failed to clean {temp_dir}: {stderr}")
                except Exception as e:
                    self.log_message(f"✗ Error cleaning {temp_dir}: {str(e)}")
            
            # 3. Clean browser caches
            browser_caches = [
                f"{os.path.expanduser('~')}/.cache/google-chrome/Default/Cache/*",
                f"{os.path.expanduser('~')}/.cache/chromium/Default/Cache/*",
                f"{os.path.expanduser('~')}/.mozilla/firefox/*/Cache/*",
                f"{os.path.expanduser('~')}/.cache/mozilla/firefox/*/cache2/*"
            ]
            
            for cache_dir in browser_caches:
                if os.path.exists(os.path.dirname(cache_dir)):
                    self.log_message(f"Cleaning browser cache: {cache_dir}")
                    try:
                        result = subprocess.run(f"rm -rf {cache_dir}", shell=True, 
                                               capture_output=True, text=True)
                        if result.returncode == 0:
                            self.log_message("✓ Browser cache cleaned")
                    except Exception as e:
                        self.log_message(f"✗ Error cleaning browser cache: {str(e)}")
            
            # 4. Clean log files
            self.log_message("Cleaning old log files...")
            log_commands = [
                "journalctl --vacuum-time=7d",
                "find /var/log -name '*.log' -mtime +7 -delete",
                "find /var/log -name '*.log.*' -delete"
            ]
            
            for cmd in log_commands:
                success, stdout, stderr = self.run_sudo_command(cmd)
                if success:
                    self.log_message(f"✓ Log cleanup completed: {cmd}")
                else:
                    self.log_message(f"✗ Log cleanup failed: {stderr}")
            
            # 5. Clean thumbnail cache
            thumbnail_cache = f"{os.path.expanduser('~')}/.cache/thumbnails"
            if os.path.exists(thumbnail_cache):
                self.log_message("Cleaning thumbnail cache...")
                try:
                    result = subprocess.run(f"rm -rf {thumbnail_cache}/*", shell=True, 
                                           capture_output=True, text=True)
                    if result.returncode == 0:
                        self.log_message("✓ Thumbnail cache cleaned")
                except Exception as e:
                    self.log_message(f"✗ Error cleaning thumbnail cache: {str(e)}")
            
            # 6. Clean snap cache
            self.log_message("Cleaning snap cache...")
            success, stdout, stderr = self.run_sudo_command("snap list --all | grep disabled | while read snapname revision tracking publisher notes; do snap remove \"$snapname\" --revision=\"$revision\"; done")
            if success:
                self.log_message("✓ Snap cache cleaned")
            
            # 7. Update file database
            self.log_message("Updating file database...")
            success, stdout, stderr = self.run_sudo_command("updatedb")
            if success:
                self.log_message("✓ File database updated")
            
            self.log_message("System cleanup completed successfully!")
            self.last_cleanup_var.set(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            self.status_var.set("Cleanup Complete")
            self.status_label.configure(foreground="green")
            
        except Exception as e:
            self.log_message(f"✗ Cleanup error: {str(e)}")
            self.status_var.set("Error")
            self.status_label.configure(foreground="red")
        
        finally:
            self.is_cleaning = False
            self.progress.stop()
            self.manual_clean_btn.configure(state='normal')
    
    def start_manual_cleanup(self):
        """Start manual cleanup in a separate thread"""
        if not self.is_cleaning:
            threading.Thread(target=self.cleanup_system, daemon=True).start()
    
    def start_auto_cleanup(self):
        """Start automatic cleanup when application starts"""
        if self.auto_cleanup_enabled:
            self.log_message("Auto cleanup started on application launch...")
            threading.Thread(target=self.cleanup_system, daemon=True).start()
    
    def toggle_auto_cleanup(self):
        """Toggle auto cleanup on/off"""
        self.auto_cleanup_enabled = not self.auto_cleanup_enabled
        if self.auto_cleanup_enabled:
            self.auto_toggle_btn.configure(text="Disable Auto Cleanup")
            self.log_message("Auto cleanup enabled")
        else:
            self.auto_toggle_btn.configure(text="Enable Auto Cleanup")
            self.log_message("Auto cleanup disabled")
    
    def exit_app(self):
        """Exit the application"""
        if self.is_cleaning:
            if messagebox.askyesno("Exit", "Cleanup is in progress. Are you sure you want to exit?"):
                self.root.destroy()
        else:
            self.root.destroy()
    
    def run(self):
        """Start the GUI application"""
        try:
            # Minimize to system tray on startup
            self.root.withdraw()
            self.root.after(2000, self.root.deiconify)  # Show window after 2 seconds
            
            self.root.protocol("WM_DELETE_WINDOW", self.exit_app)
            self.root.mainloop()
        except KeyboardInterrupt:
            self.root.destroy()

if __name__ == "__main__":
    app = SystemCleanerGUI()
    app.run()
