import tkinter as tk
from tkinter import ttk, messagebox
import json
import threading
import time
import random
from datetime import datetime
import os

class TweetCommunityPanel(ttk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        # Flag to ensure panel only builds once
        self._built = False
        
        # Initialize state
        self.state = {
            'communities': [],
            'style': 'growth_focus',
            'mode': 'infinite',
            'limited_posts': 10,
            'min_interval': 30,
            'max_interval': 120,
            'auto_variations': True,
            'current_tweet': '',
            'templates': []
        }
        
        # Threading variables
        self.posting_thread = None
        self.is_posting = False
        self.is_paused = False
        
        # Statistics
        self.posts_sent = 0
        self.posts_success = 0
        self.posts_failed = 0
        
        # Load state
        self.load_state()
        
        # Build the panel immediately
        print("🔧 DEBUG: TweetCommunityPanel __init__ - building panel immediately")
        self.build_panel()
        
    def build_panel(self):
        """Build the complete panel - only once"""
        print("🔧 DEBUG: build_panel called")
        
        if self._built:
            print("🔧 DEBUG: Panel already built, returning")
            return
            
        print("🔧 DEBUG: Building panel...")
        self._built = True
        
        # Simple test - just add a label to see if anything shows
        test_label = ttk.Label(self, text="🐦 TEST - Tweet Community Panel is working!", font=('Arial', 16, 'bold'))
        test_label.pack(pady=50)
        
        # Add a simple button
        test_button = ttk.Button(self, text="Test Button", command=lambda: print("Button clicked!"))
        test_button.pack(pady=20)
        
        # Add a simple listbox
        test_listbox = tk.Listbox(self, height=4, bg='white', fg='black')
        test_listbox.pack(fill='x', padx=20, pady=20)
        test_listbox.insert(tk.END, "Test Item 1")
        test_listbox.insert(tk.END, "Test Item 2")
        test_listbox.insert(tk.END, "Test Item 3")
        
        print("🔧 DEBUG: Simple test panel built")
        
        # Don't build the complex sections yet - just test if basic content shows
        # self._build_communities_section(self)
        # self._build_ai_section(self)
        # self._build_log_section(self)
        
    def _build_communities_section(self, parent):
        """Build communities section - SIMPLE APPROACH"""
        print("🔧 DEBUG: Building communities section")
        
        # Communities frame
        frame = ttk.LabelFrame(parent, text="📋 Communities", padding=10)
        frame.pack(fill='x', pady=(0, 10))
        
        print("🔧 DEBUG: Communities frame created")
        
        # Simple listbox
        self.communities_listbox = tk.Listbox(frame, height=6, selectmode='multiple', 
                                             bg='white', fg='black', relief='sunken', bd=2)
        self.communities_listbox.pack(fill='x', pady=(0, 10))
        
        print("🔧 DEBUG: Listbox created")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.communities_listbox.yview)
        scrollbar.pack(side='right', fill='y')
        self.communities_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x')
        
        ttk.Button(btn_frame, text="Select All", command=self._select_all_communities).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Clear All", command=self._clear_all_communities).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Delete Selected", command=self._delete_selected_communities).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="🔄 Refresh", command=self._refresh_communities).pack(side='left', padx=(0, 5))
        
        # Add community button
        ttk.Button(frame, text="➕ Add New Community", command=self._show_add_dialog).pack(pady=(10, 0))
        
        # Add test item
        self.communities_listbox.insert(tk.END, "TEST COMMUNITY - If you see this, it's working!")
        
        print("🔧 DEBUG: Test item added to listbox")
        
        # Load existing communities
        self._refresh_communities()
        
        print("🔧 DEBUG: Communities section complete")
        
    def _build_ai_section(self, parent):
        """Build AI generation section"""
        frame = ttk.LabelFrame(parent, text="🤖 AI Tweet Generation", padding=10)
        frame.pack(fill='x', pady=(0, 10))
        
        # Style selection
        style_frame = ttk.Frame(frame)
        style_frame.pack(fill='x', pady=(0, 10))
        ttk.Label(style_frame, text="Style:").pack(side='left')
        self.style_var = tk.StringVar(value=self.state['style'])
        style_combo = ttk.Combobox(style_frame, textvariable=self.style_var, 
                                  values=['growth_focus', 'engagement_focus', 'custom'], 
                                  state='readonly', width=20)
        style_combo.pack(side='left', padx=(5, 0))
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=(0, 10))
        ttk.Button(btn_frame, text="🤖 Generate Tweet", command=self._generate_tweet).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="✏️ Edit", command=self._edit_tweet).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="💾 Save Template", command=self._save_template).pack(side='left')
        
        # Tweet content
        ttk.Label(frame, text="Tweet Content:").pack(anchor='w')
        
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill='x', pady=(5, 0))
        
        self.tweet_text = tk.Text(text_frame, height=4, wrap='word')
        self.tweet_text.pack(side='left', fill='x', expand=True)
        
        text_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.tweet_text.yview)
        text_scrollbar.pack(side='right', fill='y')
        self.tweet_text.configure(yscrollcommand=text_scrollbar.set)
        
        # Character counter
        self.char_counter = ttk.Label(frame, text="Characters: 0/280")
        self.char_counter.pack(anchor='w')
        self.tweet_text.bind('<KeyRelease>', self._update_char_counter)
        
    def _build_automation_section(self, parent):
        """Build automation settings"""
        frame = ttk.LabelFrame(parent, text="⏰ Automation Settings", padding=10)
        frame.pack(fill='x', pady=(0, 10))
        
        # Mode selection
        mode_frame = ttk.Frame(frame)
        mode_frame.pack(fill='x', pady=(0, 10))
        ttk.Label(mode_frame, text="Mode:").pack(side='left')
        self.mode_var = tk.StringVar(value=self.state['mode'])
        mode_combo = ttk.Combobox(mode_frame, textvariable=self.mode_var, 
                                 values=['infinite', 'limited'], state='readonly', width=15)
        mode_combo.pack(side='left', padx=(5, 0))
        
        # Limited posts
        self.limited_frame = ttk.Frame(frame)
        self.limited_frame.pack(fill='x', pady=(0, 10))
        ttk.Label(self.limited_frame, text="Limited Posts:").pack(side='left')
        self.limited_entry = ttk.Entry(self.limited_frame, width=10)
        self.limited_entry.pack(side='left', padx=(5, 0))
        self.limited_entry.insert(0, self.state['limited_posts'])
        
        # Time intervals
        interval_frame = ttk.Frame(frame)
        interval_frame.pack(fill='x', pady=(0, 10))
        ttk.Label(interval_frame, text="Time Intervals:").pack(side='left')
        ttk.Label(interval_frame, text="Min:").pack(side='left', padx=(10, 0))
        self.min_interval = ttk.Entry(interval_frame, width=8)
        self.min_interval.pack(side='left', padx=(5, 0))
        self.min_interval.insert(0, self.state['min_interval'])
        ttk.Label(interval_frame, text="Max:").pack(side='left', padx=(10, 0))
        self.max_interval = ttk.Entry(interval_frame, width=8)
        self.max_interval.pack(side='left', padx=(5, 0))
        self.max_interval.insert(0, self.state['max_interval'])
        ttk.Label(interval_frame, text="seconds").pack(side='left', padx=(5, 0))
        
        # Auto variations
        self.auto_variations_var = tk.BooleanVar(value=self.state['auto_variations'])
        ttk.Checkbutton(frame, text="Auto Generate New Tweets", 
                       variable=self.auto_variations_var).pack(anchor='w')
        
        # Update UI based on mode
        self._update_mode_ui()
        self.mode_var.trace('w', lambda *args: self._update_mode_ui())
        
    def _build_accounts_section(self, parent):
        """Build accounts section"""
        frame = ttk.LabelFrame(parent, text="👥 Accounts", padding=10)
        frame.pack(fill='x', pady=(0, 10))
        
        # Accounts listbox
        self.accounts_listbox = tk.Listbox(frame, height=4, selectmode='multiple')
        self.accounts_listbox.pack(fill='x', pady=(0, 10))
        
        # Scrollbar
        accounts_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.accounts_listbox.yview)
        accounts_scrollbar.pack(side='right', fill='y')
        self.accounts_listbox.configure(yscrollcommand=accounts_scrollbar.set)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x')
        ttk.Button(btn_frame, text="Select All", command=self._select_all_accounts).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Clear All", command=self._clear_all_accounts).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Refresh Accounts", command=self._refresh_accounts).pack(side='left')
        
        # Load accounts
        self._refresh_accounts()
        
    def _build_controls_section(self, parent):
        """Build controls section"""
        frame = ttk.LabelFrame(parent, text="🎮 Controls", padding=10)
        frame.pack(fill='x', pady=(0, 10))
        
        ttk.Button(frame, text="▶️ Start Auto Posting", command=self._start_posting).pack(side='left', padx=(0, 5))
        ttk.Button(frame, text="⏸️ Pause", command=self._pause_posting).pack(side='left', padx=(0, 5))
        ttk.Button(frame, text="⏹️ Stop", command=self._stop_posting).pack(side='left', padx=(0, 5))
        ttk.Button(frame, text="🔄 Reset", command=self._reset_posting).pack(side='left')
        
    def _build_progress_section(self, parent):
        """Build progress section"""
        frame = ttk.LabelFrame(parent, text="📊 Progress & Statistics", padding=10)
        frame.pack(fill='x', pady=(0, 10))
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(frame, mode='determinate')
        self.progress_bar.pack(fill='x', pady=(0, 10))
        
        # Statistics
        self.stats_label = ttk.Label(frame, text="Posts: 0 | Success: 0 | Failed: 0")
        self.stats_label.pack(anchor='w')
        
        # Status
        self.status_label = ttk.Label(frame, text="Status: Ready")
        self.status_label.pack(anchor='w')
        
    def _build_log_section(self, parent):
        """Build log section"""
        frame = ttk.LabelFrame(parent, text="📝 Activity Log", padding=10)
        frame.pack(fill='both', expand=True)
        
        # Log text
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill='both', expand=True)
        
        self.log_text = tk.Text(text_frame, height=8, wrap='word', bg='black', fg='white')
        self.log_text.pack(side='left', fill='both', expand=True)
        
        log_scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.log_text.yview)
        log_scrollbar.pack(side='right', fill='y')
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        # Log buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=(10, 0))
        ttk.Button(btn_frame, text="Clear Log", command=self._clear_log).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Save Log", command=self._save_log).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Copy Log", command=self._copy_log).pack(side='left')
        
    # Community methods
    def _select_all_communities(self):
        self.communities_listbox.select_set(0, tk.END)
        
    def _clear_all_communities(self):
        self.communities_listbox.selection_clear(0, tk.END)
        
    def _delete_selected_communities(self):
        selected = self.communities_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Please select communities to delete")
            return
            
        for index in reversed(selected):
            item = self.communities_listbox.get(index)
            name = item.split(" (")[0]
            self.state['communities'] = [c for c in self.state['communities'] if c['name'] != name]
            self.communities_listbox.delete(index)
            
        self.save_state()
        self.log_message(f"🗑️ Deleted {len(selected)} communities")
        
    def _refresh_communities(self):
        self.communities_listbox.delete(0, tk.END)
        for community in self.state['communities']:
            self.communities_listbox.insert(tk.END, f"{community['name']} (URL: {community['url']}, Date: {community['added_date']})")
        self.log_message("🔄 Communities list refreshed")
        
    def _show_add_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add New Community")
        dialog.geometry("400x200")
        dialog.transient(self)
        dialog.grab_set()
        
        # Content
        ttk.Label(dialog, text="Community Name:").pack(pady=(20, 5))
        name_entry = ttk.Entry(dialog, width=40)
        name_entry.pack(pady=(0, 10))
        
        ttk.Label(dialog, text="Community URL:").pack(pady=(0, 5))
        url_entry = ttk.Entry(dialog, width=40)
        url_entry.pack(pady=(0, 20))
        
        def save():
            name = name_entry.get().strip()
            url = url_entry.get().strip()
            
            if not name or not url:
                messagebox.showerror("Error", "Please enter both name and URL")
                return
                
            # Check for duplicates
            if any(c['name'] == name for c in self.state['communities']):
                messagebox.showerror("Error", "Community with this name already exists")
                return
                
            # Add community
            community = {
                'name': name,
                'url': url,
                'category': 'growth',
                'added_date': datetime.now().strftime('%Y-%m-%d')
            }
            
            self.state['communities'].append(community)
            self.save_state()
            self._refresh_communities()
            
            self.log_message(f"✅ Added community: {name}")
            dialog.destroy()
            
        def cancel():
            dialog.destroy()
            
        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Save", command=save).pack(side='left', padx=(0, 10))
        ttk.Button(btn_frame, text="Cancel", command=cancel).pack(side='left')
        
        # Focus on name entry
        name_entry.focus_set()
        
    # AI methods
    def _generate_tweet(self):
        # Placeholder for AI generation
        sample_tweets = [
            "Need new followers? Drop a reply, I will boost you! 🚀",
            "Small accounts, say hi, we will follow you! 👋",
            "Is your account still under 5k? Say hi, we will follow you! 📈",
            "Looking for engagement? Drop a comment below! 💬",
            "New to X? Let's connect and grow together! 🌱"
        ]
        
        tweet = random.choice(sample_tweets)
        self.tweet_text.delete(1.0, tk.END)
        self.tweet_text.insert(1.0, tweet)
        self._update_char_counter()
        self.log_message("🤖 Generated new tweet")
        
    def _edit_tweet(self):
        # Simple edit dialog
        current = self.tweet_text.get(1.0, tk.END).strip()
        
        dialog = tk.Toplevel(self)
        dialog.title("Edit Tweet")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Edit Tweet Content:").pack(pady=(20, 10))
        
        text_widget = tk.Text(dialog, height=10, wrap='word')
        text_widget.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        text_widget.insert(1.0, current)
        
        def save():
            new_content = text_widget.get(1.0, tk.END).strip()
            self.tweet_text.delete(1.0, tk.END)
            self.tweet_text.insert(1.0, new_content)
            self._update_char_counter()
            self.log_message("✏️ Tweet edited")
            dialog.destroy()
            
        ttk.Button(dialog, text="Save", command=save).pack(pady=(0, 20))
        
    def _save_template(self):
        content = self.tweet_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "No tweet content to save")
            return
            
        self.state['templates'].append({
            'content': content,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        self.save_state()
        self.log_message("💾 Template saved")
        
    def _update_char_counter(self, event=None):
        content = self.tweet_text.get(1.0, tk.END)
        count = len(content.strip())
        self.char_counter.config(text=f"Characters: {count}/280")
        
    # Automation methods
    def _update_mode_ui(self):
        if self.mode_var.get() == 'limited':
            self.limited_frame.pack(fill='x', pady=(0, 10))
        else:
            self.limited_frame.pack_forget()
            
    # Account methods
    def _select_all_accounts(self):
        self.accounts_listbox.select_set(0, tk.END)
        
    def _clear_all_accounts(self):
        self.accounts_listbox.selection_clear(0, tk.END)
        
    def _refresh_accounts(self):
        try:
            from account_manager import AccountManager
            account_manager = AccountManager()
            accounts = account_manager.get_accounts()
            
            self.accounts_listbox.delete(0, tk.END)
            for account in accounts:
                if hasattr(account, 'label'):
                    self.accounts_listbox.insert(tk.END, account.label)
                elif hasattr(account, 'name'):
                    self.accounts_listbox.insert(tk.END, account.name)
                elif isinstance(account, dict):
                    self.accounts_listbox.insert(tk.END, account.get('name', 'Unknown'))
                    
            self.log_message(f"✅ Loaded {len(accounts)} accounts")
            
        except Exception as e:
            self.log_message(f"❌ Error loading accounts: {str(e)}")
            
    def _get_selected_accounts(self):
        selected_indices = self.accounts_listbox.curselection()
        if not selected_indices:
            return []
            
        try:
            from account_manager import AccountManager
            account_manager = AccountManager()
            all_accounts = account_manager.get_accounts()
            
            selected_accounts = []
            for index in selected_indices:
                if index < len(all_accounts):
                    selected_accounts.append(all_accounts[index])
                    
            return selected_accounts
            
        except Exception as e:
            self.log_message(f"❌ Error getting selected accounts: {str(e)}")
            return []
            
    # Control methods
    def _start_posting(self):
        if self.is_posting:
            self.log_message("⚠️ Already posting")
            return
            
        # Validate inputs
        if not self._validate_inputs():
            return
            
        self.is_posting = True
        self.is_paused = False
        self.posting_thread = threading.Thread(target=self._posting_worker)
        self.posting_thread.daemon = True
        self.posting_thread.start()
        
        self.log_message("🚀 Started auto posting")
        self._update_controls()
        
    def _pause_posting(self):
        if not self.is_posting:
            return
            
        self.is_paused = not self.is_paused
        status = "⏸️ Paused" if self.is_paused else "▶️ Resumed"
        self.log_message(status)
        self._update_controls()
        
    def _stop_posting(self):
        self.is_posting = False
        self.is_paused = False
        self.log_message("⏹️ Stopped posting")
        self._update_controls()
        
    def _reset_posting(self):
        self.posts_sent = 0
        self.posts_success = 0
        self.posts_failed = 0
        self._update_progress()
        self.log_message("🔄 Reset statistics")
        
    def _validate_inputs(self):
        # Check communities
        selected_communities = self.communities_listbox.curselection()
        if not selected_communities:
            messagebox.showerror("Error", "Please select at least one community")
            return False
            
        # Check accounts
        selected_accounts = self._get_selected_accounts()
        if not selected_accounts:
            messagebox.showerror("Error", "Please select at least one account")
            return False
            
        # Check tweet content
        tweet_content = self.tweet_text.get(1.0, tk.END).strip()
        if not tweet_content:
            messagebox.showerror("Error", "Please enter tweet content")
            return False
            
        return True
        
    def _posting_worker(self):
        """Main posting worker thread"""
        while self.is_posting:
            if self.is_paused:
                time.sleep(1)
                continue
                
            try:
                # Get selected communities and accounts
                selected_communities = self.communities_listbox.curselection()
                communities = []
                for index in selected_communities:
                    item = self.communities_listbox.get(index)
                    name = item.split(" (")[0]
                    for community in self.state['communities']:
                        if community['name'] == name:
                            communities.append(community)
                            break
                            
                selected_accounts = self._get_selected_accounts()
                
                # Process each account
                for account in selected_accounts:
                    if not self.is_posting:
                        break
                        
                    # Process each community
                    for community in communities:
                        if not self.is_posting:
                            break
                            
                        # Post to community
                        success = self._post_to_community(account, community)
                        
                        if success:
                            self.posts_success += 1
                            self.log_message(f"✅ Posted to {community['name']} with {account.label if hasattr(account, 'label') else account.name}")
                        else:
                            self.posts_failed += 1
                            self.log_message(f"❌ Failed to post to {community['name']}")
                            
                        self.posts_sent += 1
                        self._update_progress()
                        
                        # Wait between posts
                        if self.is_posting and not self.is_paused:
                            min_interval = int(self.min_interval.get())
                            max_interval = int(self.max_interval.get())
                            wait_time = random.randint(min_interval, max_interval)
                            self.log_message(f"⏱️ Waiting {wait_time} seconds...")
                            
                            for i in range(wait_time):
                                if not self.is_posting:
                                    break
                                time.sleep(1)
                                
                # Check if we should stop (limited mode)
                if self.mode_var.get() == 'limited':
                    max_posts = int(self.limited_entry.get())
                    if self.posts_sent >= max_posts:
                        self.log_message(f"✅ Reached limit of {max_posts} posts")
                        self.is_posting = False
                        break
                        
            except Exception as e:
                self.log_message(f"❌ Error in posting worker: {str(e)}")
                time.sleep(5)
                
        self.log_message("🛑 Posting worker stopped")
        self._update_controls()
        
    def _post_to_community(self, account, community):
        """Post to a specific community - placeholder implementation"""
        # This would integrate with your existing selenium manager
        # For now, just simulate success
        time.sleep(2)  # Simulate posting time
        return random.choice([True, False])  # Simulate success/failure
        
    def _update_controls(self):
        """Update control button states"""
        # This would update button states based on posting status
        pass
        
    def _update_progress(self):
        """Update progress display"""
        self.stats_label.config(text=f"Posts: {self.posts_sent} | Success: {self.posts_success} | Failed: {self.posts_failed}")
        
        # Update progress bar
        if self.mode_var.get() == 'limited':
            max_posts = int(self.limited_entry.get())
            if max_posts > 0:
                progress = (self.posts_sent / max_posts) * 100
                self.progress_bar['value'] = progress
        else:
            self.progress_bar['value'] = 0
            
    # Log methods
    def log_message(self, message):
        """Add message to log"""
        try:
            timestamp = datetime.now().strftime('[%H:%M:%S]')
            full_message = f"{timestamp} {message}"
            
            self.log_text.insert(tk.END, full_message + '\n')
            self.log_text.see(tk.END)
            
            # Limit log size
            lines = self.log_text.get(1.0, tk.END).split('\n')
            if len(lines) > 200:
                self.log_text.delete(1.0, f"{len(lines) - 200}.0")
                
        except Exception as e:
            print(f"Error logging message: {e}")
            
    def _clear_log(self):
        """Clear the log"""
        try:
            self.log_text.delete(1.0, tk.END)
            self.log_message("📝 Log cleared")
        except Exception as e:
            print(f"Error clearing log: {e}")
            
    def _save_log(self):
        """Save log to file"""
        try:
            content = self.log_text.get(1.0, tk.END)
            filename = f"community_posting_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
                
            self.log_message(f"💾 Log saved to {filename}")
            messagebox.showinfo("Success", f"Log saved to {filename}")
            
        except Exception as e:
            self.log_message(f"❌ Error saving log: {str(e)}")
            
    def _copy_log(self):
        """Copy log to clipboard"""
        try:
            content = self.log_text.get(1.0, tk.END)
            self.clipboard_clear()
            self.clipboard_append(content)
            self.log_message("📋 Log copied to clipboard")
        except Exception as e:
            self.log_message(f"❌ Error copying log: {str(e)}")
            
    # State management
    def save_state(self):
        """Save panel state"""
        try:
            with open('tweet_community_state.json', 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            print(f"Error saving state: {e}")
            
    def load_state(self):
        """Load panel state"""
        try:
            if os.path.exists('tweet_community_state.json'):
                with open('tweet_community_state.json', 'r') as f:
                    self.state.update(json.load(f))
        except Exception as e:
            print(f"Error loading state: {e}")
            
    def on_closing(self):
        """Clean up on closing"""
        self.save_state() 