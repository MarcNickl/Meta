#!/usr/bin/env python3
"""
Video Metadata Reader
A cross-platform application to read video metadata including color space and transform functions.
Supports drag and drop functionality.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
import json
import subprocess
from pathlib import Path
import threading
import queue

# Try to import tkinterdnd2 for drag and drop functionality
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DRAG_DROP_AVAILABLE = True
except ImportError:
    DRAG_DROP_AVAILABLE = False
    print("Warning: tkinterdnd2 not available. Drag and drop will be disabled.")

class VideoMetadataReader:
    def __init__(self):
        self.root = TkinterDnD.Tk() if DRAG_DROP_AVAILABLE else tk.Tk()
        self.root.title("Video Metadata Reader")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Configure style
        self.setup_styles()
        
        # Create main frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(2, weight=1)
        
        self.setup_ui()
        self.setup_drag_drop()
        
        # Queue for thread communication
        self.queue = queue.Queue()
        self.check_queue()
    
    def setup_styles(self):
        """Configure application styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', font=('Helvetica', 16, 'bold'))
        style.configure('Info.TLabel', font=('Helvetica', 10))
        style.configure('Success.TLabel', foreground='green')
        style.configure('Error.TLabel', foreground='red')
    
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = ttk.Label(self.main_frame, text="Video Metadata Reader", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # File selection frame
        file_frame = ttk.LabelFrame(self.main_frame, text="File Selection", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        # File path entry
        ttk.Label(file_frame, text="Video File:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state='readonly')
        self.file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Browse button
        browse_btn = ttk.Button(file_frame, text="Browse", command=self.browse_file)
        browse_btn.grid(row=0, column=2)
        
        # Analyze button
        self.analyze_btn = ttk.Button(file_frame, text="Analyze Metadata", command=self.analyze_video)
        self.analyze_btn.grid(row=1, column=0, columnspan=3, pady=(10, 0))
        
        # Results frame
        results_frame = ttk.LabelFrame(self.main_frame, text="Metadata Results", padding="10")
        results_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Create treeview for results
        self.tree = ttk.Treeview(results_frame, columns=('Value',), show='tree headings')
        self.tree.heading('#0', text='Property')
        self.tree.heading('Value', text='Value')
        self.tree.column('#0', width=300, minwidth=200)
        self.tree.column('Value', width=400, minwidth=200)
        
        # Scrollbars for treeview
        tree_scroll_y = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.tree.yview)
        tree_scroll_x = ttk.Scrollbar(results_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
        
        # Grid treeview and scrollbars
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scroll_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        tree_scroll_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Drag and drop a video file or use Browse button")
        status_bar = ttk.Label(self.main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Progress bar
        self.progress = ttk.Progressbar(self.main_frame, mode='indeterminate')
        self.progress.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
    
    def setup_drag_drop(self):
        """Setup drag and drop functionality"""
        if not DRAG_DROP_AVAILABLE:
            return
        
        # Configure drag and drop for the main window
        self.root.drop_target_register(DND_FILES)
        self.root.dnd_bind('<<Drop>>', self.on_drop)
        
        # Configure drag and drop for the file entry
        self.file_entry.drop_target_register(DND_FILES)
        self.file_entry.dnd_bind('<<Drop>>', self.on_drop)
    
    def on_drop(self, event):
        """Handle file drop events"""
        files = event.data.split()
        if files:
            # Take the first file
            file_path = files[0].strip('{}')  # Remove curly braces on Windows
            if os.path.isfile(file_path):
                self.file_path_var.set(file_path)
                self.status_var.set(f"File loaded: {os.path.basename(file_path)}")
            else:
                messagebox.showerror("Error", "Invalid file path")
    
    def browse_file(self):
        """Open file dialog to select video file"""
        file_types = [
            ("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm *.m4v *.3gp"),
            ("All files", "*.*")
        ]
        filename = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=file_types
        )
        if filename:
            self.file_path_var.set(filename)
            self.status_var.set(f"File loaded: {os.path.basename(filename)}")
    
    def analyze_video(self):
        """Analyze the selected video file"""
        file_path = self.file_path_var.get()
        if not file_path or not os.path.isfile(file_path):
            messagebox.showerror("Error", "Please select a valid video file")
            return
        
        # Clear previous results
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Start analysis in a separate thread
        self.analyze_btn.config(state='disabled')
        self.progress.start()
        self.status_var.set("Analyzing video metadata...")
        
        thread = threading.Thread(target=self._analyze_video_thread, args=(file_path,))
        thread.daemon = True
        thread.start()
    
    def _analyze_video_thread(self, file_path):
        """Analyze video in a separate thread"""
        try:
            metadata = self.extract_video_metadata(file_path)
            self.queue.put(('success', metadata))
        except Exception as e:
            self.queue.put(('error', str(e)))
    
    def check_queue(self):
        """Check for results from the analysis thread"""
        try:
            while True:
                result_type, data = self.queue.get_nowait()
                if result_type == 'success':
                    self.display_metadata(data)
                    self.status_var.set("Analysis completed successfully")
                else:
                    messagebox.showerror("Error", f"Failed to analyze video: {data}")
                    self.status_var.set("Analysis failed")
                
                self.analyze_btn.config(state='normal')
                self.progress.stop()
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)
    
    def extract_video_metadata(self, file_path):
        """Extract metadata from video file using ffprobe"""
        try:
            # Use ffprobe to get detailed metadata
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                '-show_chapters',
                '-show_private_data',
                file_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                raise Exception(f"ffprobe failed: {result.stderr}")
            
            metadata = json.loads(result.stdout)
            return self.parse_metadata(metadata, file_path)
            
        except subprocess.TimeoutExpired:
            raise Exception("Analysis timed out")
        except json.JSONDecodeError:
            raise Exception("Invalid JSON response from ffprobe")
        except FileNotFoundError:
            raise Exception("ffprobe not found. Please install FFmpeg.")
    
    def parse_metadata(self, metadata, file_path):
        """Parse and organize metadata"""
        parsed = {
            'file_info': {},
            'video_streams': [],
            'audio_streams': [],
            'color_info': {},
            'technical_info': {}
        }
        
        # File information
        if 'format' in metadata:
            format_info = metadata['format']
            parsed['file_info'] = {
                'filename': os.path.basename(file_path),
                'format_name': format_info.get('format_name', 'Unknown'),
                'duration': self.format_duration(float(format_info.get('duration', 0))),
                'size': self.format_size(int(format_info.get('size', 0))),
                'bit_rate': self.format_bitrate(int(format_info.get('bit_rate', 0)))
            }
        
        # Stream information
        if 'streams' in metadata:
            for stream in metadata['streams']:
                stream_type = stream.get('codec_type', 'unknown')
                
                if stream_type == 'video':
                    video_info = self.parse_video_stream(stream)
                    parsed['video_streams'].append(video_info)
                    
                    # Extract color information
                    color_info = self.extract_color_info(stream)
                    if color_info:
                        parsed['color_info'].update(color_info)
                
                elif stream_type == 'audio':
                    audio_info = self.parse_audio_stream(stream)
                    parsed['audio_streams'].append(audio_info)
        
        return parsed
    
    def parse_video_stream(self, stream):
        """Parse video stream information"""
        return {
            'codec': stream.get('codec_name', 'Unknown'),
            'codec_long': stream.get('codec_long_name', 'Unknown'),
            'width': stream.get('width', 'Unknown'),
            'height': stream.get('height', 'Unknown'),
            'pixel_format': stream.get('pix_fmt', 'Unknown'),
            'frame_rate': stream.get('r_frame_rate', 'Unknown'),
            'bit_rate': self.format_bitrate(int(stream.get('bit_rate', 0))),
            'profile': stream.get('profile', 'Unknown'),
            'level': stream.get('level', 'Unknown')
        }
    
    def parse_audio_stream(self, stream):
        """Parse audio stream information"""
        return {
            'codec': stream.get('codec_name', 'Unknown'),
            'codec_long': stream.get('codec_long_name', 'Unknown'),
            'sample_rate': stream.get('sample_rate', 'Unknown'),
            'channels': stream.get('channels', 'Unknown'),
            'bit_rate': self.format_bitrate(int(stream.get('bit_rate', 0))),
            'language': stream.get('tags', {}).get('language', 'Unknown')
        }
    
    def extract_color_info(self, stream):
        """Extract color space and transfer function information"""
        color_info = {}
        
        # Check for color space information
        if 'color_space' in stream:
            color_info['color_space'] = stream['color_space']
        
        if 'color_transfer' in stream:
            color_info['color_transfer'] = stream['color_transfer']
        
        if 'color_primaries' in stream:
            color_info['color_primaries'] = stream['color_primaries']
        
        if 'color_range' in stream:
            color_info['color_range'] = stream['color_range']
        
        # Check tags for additional color information
        tags = stream.get('tags', {})
        for key, value in tags.items():
            if 'color' in key.lower() or 'transfer' in key.lower() or 'space' in key.lower():
                color_info[f'tag_{key}'] = value
        
        return color_info
    
    def display_metadata(self, metadata):
        """Display metadata in the treeview"""
        # File Information
        file_node = self.tree.insert('', 'end', text='File Information', open=True)
        for key, value in metadata['file_info'].items():
            self.tree.insert(file_node, 'end', text=key.replace('_', ' ').title(), values=(value,))
        
        # Color Information
        if metadata['color_info']:
            color_node = self.tree.insert('', 'end', text='Color Information', open=True)
            for key, value in metadata['color_info'].items():
                display_key = key.replace('_', ' ').title().replace('Tag ', '')
                self.tree.insert(color_node, 'end', text=display_key, values=(value,))
        
        # Video Streams
        if metadata['video_streams']:
            video_node = self.tree.insert('', 'end', text='Video Streams', open=True)
            for i, stream in enumerate(metadata['video_streams']):
                stream_node = self.tree.insert(video_node, 'end', text=f'Stream {i+1}', open=True)
                for key, value in stream.items():
                    self.tree.insert(stream_node, 'end', text=key.replace('_', ' ').title(), values=(value,))
        
        # Audio Streams
        if metadata['audio_streams']:
            audio_node = self.tree.insert('', 'end', text='Audio Streams', open=True)
            for i, stream in enumerate(metadata['audio_streams']):
                stream_node = self.tree.insert(audio_node, 'end', text=f'Stream {i+1}', open=True)
                for key, value in stream.items():
                    self.tree.insert(stream_node, 'end', text=key.replace('_', ' ').title(), values=(value,))
    
    def format_duration(self, seconds):
        """Format duration in seconds to human readable format"""
        if seconds == 0:
            return "Unknown"
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes:02d}:{secs:02d}"
    
    def format_size(self, bytes_size):
        """Format file size in bytes to human readable format"""
        if bytes_size == 0:
            return "Unknown"
        
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} PB"
    
    def format_bitrate(self, bits_per_second):
        """Format bitrate to human readable format"""
        if bits_per_second == 0:
            return "Unknown"
        
        for unit in ['bps', 'Kbps', 'Mbps', 'Gbps']:
            if bits_per_second < 1000.0:
                return f"{bits_per_second:.1f} {unit}"
            bits_per_second /= 1000.0
        return f"{bits_per_second:.1f} Tbps"
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    """Main entry point"""
    app = VideoMetadataReader()
    app.run()

if __name__ == "__main__":
    main()
