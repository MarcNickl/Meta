#!/usr/bin/env python3
"""
Video Metadata Reader - Modern GUI Version
A cross-platform application to read video metadata including color space and transform functions.
Uses PyQt6 for a modern, native GUI experience.
"""

import sys
import os
import json
import subprocess
from pathlib import Path
import threading
import queue
import concurrent.futures
from queue import Queue
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTreeWidget, QTreeWidgetItem,
    QProgressBar, QStatusBar, QFileDialog, QMessageBox, QFrame,
    QSplitter, QTextEdit, QGroupBox, QGridLayout, QComboBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QMimeData, QUrl
from PyQt6.QtGui import QFont, QDragEnterEvent, QDropEvent, QPalette, QColor
import platform

# Camera-specific metadata extraction methods
def extract_canon_metadata(file_path):
    """Extract Canon-specific metadata"""
    canon_metadata = {}
    try:
        # Canon-specific ExifTool extraction
        canon_cmd = ['exiftool', '-j', '-a', '-G', '-Canon:all', '-Make', '-Model', file_path]
        canon_result = subprocess.run(canon_cmd, capture_output=True, text=True, timeout=10)
        if canon_result.returncode == 0:
            try:
                canon_data = json.loads(canon_result.stdout)
                if canon_data and len(canon_data) > 0:
                    for key, value in canon_data[0].items():
                        if any(term in key.lower() for term in ['canon', 'c-log', 'gamma', 'color', 'profile']):
                            canon_metadata[f'canon_{key}'] = value
            except:
                pass
    except:
        pass
    return canon_metadata

def extract_nikon_metadata(file_path):
    """Extract Nikon-specific metadata"""
    nikon_metadata = {}
    try:
        # Nikon-specific ExifTool extraction
        nikon_cmd = ['exiftool', '-j', '-a', '-G', '-Nikon:all', '-Make', '-Model', file_path]
        nikon_result = subprocess.run(nikon_cmd, capture_output=True, text=True, timeout=10)
        if nikon_result.returncode == 0:
            try:
                nikon_data = json.loads(nikon_result.stdout)
                if nikon_data and len(nikon_data) > 0:
                    for key, value in nikon_data[0].items():
                        if any(term in key.lower() for term in ['nikon', 'n-log', 'gamma', 'color', 'profile']):
                            nikon_metadata[f'nikon_{key}'] = value
            except:
                pass
    except:
        pass
    return nikon_metadata

def extract_panasonic_metadata(file_path):
    """Extract Panasonic-specific metadata"""
    panasonic_metadata = {}
    try:
        # Panasonic-specific ExifTool extraction
        panasonic_cmd = ['exiftool', '-j', '-a', '-G', '-Panasonic:all', '-Make', '-Model', file_path]
        panasonic_result = subprocess.run(panasonic_cmd, capture_output=True, text=True, timeout=10)
        if panasonic_result.returncode == 0:
            try:
                panasonic_data = json.loads(panasonic_result.stdout)
                if panasonic_data and len(panasonic_data) > 0:
                    for key, value in panasonic_data[0].items():
                        if any(term in key.lower() for term in ['panasonic', 'v-log', 'gamma', 'color', 'profile']):
                            panasonic_metadata[f'panasonic_{key}'] = value
            except:
                pass
    except:
        pass
    return panasonic_metadata

def extract_blackmagic_metadata(file_path):
    """Extract Blackmagic-specific metadata"""
    blackmagic_metadata = {}
    try:
        # Blackmagic-specific ExifTool extraction
        blackmagic_cmd = ['exiftool', '-j', '-a', '-G', '-Blackmagic:all', '-Make', '-Model', file_path]
        blackmagic_result = subprocess.run(blackmagic_cmd, capture_output=True, text=True, timeout=10)
        if blackmagic_result.returncode == 0:
            try:
                blackmagic_data = json.loads(blackmagic_result.stdout)
                if blackmagic_data and len(blackmagic_data) > 0:
                    for key, value in blackmagic_data[0].items():
                        if any(term in key.lower() for term in ['blackmagic', 'braw', 'gamma', 'color', 'profile']):
                            blackmagic_metadata[f'blackmagic_{key}'] = value
            except:
                pass
    except:
        pass
    return blackmagic_metadata

def extract_red_metadata(file_path):
    """Extract RED-specific metadata"""
    red_metadata = {}
    try:
        # RED-specific ExifTool extraction
        red_cmd = ['exiftool', '-j', '-a', '-G', '-RED:all', '-Make', '-Model', file_path]
        red_result = subprocess.run(red_cmd, capture_output=True, text=True, timeout=10)
        if red_result.returncode == 0:
            try:
                red_data = json.loads(red_result.stdout)
                if red_data and len(red_data) > 0:
                    for key, value in red_data[0].items():
                        if any(term in key.lower() for term in ['red', 'r3d', 'gamma', 'color', 'profile']):
                            red_metadata[f'red_{key}'] = value
            except:
                pass
    except:
        pass
    return red_metadata

def extract_arri_metadata(file_path):
    """Extract ARRI-specific metadata"""
    arri_metadata = {}
    try:
        # ARRI-specific ExifTool extraction
        arri_cmd = ['exiftool', '-j', '-a', '-G', '-ARRI:all', '-Make', '-Model', file_path]
        arri_result = subprocess.run(arri_cmd, capture_output=True, text=True, timeout=10)
        if arri_result.returncode == 0:
            try:
                arri_data = json.loads(arri_result.stdout)
                if arri_data and len(arri_data) > 0:
                    for key, value in arri_data[0].items():
                        if any(term in key.lower() for term in ['arri', 'alexa', 'gamma', 'color', 'profile']):
                            arri_metadata[f'arri_{key}'] = value
            except:
                pass
    except:
        pass
    return arri_metadata

def extract_apple_metadata(file_path):
    """Extract Apple-specific metadata"""
    apple_metadata = {}
    try:
        # Apple-specific ExifTool extraction
        apple_cmd = ['exiftool', '-j', '-a', '-G', '-Apple:all', '-Make', '-Model', file_path]
        apple_result = subprocess.run(apple_cmd, capture_output=True, text=True, timeout=10)
        if apple_result.returncode == 0:
            try:
                apple_data = json.loads(apple_result.stdout)
                if apple_data and len(apple_data) > 0:
                    for key, value in apple_data[0].items():
                        if any(term in key.lower() for term in ['apple', 'iphone', 'ipad', 'gamma', 'color', 'profile']):
                            apple_metadata[f'apple_{key}'] = value
            except:
                pass
    except:
        pass
    return apple_metadata

def extract_dji_metadata(file_path):
    """Extract DJI-specific metadata"""
    dji_metadata = {}
    try:
        # DJI-specific ExifTool extraction
        dji_cmd = ['exiftool', '-j', '-a', '-G', '-DJI:all', '-Make', '-Model', file_path]
        dji_result = subprocess.run(dji_cmd, capture_output=True, text=True, timeout=10)
        if dji_result.returncode == 0:
            try:
                dji_data = json.loads(dji_result.stdout)
                if dji_data and len(dji_data) > 0:
                    for key, value in dji_data[0].items():
                        if any(term in key.lower() for term in ['dji', 'drone', 'gamma', 'color', 'profile']):
                            dji_metadata[f'dji_{key}'] = value
            except:
                pass
    except:
        pass
    return dji_metadata

def extract_fujifilm_metadata(file_path):
    """Extract Fujifilm-specific metadata"""
    fujifilm_metadata = {}
    try:
        # Fujifilm-specific ExifTool extraction
        fujifilm_cmd = ['exiftool', '-j', '-a', '-G', '-Fujifilm:all', '-Make', '-Model', file_path]
        fujifilm_result = subprocess.run(fujifilm_cmd, capture_output=True, text=True, timeout=10)
        if fujifilm_result.returncode == 0:
            try:
                fujifilm_data = json.loads(fujifilm_result.stdout)
                if fujifilm_data and len(fujifilm_data) > 0:
                    for key, value in fujifilm_data[0].items():
                        if any(term in key.lower() for term in ['fujifilm', 'f-log', 'gamma', 'color', 'profile']):
                            fujifilm_metadata[f'fujifilm_{key}'] = value
            except:
                pass
    except:
        pass
    return fujifilm_metadata

def extract_kinefinity_metadata(file_path):
    """Extract Kinefinity-specific metadata"""
    kinefinity_metadata = {}
    try:
        # Kinefinity-specific ExifTool extraction
        kinefinity_cmd = ['exiftool', '-j', '-a', '-G', '-Kinefinity:all', '-Make', '-Model', file_path]
        kinefinity_result = subprocess.run(kinefinity_cmd, capture_output=True, text=True, timeout=10)
        if kinefinity_result.returncode == 0:
            try:
                kinefinity_data = json.loads(kinefinity_result.stdout)
                if kinefinity_data and len(kinefinity_data) > 0:
                    for key, value in kinefinity_data[0].items():
                        if any(term in key.lower() for term in ['kinefinity', 'gamma', 'color', 'profile']):
                            kinefinity_metadata[f'kinefinity_{key}'] = value
            except:
                pass
    except:
        pass
    return kinefinity_metadata

def extract_sigma_metadata(file_path):
    """Extract Sigma-specific metadata"""
    sigma_metadata = {}
    try:
        # Sigma-specific ExifTool extraction
        sigma_cmd = ['exiftool', '-j', '-a', '-G', '-Sigma:all', '-Make', '-Model', file_path]
        sigma_result = subprocess.run(sigma_cmd, capture_output=True, text=True, timeout=10)
        if sigma_result.returncode == 0:
            try:
                sigma_data = json.loads(sigma_result.stdout)
                if sigma_data and len(sigma_data) > 0:
                    for key, value in sigma_data[0].items():
                        if any(term in key.lower() for term in ['sigma', 'gamma', 'color', 'profile']):
                            sigma_metadata[f'sigma_{key}'] = value
            except:
                pass
    except:
        pass
    return sigma_metadata

class MetadataWorker(QThread):
    """Worker thread for metadata extraction"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)
    
    def __init__(self, file_path, camera_brand=None):
        super().__init__()
        self.file_path = file_path
        self.camera_brand = camera_brand
    
    def run(self):
        try:
            if self.camera_brand and self.camera_brand != "Full Analysis":
                self.progress.emit(f"Analyzing {self.camera_brand} metadata...")
            else:
                self.progress.emit("Analyzing video metadata...")
            metadata = self.extract_video_metadata(self.file_path)
            self.finished.emit(metadata)
        except Exception as e:
            self.error.emit(str(e))
    
    def extract_video_metadata(self, file_path):
        """Extract metadata from video file using ffprobe"""
        try:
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
                error_msg = result.stderr if result.stderr else "Unknown ffprobe error"
                raise Exception(f"ffprobe failed with return code {result.returncode}: {error_msg}")
            
            metadata = json.loads(result.stdout)
            parsed_metadata = self.parse_metadata(metadata, file_path)
            
            # Try additional extraction methods based on camera brand
            if self.camera_brand == "Sony" or self.camera_brand == "Full Analysis":
                sony_metadata = self.extract_sony_metadata_alternative(file_path)
                if sony_metadata:
                    parsed_metadata['color_info'].update(sony_metadata)
            
            # Try comprehensive metadata extraction
            if self.camera_brand == "Full Analysis":
                comprehensive_metadata = self.extract_comprehensive_metadata(file_path)
                if comprehensive_metadata:
                    parsed_metadata['color_info'].update(comprehensive_metadata)
                
                # Try binary metadata extraction
                binary_metadata = self.extract_binary_metadata(file_path)
                if binary_metadata:
                    parsed_metadata['color_info'].update(binary_metadata)
                
                # Try ultra-comprehensive metadata extraction
                ultra_metadata = self.extract_ultra_comprehensive_metadata(file_path)
                if ultra_metadata:
                    parsed_metadata['color_info'].update(ultra_metadata)
                
                # Try forensic-level metadata extraction
                forensic_metadata = self.extract_forensic_metadata(file_path)
                if forensic_metadata:
                    parsed_metadata['color_info'].update(forensic_metadata)
                
                # Try raw atom/box analysis for MP4/MOV files
                atom_metadata = self.extract_atom_metadata(file_path)
                if atom_metadata:
                    parsed_metadata['color_info'].update(atom_metadata)
                
                # Try RAW BINARY FORENSIC ANALYSIS - reads every byte!
                raw_forensic_metadata = self.extract_raw_forensic_metadata(file_path)
                if raw_forensic_metadata:
                    parsed_metadata['color_info'].update(raw_forensic_metadata)
            else:
                # For specific camera brands, use optimized extraction
                if self.camera_brand == "Canon":
                    canon_metadata = self.extract_canon_metadata(file_path)
                    if canon_metadata:
                        parsed_metadata['color_info'].update(canon_metadata)
                elif self.camera_brand == "Nikon":
                    nikon_metadata = self.extract_nikon_metadata(file_path)
                    if nikon_metadata:
                        parsed_metadata['color_info'].update(nikon_metadata)
                elif self.camera_brand == "Panasonic":
                    panasonic_metadata = self.extract_panasonic_metadata(file_path)
                    if panasonic_metadata:
                        parsed_metadata['color_info'].update(panasonic_metadata)
                elif self.camera_brand == "Blackmagic":
                    blackmagic_metadata = self.extract_blackmagic_metadata(file_path)
                    if blackmagic_metadata:
                        parsed_metadata['color_info'].update(blackmagic_metadata)
                elif self.camera_brand == "RED":
                    red_metadata = self.extract_red_metadata(file_path)
                    if red_metadata:
                        parsed_metadata['color_info'].update(red_metadata)
                elif self.camera_brand == "ARRI":
                    arri_metadata = self.extract_arri_metadata(file_path)
                    if arri_metadata:
                        parsed_metadata['color_info'].update(arri_metadata)
                elif self.camera_brand == "Apple":
                    apple_metadata = self.extract_apple_metadata(file_path)
                    if apple_metadata:
                        parsed_metadata['color_info'].update(apple_metadata)
                elif self.camera_brand == "DJI":
                    dji_metadata = self.extract_dji_metadata(file_path)
                    if dji_metadata:
                        parsed_metadata['color_info'].update(dji_metadata)
                elif self.camera_brand == "Fujifilm":
                    fujifilm_metadata = self.extract_fujifilm_metadata(file_path)
                    if fujifilm_metadata:
                        parsed_metadata['color_info'].update(fujifilm_metadata)
                elif self.camera_brand == "Kinefinity":
                    kinefinity_metadata = self.extract_kinefinity_metadata(file_path)
                    if kinefinity_metadata:
                        parsed_metadata['color_info'].update(kinefinity_metadata)
                elif self.camera_brand == "Sigma":
                    sigma_metadata = self.extract_sigma_metadata(file_path)
                    if sigma_metadata:
                        parsed_metadata['color_info'].update(sigma_metadata)
            

            
            return parsed_metadata
            
        except subprocess.TimeoutExpired:
            raise Exception("Analysis timed out")
        except json.JSONDecodeError:
            raise Exception("Invalid JSON response from ffprobe")
        except FileNotFoundError:
            raise Exception("ffprobe not found. Please install FFmpeg.")
    
    def extract_sony_metadata_alternative(self, file_path):
        """Try alternative methods to extract Sony metadata"""
        sony_metadata = {}
        
        try:
            # Try with different ffprobe options for Sony files
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                file_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if result.returncode == 0:
                try:
                    alt_metadata = json.loads(result.stdout)
                    
                    # Check format tags
                    if 'format' in alt_metadata and 'tags' in alt_metadata['format']:
                        for key, value in alt_metadata['format']['tags'].items():
                            if any(term in key.lower() for term in ['sony', 'slog', 'rec', 'gamma']):
                                sony_metadata[f'alt_format_{key}'] = value
                    
                    # Check stream tags
                    if 'streams' in alt_metadata and len(alt_metadata['streams']) > 0:
                        stream = alt_metadata['streams'][0]
                        if 'tags' in stream:
                            for key, value in stream['tags'].items():
                                if any(term in key.lower() for term in ['sony', 'slog', 'rec', 'gamma']):
                                    sony_metadata[f'alt_stream_{key}'] = value
                except:
                    pass
            
            # Try with exiftool if available (often better for Sony metadata)
            try:
                # Try multiple exiftool approaches for maximum metadata extraction
                exif_cmd = ['exiftool', '-j', '-n', '-a', '-G', '-u', '-U', file_path]
                exif_result = subprocess.run(exif_cmd, capture_output=True, text=True, timeout=15)
                if exif_result.returncode == 0:
                    try:
                        exif_data = json.loads(exif_result.stdout)
                        if exif_data and len(exif_data) > 0:
                            exif = exif_data[0]
                            for key, value in exif.items():
                                # Capture comprehensive metadata - expanded list
                                if any(term in key.lower() for term in [
                                    'sony', 'slog', 'rec', 'gamma', 'gamut', 'color', 'transfer',
                                    'picture', 'profile', 'shooting', 'white', 'balance', 'iso',
                                    'exposure', 'aperture', 'focus', 'lens', 'camera', 'model',
                                    'matrix', 'primaries', 'space', 'range', 'chroma', 'mastering',
                                    'hdr', 'luminance', 'chroma', 'subsampling', 'bit', 'depth',
                                    'codec', 'profile', 'level', 'pixel', 'format', 'frame',
                                    'rate', 'bitrate', 'compression', 'quality', 'metadata',
                                    'creation', 'modification', 'duration', 'size', 'dimensions',
                                    'resolution', 'aspect', 'ratio', 'field', 'order', 'scan',
                                    'type', 'progressive', 'interlaced', 'stereo', '3d', 'vr'
                                ]):
                                    sony_metadata[f'exif_{key}'] = value
                    except:
                        pass
                
                # Try exiftool with different options for Sony-specific data
                sony_exif_cmd = ['exiftool', '-j', '-n', '-a', '-G', '-u', '-U', '-Sony:all', file_path]
                sony_exif_result = subprocess.run(sony_exif_cmd, capture_output=True, text=True, timeout=15)
                if sony_exif_result.returncode == 0:
                    try:
                        sony_exif_data = json.loads(sony_exif_result.stdout)
                        if sony_exif_data and len(sony_exif_data) > 0:
                            sony_exif = sony_exif_data[0]
                            for key, value in sony_exif.items():
                                if 'sony' in key.lower() or any(term in key.lower() for term in ['slog', 'gamma', 'profile']):
                                    sony_metadata[f'sony_exif_{key}'] = value
                                
                                # Specifically look for S-Log 3 gamma equation parameters
                                if any(term in key.lower() for term in ['gamma', 'transfer', 'curve', 'equation', 'coefficient']):
                                    if '3' in str(value) or 'slog' in str(value).lower():
                                        sony_metadata[f'slog3_gamma_{key}'] = value
                    except:
                        pass
                        
            except FileNotFoundError:
                pass  # exiftool not available
            
            # Try MediaInfo for additional metadata (often used by professional tools)
            try:
                # Try multiple MediaInfo approaches
                mediainfo_cmd = ['mediainfo', '--Output=JSON', '--Full', file_path]
                mediainfo_result = subprocess.run(mediainfo_cmd, capture_output=True, text=True, timeout=15)
                if mediainfo_result.returncode == 0:
                    try:
                        mediainfo_data = json.loads(mediainfo_result.stdout)
                        if 'media' in mediainfo_data and 'track' in mediainfo_data['media']:
                            for track in mediainfo_data['media']['track']:
                                if track.get('@type') == 'Video':
                                    for key, value in track.items():
                                        if any(term in key.lower() for term in [
                                            'color', 'transfer', 'matrix', 'primaries', 'range',
                                            'gamma', 'space', 'chroma', 'white', 'mastering',
                                            'hdr', 'luminance', 'mastering', 'display', 'light',
                                            'max', 'min', 'peak', 'average', 'format', 'profile',
                                            'level', 'bit', 'depth', 'subsampling', 'pixel',
                                            'frame', 'rate', 'scan', 'type', 'progressive',
                                            'interlaced', 'stereo', '3d', 'vr', 'metadata'
                                        ]):
                                            sony_metadata[f'mediainfo_{key}'] = value
                    except:
                        pass
                
                # Try MediaInfo with different output format for more details
                mediainfo_detailed_cmd = ['mediainfo', '--Output=JSON', '--Full', '--Details=1', file_path]
                mediainfo_detailed_result = subprocess.run(mediainfo_detailed_cmd, capture_output=True, text=True, timeout=15)
                if mediainfo_detailed_result.returncode == 0:
                    try:
                        mediainfo_detailed_data = json.loads(mediainfo_detailed_result.stdout)
                        if 'media' in mediainfo_detailed_data and 'track' in mediainfo_detailed_data['media']:
                            for track in mediainfo_detailed_data['media']['track']:
                                if track.get('@type') == 'Video':
                                    for key, value in track.items():
                                        if any(term in key.lower() for term in [
                                            'color', 'transfer', 'matrix', 'primaries', 'range',
                                            'gamma', 'space', 'chroma', 'white', 'mastering',
                                            'hdr', 'luminance', 'mastering', 'display', 'light',
                                            'max', 'min', 'peak', 'average', 'format', 'profile',
                                            'level', 'bit', 'depth', 'subsampling', 'pixel',
                                            'frame', 'rate', 'scan', 'type', 'progressive',
                                            'interlaced', 'stereo', '3d', 'vr', 'metadata'
                                        ]):
                                            sony_metadata[f'mediainfo_detailed_{key}'] = value
                    except:
                        pass
                        
            except FileNotFoundError:
                pass  # mediainfo not available
                
        except Exception:
            pass  # Ignore errors in alternative extraction
        
        return sony_metadata
    
    def extract_comprehensive_metadata(self, file_path):
        """Extract comprehensive metadata using multiple advanced techniques"""
        comprehensive_metadata = {}
        
        try:
            # Try ffprobe with more specific options for color metadata
            color_cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=color_space,color_transfer,color_primaries,color_range,color_trc,chroma_location,field_order,pix_fmt',
                '-of', 'csv=p=0:s=x',
                file_path
            ]
            
            color_result = subprocess.run(color_cmd, capture_output=True, text=True, timeout=10)
            if color_result.returncode == 0 and color_result.stdout.strip():
                # Parse the CSV output
                values = color_result.stdout.strip().split('x')
                fields = ['color_space', 'color_transfer', 'color_primaries', 'color_range', 'color_trc', 'chroma_location', 'field_order', 'pix_fmt']
                for i, value in enumerate(values):
                    if i < len(fields) and value and value != 'N/A':
                        comprehensive_metadata[f'detailed_{fields[i]}'] = value
            
            # Try ffprobe with side data extraction
            side_data_cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-select_streams', 'v:0',
                '-show_entries', 'side_data',
                '-print_format', 'json',
                file_path
            ]
            
            side_result = subprocess.run(side_data_cmd, capture_output=True, text=True, timeout=10)
            if side_result.returncode == 0:
                try:
                    side_data = json.loads(side_result.stdout)
                    if 'streams' in side_data and len(side_data['streams']) > 0:
                        stream = side_data['streams'][0]
                        if 'side_data_list' in stream:
                            for side_data_item in stream['side_data_list']:
                                side_type = side_data_item.get('side_data_type', '')
                                if 'color' in side_type.lower() or 'hdr' in side_type.lower() or 'mastering' in side_type.lower():
                                    for key, value in side_data_item.items():
                                        if key != 'side_data_type':
                                            comprehensive_metadata[f'side_data_{side_type}_{key}'] = value
                except:
                    pass
            
            # Try to extract raw stream info with all available fields
            full_stream_cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-select_streams', 'v:0',
                '-show_entries', 'stream',
                '-print_format', 'json',
                file_path
            ]
            
            # Try ffprobe with packet analysis for more detailed metadata
            packet_cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-select_streams', 'v:0',
                '-show_packets',
                '-show_frames',
                '-print_format', 'json',
                '-read_intervals', '0%+1',  # Read first frame/packet
                file_path
            ]
            
            full_result = subprocess.run(full_stream_cmd, capture_output=True, text=True, timeout=10)
            if full_result.returncode == 0:
                try:
                    full_data = json.loads(full_result.stdout)
                    if 'streams' in full_data and len(full_data['streams']) > 0:
                        stream = full_data['streams'][0]
                        # Look for any field that might contain color information
                        for key, value in stream.items():
                            if any(term in key.lower() for term in [
                                'color', 'transfer', 'matrix', 'primaries', 'range', 'gamma',
                                'space', 'chroma', 'white', 'mastering', 'hdr', 'luminance'
                            ]):
                                if key not in comprehensive_metadata:  # Don't overwrite existing data
                                    comprehensive_metadata[f'full_stream_{key}'] = value
                except:
                    pass
                    
        except Exception:
            pass  # Ignore errors in comprehensive extraction
        
        return comprehensive_metadata
    
    def extract_binary_metadata(self, file_path):
        """Extract metadata by analyzing binary data patterns"""
        binary_metadata = {}
        
        try:
            # Try to extract metadata using hexdump and pattern matching
            hexdump_cmd = ['hexdump', '-C', '-n', '8192', file_path]  # First 8KB
            hexdump_result = subprocess.run(hexdump_cmd, capture_output=True, text=True, timeout=10)
            if hexdump_result.returncode == 0:
                hex_data = hexdump_result.stdout.lower()
                
                # Look for common metadata patterns
                patterns = {
                    'slog': ['slog', 's-log', 'sony log'],
                    'gamma': ['gamma', 'transfer'],
                    'color': ['color', 'colour', 'space', 'primaries'],
                    'rec': ['rec709', 'rec2020', 'bt709', 'bt2020'],
                    'hdr': ['hdr', 'hlg', 'pq', 'smpte2084'],
                    'sony': ['sony', 'ilce', 'ilme', 'fx', 'fs']
                }
                
                for pattern_name, pattern_list in patterns.items():
                    for pattern in pattern_list:
                        if pattern in hex_data:
                            # Find the context around the pattern
                            lines = hex_data.split('\n')
                            for line in lines:
                                if pattern in line:
                                    # Extract some context
                                    start = max(0, line.find(pattern) - 20)
                                    end = min(len(line), line.find(pattern) + len(pattern) + 20)
                                    context = line[start:end]
                                    binary_metadata[f'hex_{pattern_name}_{pattern}'] = context.strip()
                                    break
        except Exception:
            pass
        
        return binary_metadata
    
    def extract_ultra_comprehensive_metadata(self, file_path):
        """Extract absolutely every possible metadata using all available methods"""
        ultra_metadata = {}
        
        try:
            # 1. Try ffprobe with maximum verbosity and all possible options
            ultra_ffprobe_cmd = [
                'ffprobe',
                '-v', 'trace',  # Maximum verbosity
                '-hide_banner',
                '-print_format', 'json',
                '-show_error',
                '-show_format',
                '-show_streams',
                '-show_programs',
                '-show_chapters',
                '-show_private_data',
                '-show_versions',
                '-show_pixel_formats',
                '-show_library_versions',
                '-show_data',
                '-show_side_data',
                file_path
            ]
            
            ultra_result = subprocess.run(ultra_ffprobe_cmd, capture_output=True, text=True, timeout=30)
            if ultra_result.returncode == 0:
                try:
                    ultra_data = json.loads(ultra_result.stdout)
                    # Extract everything
                    for key, value in ultra_data.items():
                        if isinstance(value, dict):
                            for subkey, subvalue in value.items():
                                ultra_metadata[f'ultra_ffprobe_{key}_{subkey}'] = str(subvalue)[:500]  # Limit length
                        elif isinstance(value, list):
                            for i, item in enumerate(value):
                                if isinstance(item, dict):
                                    for subkey, subvalue in item.items():
                                        ultra_metadata[f'ultra_ffprobe_{key}_{i}_{subkey}'] = str(subvalue)[:500]
                        else:
                            ultra_metadata[f'ultra_ffprobe_{key}'] = str(value)[:500]
                except:
                    pass
            
            # 2. Try mkvinfo if available (for MKV files)
            if file_path.lower().endswith('.mkv'):
                try:
                    mkvinfo_cmd = ['mkvinfo', '--output-charset', 'UTF-8', file_path]
                    mkv_result = subprocess.run(mkvinfo_cmd, capture_output=True, text=True, timeout=15)
                    if mkv_result.returncode == 0:
                        mkv_lines = mkv_result.stdout.split('\n')
                        for i, line in enumerate(mkv_lines):
                            if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'primaries', 'matrix']):
                                ultra_metadata[f'mkvinfo_line_{i}'] = line.strip()[:200]
                except FileNotFoundError:
                    pass
            
            # 3. Try mp4info if available (for MP4 files)
            if file_path.lower().endswith('.mp4'):
                try:
                    mp4info_cmd = ['mp4info', file_path]
                    mp4_result = subprocess.run(mp4info_cmd, capture_output=True, text=True, timeout=15)
                    if mp4_result.returncode == 0:
                        mp4_lines = mp4_result.stdout.split('\n')
                        for i, line in enumerate(mp4_lines):
                            if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'primaries', 'matrix']):
                                ultra_metadata[f'mp4info_line_{i}'] = line.strip()[:200]
                except FileNotFoundError:
                    pass
            
            # 4. Try strings command to find text metadata
            try:
                strings_cmd = ['strings', '-n', '4', file_path]
                strings_result = subprocess.run(strings_cmd, capture_output=True, text=True, timeout=20)
                if strings_result.returncode == 0:
                    strings_lines = strings_result.stdout.split('\n')
                    for i, line in enumerate(strings_lines):
                        line_lower = line.lower()
                        if any(term in line_lower for term in [
                            'slog', 's-log', 'gamma', 'color', 'transfer', 'primaries', 'matrix',
                            'sony', 'rec709', 'rec2020', 'bt709', 'bt2020', 'hdr', 'hlg', 'pq'
                        ]):
                            ultra_metadata[f'strings_match_{i}'] = line.strip()[:100]
                        if i > 1000:  # Limit to avoid too much data
                            break
            except FileNotFoundError:
                pass
            
            # 5. Try xxd for hexadecimal analysis
            try:
                xxd_cmd = ['xxd', '-l', '16384', file_path]  # First 16KB
                xxd_result = subprocess.run(xxd_cmd, capture_output=True, text=True, timeout=10)
                if xxd_result.returncode == 0:
                    xxd_lines = xxd_result.stdout.split('\n')
                    for i, line in enumerate(xxd_lines):
                        if any(pattern in line.lower() for pattern in [
                            'slog', 'gamma', 'color', 'sony', 'rec', 'bt', 'hlg', 'pq'
                        ]):
                            ultra_metadata[f'xxd_match_{i}'] = line.strip()[:150]
            except FileNotFoundError:
                pass
            
            # 6. Try file command for file type analysis
            try:
                file_cmd = ['file', '-b', file_path]
                file_result = subprocess.run(file_cmd, capture_output=True, text=True, timeout=5)
                if file_result.returncode == 0:
                    ultra_metadata['file_type_analysis'] = file_result.stdout.strip()
            except FileNotFoundError:
                pass
            
            # 7. Try additional exiftool extraction with maximum verbosity
            try:
                exiftool_ultra_cmd = ['exiftool', '-j', '-n', '-a', '-G', '-u', '-U', '-v', '-all', file_path]
                exiftool_ultra_result = subprocess.run(exiftool_ultra_cmd, capture_output=True, text=True, timeout=20)
                if exiftool_ultra_result.returncode == 0:
                    try:
                        exiftool_ultra_data = json.loads(exiftool_ultra_result.stdout)
                        if exiftool_ultra_data and len(exiftool_ultra_data) > 0:
                            exif_ultra = exiftool_ultra_data[0]
                            for key, value in exif_ultra.items():
                                ultra_metadata[f'exiftool_ultra_{key}'] = str(value)[:300]
                    except:
                        # If JSON parsing fails, extract from stderr which might have more info
                        if exiftool_ultra_result.stderr:
                            stderr_lines = exiftool_ultra_result.stderr.split('\n')
                            for i, line in enumerate(stderr_lines):
                                if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'sony']):
                                    ultra_metadata[f'exiftool_stderr_{i}'] = line.strip()[:200]
            except FileNotFoundError:
                pass
            
        except Exception as e:
            ultra_metadata['extraction_error'] = str(e)
        
        return ultra_metadata
    
    def extract_forensic_metadata(self, file_path):
        """Extract metadata using forensic-level analysis techniques"""
        forensic_metadata = {}
        
        try:
            # 1. Extract all possible FFprobe data with different formats
            ffprobe_formats = ['json', 'csv', 'flat', 'ini']
            for fmt in ffprobe_formats:
                try:
                    forensic_cmd = [
                        'ffprobe',
                        '-v', 'error',
                        '-show_entries', 'stream_tags:format_tags:stream_disposition:stream:format',
                        '-print_format', fmt,
                        file_path
                    ]
                    result = subprocess.run(forensic_cmd, capture_output=True, text=True, timeout=15)
                    if result.returncode == 0 and result.stdout.strip():
                        forensic_metadata[f'ffprobe_{fmt}_output'] = result.stdout.strip()[:1000]
                except:
                    pass
            
            # 2. Extract container-specific metadata
            file_ext = file_path.lower().split('.')[-1]
            
            # For MP4/MOV files - extract atom structure
            if file_ext in ['mp4', 'mov', 'm4v']:
                try:
                    # Use AtomicParsley if available
                    atomic_cmd = ['AtomicParsley', file_path, '-t']
                    atomic_result = subprocess.run(atomic_cmd, capture_output=True, text=True, timeout=15)
                    if atomic_result.returncode == 0:
                        atomic_lines = atomic_result.stdout.split('\n')
                        for i, line in enumerate(atomic_lines):
                            if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'primaries', 'colr']):
                                forensic_metadata[f'atomic_parsley_{i}'] = line.strip()[:200]
                except FileNotFoundError:
                    pass
                
                # Try mp4dump
                try:
                    mp4dump_cmd = ['mp4dump', file_path]
                    mp4dump_result = subprocess.run(mp4dump_cmd, capture_output=True, text=True, timeout=20)
                    if mp4dump_result.returncode == 0:
                        mp4dump_lines = mp4dump_result.stdout.split('\n')
                        for i, line in enumerate(mp4dump_lines):
                            if any(term in line.lower() for term in ['colr', 'gama', 'fiel', 'clap', 'pasp']):
                                forensic_metadata[f'mp4dump_{i}'] = line.strip()[:300]
                except FileNotFoundError:
                    pass
            
            # 3. Try dd to extract specific byte ranges
            try:
                # Extract first 64KB for header analysis
                dd_cmd = ['dd', f'if={file_path}', 'bs=1024', 'count=64', '2>/dev/null']
                dd_result = subprocess.run(dd_cmd, capture_output=True, shell=False, timeout=10)
                if dd_result.returncode == 0:
                    # Search for specific patterns in the header
                    header_data = dd_result.stdout
                    
                    # Look for color-related atoms/boxes
                    color_patterns = [
                        b'colr', b'gama', b'fiel', b'clap', b'pasp',
                        b'slog', b'sony', b'rec709', b'rec2020'
                    ]
                    
                    for pattern in color_patterns:
                        if pattern in header_data:
                            # Find the position and extract context
                            pos = header_data.find(pattern)
                            if pos >= 0:
                                start = max(0, pos - 20)
                                end = min(len(header_data), pos + 50)
                                context = header_data[start:end]
                                forensic_metadata[f'dd_pattern_{pattern.decode("utf-8", errors="ignore")}'] = str(context)[:200]
            except:
                pass
            
            # 4. Try od (octal dump) for different perspectives
            try:
                od_cmd = ['od', '-t', 'x1z', '-N', '8192', file_path]
                od_result = subprocess.run(od_cmd, capture_output=True, text=True, timeout=10)
                if od_result.returncode == 0:
                    od_lines = od_result.stdout.split('\n')
                    for i, line in enumerate(od_lines):
                        if any(pattern in line.lower() for pattern in ['slog', 'gamma', 'color', 'sony', 'rec']):
                            forensic_metadata[f'od_match_{i}'] = line.strip()[:200]
            except FileNotFoundError:
                pass
            
            # 5. Try ffmpeg with different demuxers
            demuxers = ['mov,mp4,m4a,3gp,3g2,mj2', 'matroska,webm', 'avi']
            for demuxer in demuxers:
                try:
                    ffmpeg_demux_cmd = [
                        'ffmpeg',
                        '-f', demuxer,
                        '-i', file_path,
                        '-f', 'null',
                        '-v', 'info',
                        '-'
                    ]
                    demux_result = subprocess.run(ffmpeg_demux_cmd, capture_output=True, text=True, timeout=10)
                    if demux_result.stderr:
                        demux_lines = demux_result.stderr.split('\n')
                        for i, line in enumerate(demux_lines):
                            if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'primaries']):
                                forensic_metadata[f'ffmpeg_demux_{demuxer.split(",")[0]}_{i}'] = line.strip()[:200]
                except:
                    pass
            
            # 6. Try raw metadata extraction with different tools
            tools_to_try = [
                (['identify', '-verbose', file_path], 'imagemagick'),
                (['ffprobe', '-v', 'trace', '-i', file_path], 'ffprobe_trace'),
                (['soxi', file_path], 'sox'),
            ]
            
            for cmd, tool_name in tools_to_try:
                try:
                    tool_result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
                    if tool_result.returncode == 0 and tool_result.stdout:
                        lines = tool_result.stdout.split('\n')
                        for i, line in enumerate(lines):
                            if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'sony', 'slog']):
                                forensic_metadata[f'{tool_name}_match_{i}'] = line.strip()[:200]
                    elif tool_result.stderr:
                        lines = tool_result.stderr.split('\n')
                        for i, line in enumerate(lines):
                            if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'sony', 'slog']):
                                forensic_metadata[f'{tool_name}_stderr_{i}'] = line.strip()[:200]
                except FileNotFoundError:
                    pass
                except Exception:
                    pass
            
        except Exception as e:
            forensic_metadata['forensic_error'] = str(e)
        
        return forensic_metadata
    
    def extract_atom_metadata(self, file_path):
        """Extract raw atom/box metadata for MP4/MOV files"""
        atom_metadata = {}
        
        try:
            file_ext = file_path.lower().split('.')[-1]
            if file_ext not in ['mp4', 'mov', 'm4v']:
                return atom_metadata
            
            # 1. Manual atom parsing using Python
            try:
                with open(file_path, 'rb') as f:
                    # Read first 100KB to find atoms
                    data = f.read(102400)
                    
                    # Common color-related atoms
                    color_atoms = [
                        b'colr',  # Color information
                        b'gama',  # Gamma level
                        b'fiel',  # Field/frame info
                        b'clap',  # Clean aperture
                        b'pasp',  # Pixel aspect ratio
                        b'mdcv',  # Mastering display color volume
                        b'clli',  # Content light level info
                    ]
                    
                    for atom in color_atoms:
                        pos = 0
                        count = 0
                        while pos < len(data) - 8:
                            pos = data.find(atom, pos)
                            if pos == -1:
                                break
                            
                            # Extract atom size (4 bytes before atom name)
                            if pos >= 4:
                                size_bytes = data[pos-4:pos]
                                size = int.from_bytes(size_bytes, byteorder='big')
                                
                                # Extract atom data
                                start = max(0, pos - 4)
                                end = min(len(data), pos + size if size > 0 and size < 1000 else pos + 64)
                                atom_data = data[start:end]
                                
                                atom_metadata[f'atom_{atom.decode("utf-8", errors="ignore")}_{count}'] = str(atom_data)[:300]
                                count += 1
                            
                            pos += 4
                            if count > 10:  # Limit to avoid too much data
                                break
            except Exception:
                pass
            
            # 2. Try qtfaststart for additional atom info
            try:
                # This is a conceptual approach - qtfaststart might not have CLI
                qtfast_cmd = ['python3', '-c', f'''
import struct
with open("{file_path}", "rb") as f:
    data = f.read(8192)
    # Look for specific patterns
    atoms_found = []
    for i in range(len(data) - 4):
        if data[i:i+4] in [b"colr", b"gama", b"fiel"]:
            atoms_found.append((i, data[i:i+4]))
    for pos, atom in atoms_found:
        print(f"{{pos}}: {{atom}}")
''']
                qtfast_result = subprocess.run(qtfast_cmd, capture_output=True, text=True, timeout=10)
                if qtfast_result.stdout:
                    atom_metadata['qtfaststart_atoms'] = qtfast_result.stdout.strip()
            except:
                pass
            
            # 3. Try MP4Box for detailed atom structure
            try:
                mp4box_cmd = ['MP4Box', '-info', file_path]
                mp4box_result = subprocess.run(mp4box_cmd, capture_output=True, text=True, timeout=15)
                if mp4box_result.returncode == 0:
                    mp4box_lines = mp4box_result.stdout.split('\n')
                    for i, line in enumerate(mp4box_lines):
                        if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'primaries', 'colr']):
                            atom_metadata[f'mp4box_{i}'] = line.strip()[:200]
            except FileNotFoundError:
                pass
            
            # 4. Try gpac for additional analysis
            try:
                gpac_cmd = ['gpac', '-i', file_path, '-info']
                gpac_result = subprocess.run(gpac_cmd, capture_output=True, text=True, timeout=15)
                if gpac_result.returncode == 0:
                    gpac_lines = gpac_result.stdout.split('\n')
                    for i, line in enumerate(gpac_lines):
                        if any(term in line.lower() for term in ['color', 'gamma', 'transfer', 'primaries']):
                            atom_metadata[f'gpac_{i}'] = line.strip()[:200]
            except FileNotFoundError:
                pass
            
            # 5. Raw byte sequence analysis for specific Sony patterns
            try:
                with open(file_path, 'rb') as f:
                    # Sony-specific patterns in binary
                    sony_patterns = [
                        b'SONY',
                        b'ILCE',  # Sony camera model prefix
                        b'ILME',  # Sony camera model prefix
                        b'FX3',
                        b'FX6',
                        b'FX9',
                        b'A7S',
                        b'slog3',
                        b'S-Log3',
                        b'SGamut3',
                        b'Cine',
                    ]
                    
                    data = f.read(1048576)  # Read first 1MB
                    for pattern in sony_patterns:
                        pos = data.find(pattern)
                        if pos >= 0:
                            # Extract context around the pattern
                            start = max(0, pos - 50)
                            end = min(len(data), pos + 100)
                            context = data[start:end]
                            atom_metadata[f'sony_pattern_{pattern.decode("utf-8", errors="ignore")}'] = str(context)[:300]
            except Exception:
                pass
            
        except Exception as e:
            atom_metadata['atom_error'] = str(e)
        
        return atom_metadata
    
    def extract_raw_forensic_metadata(self, file_path):
        """RAW BINARY FORENSIC ANALYSIS - reads every byte of the file!"""
        raw_metadata = {}
        
        try:
            # Get file size
            file_size = os.path.getsize(file_path)
            raw_metadata['file_size_bytes'] = str(file_size)
            
            # Read the ENTIRE file into memory for analysis
            with open(file_path, 'rb') as f:
                entire_file = f.read()
            
            # 1. SEARCH FOR ALL POSSIBLE COLOR/GAMMA PATTERNS
            color_patterns = [
                # Standard color space patterns
                b'color_space', b'color_transfer', b'color_primaries', b'color_range',
                b'colorspace', b'colortransfer', b'colorprimaries', b'colorrange',
                b'COLOR_SPACE', b'COLOR_TRANSFER', b'COLOR_PRIMARIES', b'COLOR_RANGE',
                
                # Gamma patterns
                b'gamma', b'GAMMA', b'Gamma', b'gama', b'GAMA',
                b'transfer', b'TRANSFER', b'Transfer',
                b'primaries', b'PRIMARIES', b'Primaries',
                
                # Sony-specific patterns
                b'slog', b'SLOG', b'Slog', b's-log', b'S-LOG', b'S-Log',
                b'slog3', b'SLOG3', b'Slog3', b's-log3', b'S-LOG3', b'S-Log3',
                b'slog2', b'SLOG2', b'Slog2', b's-log2', b'S-LOG2', b'S-Log2',
                b'sgamut', b'SGAMUT', b'Sgamut', b's-gamut', b'S-GAMUT', b'S-Gamut',
                b'sgamut3', b'SGAMUT3', b'Sgamut3', b's-gamut3', b'S-GAMUT3', b'S-Gamut3',
                b'sgamut3cine', b'SGAMUT3CINE', b'Sgamut3Cine', b's-gamut3-cine', b'S-GAMUT3-CINE',
                
                # Camera model patterns
                b'ILCE', b'ilce', b'ILME', b'ilme', b'FX3', b'fx3', b'FX6', b'fx6', b'FX9', b'fx9',
                b'A7S', b'a7s', b'A7S3', b'a7s3', b'A7S4', b'a7s4',
                b'SONY', b'sony', b'Sony',
                
                # Picture Profile patterns
                b'picture_profile', b'PICTURE_PROFILE', b'Picture_Profile',
                b'pp', b'PP', b'profile', b'PROFILE', b'Profile',
                
                # Rec patterns
                b'rec709', b'REC709', b'Rec709', b'rec2020', b'REC2020', b'Rec2020',
                b'rec2100', b'REC2100', b'Rec2100', b'rec601', b'REC601', b'Rec601',
                
                # HDR patterns
                b'hdr', b'HDR', b'Hdr', b'hlg', b'HLG', b'Hlg', b'pq', b'PQ', b'Pq',
                b'bt2020', b'BT2020', b'Bt2020', b'bt709', b'BT709', b'Bt709',
                
                # Container-specific atoms
                b'colr', b'COLR', b'Colr', b'gama', b'GAMA', b'Gama',
                b'fiel', b'FIEL', b'Fiel', b'clap', b'CLAP', b'Clap',
                b'pasp', b'PASP', b'Pasp', b'mdcv', b'MDCV', b'Mdcv',
                b'clli', b'CLLI', b'Clli',
                
                # Metadata patterns
                b'metadata', b'METADATA', b'Metadata', b'meta', b'META', b'Meta',
                b'tag', b'TAG', b'Tag', b'info', b'INFO', b'Info',
                
                # Codec patterns that might contain color info
                b'x264', b'X264', b'h264', b'H264', b'h265', b'H265', b'hevc', b'HEVC',
                b'prores', b'PRORES', b'ProRes', b'dnxhd', b'DNXHD', b'DNxHD',
                
                # Professional video patterns
                b'cinema', b'CINEMA', b'Cinema', b'film', b'FILM', b'Film',
                b'log', b'LOG', b'Log', b'linear', b'LINEAR', b'Linear',
                b'raw', b'RAW', b'Raw', b'logc', b'LOGC', b'LogC',
            ]
            
            # Search for each pattern in the entire file
            for pattern in color_patterns:
                positions = []
                pos = 0
                while True:
                    pos = entire_file.find(pattern, pos)
                    if pos == -1:
                        break
                    positions.append(pos)
                    pos += 1
                
                if positions:
                    raw_metadata[f'raw_pattern_{pattern.decode("utf-8", errors="ignore")}_found'] = f"Found at {len(positions)} positions: {positions[:5]}"
                    
                    # Extract context around first occurrence
                    if positions:
                        pos = positions[0]
                        start = max(0, pos - 100)
                        end = min(len(entire_file), pos + 200)
                        context = entire_file[start:end]
                        
                        # Try to decode as text
                        try:
                            text_context = context.decode('utf-8', errors='ignore')
                            raw_metadata[f'raw_context_{pattern.decode("utf-8", errors="ignore")}'] = text_context[:500]
                        except:
                            raw_metadata[f'raw_context_{pattern.decode("utf-8", errors="ignore")}'] = str(context)[:500]
            
            # 2. SEARCH FOR TEXT STRINGS IN BINARY
            try:
                # Use strings command to extract all text
                strings_cmd = ['strings', '-n', '4', file_path]
                strings_result = subprocess.run(strings_cmd, capture_output=True, text=True, timeout=30)
                if strings_result.returncode == 0:
                    all_strings = strings_result.stdout.split('\n')
                    
                    # Filter for color/gamma related strings
                    color_strings = []
                    for string in all_strings:
                        string_lower = string.lower()
                        if any(term in string_lower for term in [
                            'color', 'gamma', 'transfer', 'primaries', 'range',
                            'slog', 'sgamut', 'sony', 'ilce', 'ilme', 'fx3', 'fx6', 'fx9',
                            'a7s', 'rec709', 'rec2020', 'hdr', 'hlg', 'pq',
                            'picture', 'profile', 'log', 'cinema', 'film'
                        ]):
                            color_strings.append(string)
                    
                    for i, string in enumerate(color_strings[:50]):  # Limit to 50
                        raw_metadata[f'strings_color_{i}'] = string[:200]
            except:
                pass
            
            # 3. SEARCH FOR SPECIFIC BYTE SEQUENCES
            # Common color space byte patterns
            byte_patterns = [
                (b'\x00\x00\x00\x00', 'null_sequence'),
                (b'\xFF\xFF\xFF\xFF', 'max_sequence'),
                (b'\x00\x00\x00\x01', 'start_code'),
                (b'\x00\x00\x00\x02', 'start_code_2'),
                (b'\x00\x00\x00\x03', 'start_code_3'),
                (b'\x00\x00\x00\x04', 'start_code_4'),
                (b'\x00\x00\x00\x05', 'start_code_5'),
                (b'\x00\x00\x00\x06', 'start_code_6'),
                (b'\x00\x00\x00\x07', 'start_code_7'),
                (b'\x00\x00\x00\x08', 'start_code_8'),
                (b'\x00\x00\x00\x09', 'start_code_9'),
                (b'\x00\x00\x00\x0A', 'start_code_10'),
                (b'\x00\x00\x00\x0B', 'start_code_11'),
                (b'\x00\x00\x00\x0C', 'start_code_12'),
                (b'\x00\x00\x00\x0D', 'start_code_13'),
                (b'\x00\x00\x00\x0E', 'start_code_14'),
                (b'\x00\x00\x00\x0F', 'start_code_15'),
                (b'\x00\x00\x00\x10', 'start_code_16'),
                (b'\x00\x00\x00\x11', 'start_code_17'),
                (b'\x00\x00\x00\x12', 'start_code_18'),
                (b'\x00\x00\x00\x13', 'start_code_19'),
                (b'\x00\x00\x00\x14', 'start_code_20'),
                (b'\x00\x00\x00\x15', 'start_code_21'),
                (b'\x00\x00\x00\x16', 'start_code_22'),
                (b'\x00\x00\x00\x17', 'start_code_23'),
                (b'\x00\x00\x00\x18', 'start_code_24'),
                (b'\x00\x00\x00\x19', 'start_code_25'),
                (b'\x00\x00\x00\x1A', 'start_code_26'),
                (b'\x00\x00\x00\x1B', 'start_code_27'),
                (b'\x00\x00\x00\x1C', 'start_code_28'),
                (b'\x00\x00\x00\x1D', 'start_code_29'),
                (b'\x00\x00\x00\x1E', 'start_code_30'),
                (b'\x00\x00\x00\x1F', 'start_code_31'),
                (b'\x00\x00\x00\x20', 'start_code_32'),
                (b'\x00\x00\x00\x21', 'start_code_33'),
                (b'\x00\x00\x00\x22', 'start_code_34'),
                (b'\x00\x00\x00\x23', 'start_code_35'),
                (b'\x00\x00\x00\x24', 'start_code_36'),
                (b'\x00\x00\x00\x25', 'start_code_37'),
                (b'\x00\x00\x00\x26', 'start_code_38'),
                (b'\x00\x00\x00\x27', 'start_code_39'),
                (b'\x00\x00\x00\x28', 'start_code_40'),
                (b'\x00\x00\x00\x29', 'start_code_41'),
                (b'\x00\x00\x00\x2A', 'start_code_42'),
                (b'\x00\x00\x00\x2B', 'start_code_43'),
                (b'\x00\x00\x00\x2C', 'start_code_44'),
                (b'\x00\x00\x00\x2D', 'start_code_45'),
                (b'\x00\x00\x00\x2E', 'start_code_46'),
                (b'\x00\x00\x00\x2F', 'start_code_47'),
                (b'\x00\x00\x00\x30', 'start_code_48'),
                (b'\x00\x00\x00\x31', 'start_code_49'),
                (b'\x00\x00\x00\x32', 'start_code_50'),
                (b'\x00\x00\x00\x33', 'start_code_51'),
                (b'\x00\x00\x00\x34', 'start_code_52'),
                (b'\x00\x00\x00\x35', 'start_code_53'),
                (b'\x00\x00\x00\x36', 'start_code_54'),
                (b'\x00\x00\x00\x37', 'start_code_55'),
                (b'\x00\x00\x00\x38', 'start_code_56'),
                (b'\x00\x00\x00\x39', 'start_code_57'),
                (b'\x00\x00\x00\x3A', 'start_code_58'),
                (b'\x00\x00\x00\x3B', 'start_code_59'),
                (b'\x00\x00\x00\x3C', 'start_code_60'),
                (b'\x00\x00\x00\x3D', 'start_code_61'),
                (b'\x00\x00\x00\x3E', 'start_code_62'),
                (b'\x00\x00\x00\x3F', 'start_code_63'),
                (b'\x00\x00\x00\x40', 'start_code_64'),
                (b'\x00\x00\x00\x41', 'start_code_65'),
                (b'\x00\x00\x00\x42', 'start_code_66'),
                (b'\x00\x00\x00\x43', 'start_code_67'),
                (b'\x00\x00\x00\x44', 'start_code_68'),
                (b'\x00\x00\x00\x45', 'start_code_69'),
                (b'\x00\x00\x00\x46', 'start_code_70'),
                (b'\x00\x00\x00\x47', 'start_code_71'),
                (b'\x00\x00\x00\x48', 'start_code_72'),
                (b'\x00\x00\x00\x49', 'start_code_73'),
                (b'\x00\x00\x00\x4A', 'start_code_74'),
                (b'\x00\x00\x00\x4B', 'start_code_75'),
                (b'\x00\x00\x00\x4C', 'start_code_76'),
                (b'\x00\x00\x00\x4D', 'start_code_77'),
                (b'\x00\x00\x00\x4E', 'start_code_78'),
                (b'\x00\x00\x00\x4F', 'start_code_79'),
                (b'\x00\x00\x00\x50', 'start_code_80'),
                (b'\x00\x00\x00\x51', 'start_code_81'),
                (b'\x00\x00\x00\x52', 'start_code_82'),
                (b'\x00\x00\x00\x53', 'start_code_83'),
                (b'\x00\x00\x00\x54', 'start_code_84'),
                (b'\x00\x00\x00\x55', 'start_code_85'),
                (b'\x00\x00\x00\x56', 'start_code_86'),
                (b'\x00\x00\x00\x57', 'start_code_87'),
                (b'\x00\x00\x00\x58', 'start_code_88'),
                (b'\x00\x00\x00\x59', 'start_code_89'),
                (b'\x00\x00\x00\x5A', 'start_code_90'),
                (b'\x00\x00\x00\x5B', 'start_code_91'),
                (b'\x00\x00\x00\x5C', 'start_code_92'),
                (b'\x00\x00\x00\x5D', 'start_code_93'),
                (b'\x00\x00\x00\x5E', 'start_code_94'),
                (b'\x00\x00\x00\x5F', 'start_code_95'),
                (b'\x00\x00\x00\x60', 'start_code_96'),
                (b'\x00\x00\x00\x61', 'start_code_97'),
                (b'\x00\x00\x00\x62', 'start_code_98'),
                (b'\x00\x00\x00\x63', 'start_code_99'),
                (b'\x00\x00\x00\x64', 'start_code_100'),
                (b'\x00\x00\x00\x65', 'start_code_101'),
                (b'\x00\x00\x00\x66', 'start_code_102'),
                (b'\x00\x00\x00\x67', 'start_code_103'),
                (b'\x00\x00\x00\x68', 'start_code_104'),
                (b'\x00\x00\x00\x69', 'start_code_105'),
                (b'\x00\x00\x00\x6A', 'start_code_106'),
                (b'\x00\x00\x00\x6B', 'start_code_107'),
                (b'\x00\x00\x00\x6C', 'start_code_108'),
                (b'\x00\x00\x00\x6D', 'start_code_109'),
                (b'\x00\x00\x00\x6E', 'start_code_110'),
                (b'\x00\x00\x00\x6F', 'start_code_111'),
                (b'\x00\x00\x00\x70', 'start_code_112'),
                (b'\x00\x00\x00\x71', 'start_code_113'),
                (b'\x00\x00\x00\x72', 'start_code_114'),
                (b'\x00\x00\x00\x73', 'start_code_115'),
                (b'\x00\x00\x00\x74', 'start_code_116'),
                (b'\x00\x00\x00\x75', 'start_code_117'),
                (b'\x00\x00\x00\x76', 'start_code_118'),
                (b'\x00\x00\x00\x77', 'start_code_119'),
                (b'\x00\x00\x00\x78', 'start_code_120'),
                (b'\x00\x00\x00\x79', 'start_code_121'),
                (b'\x00\x00\x00\x7A', 'start_code_122'),
                (b'\x00\x00\x00\x7B', 'start_code_123'),
                (b'\x00\x00\x00\x7C', 'start_code_124'),
                (b'\x00\x00\x00\x7D', 'start_code_125'),
                (b'\x00\x00\x00\x7E', 'start_code_126'),
                (b'\x00\x00\x00\x7F', 'start_code_127'),
                (b'\x00\x00\x00\x80', 'start_code_128'),
                (b'\x00\x00\x00\x81', 'start_code_129'),
                (b'\x00\x00\x00\x82', 'start_code_130'),
                (b'\x00\x00\x00\x83', 'start_code_131'),
                (b'\x00\x00\x00\x84', 'start_code_132'),
                (b'\x00\x00\x00\x85', 'start_code_133'),
                (b'\x00\x00\x00\x86', 'start_code_134'),
                (b'\x00\x00\x00\x87', 'start_code_135'),
                (b'\x00\x00\x00\x88', 'start_code_136'),
                (b'\x00\x00\x00\x89', 'start_code_137'),
                (b'\x00\x00\x00\x8A', 'start_code_138'),
                (b'\x00\x00\x00\x8B', 'start_code_139'),
                (b'\x00\x00\x00\x8C', 'start_code_140'),
                (b'\x00\x00\x00\x8D', 'start_code_141'),
                (b'\x00\x00\x00\x8E', 'start_code_142'),
                (b'\x00\x00\x00\x8F', 'start_code_143'),
                (b'\x00\x00\x00\x90', 'start_code_144'),
                (b'\x00\x00\x00\x91', 'start_code_145'),
                (b'\x00\x00\x00\x92', 'start_code_146'),
                (b'\x00\x00\x00\x93', 'start_code_147'),
                (b'\x00\x00\x00\x94', 'start_code_148'),
                (b'\x00\x00\x00\x95', 'start_code_149'),
                (b'\x00\x00\x00\x96', 'start_code_150'),
                (b'\x00\x00\x00\x97', 'start_code_151'),
                (b'\x00\x00\x00\x98', 'start_code_152'),
                (b'\x00\x00\x00\x99', 'start_code_153'),
                (b'\x00\x00\x00\x9A', 'start_code_154'),
                (b'\x00\x00\x00\x9B', 'start_code_155'),
                (b'\x00\x00\x00\x9C', 'start_code_156'),
                (b'\x00\x00\x00\x9D', 'start_code_157'),
                (b'\x00\x00\x00\x9E', 'start_code_158'),
                (b'\x00\x00\x00\x9F', 'start_code_159'),
                (b'\x00\x00\x00\xA0', 'start_code_160'),
                (b'\x00\x00\x00\xA1', 'start_code_161'),
                (b'\x00\x00\x00\xA2', 'start_code_162'),
                (b'\x00\x00\x00\xA3', 'start_code_163'),
                (b'\x00\x00\x00\xA4', 'start_code_164'),
                (b'\x00\x00\x00\xA5', 'start_code_165'),
                (b'\x00\x00\x00\xA6', 'start_code_166'),
                (b'\x00\x00\x00\xA7', 'start_code_167'),
                (b'\x00\x00\x00\xA8', 'start_code_168'),
                (b'\x00\x00\x00\xA9', 'start_code_169'),
                (b'\x00\x00\x00\xAA', 'start_code_170'),
                (b'\x00\x00\x00\xAB', 'start_code_171'),
                (b'\x00\x00\x00\xAC', 'start_code_172'),
                (b'\x00\x00\x00\xAD', 'start_code_173'),
                (b'\x00\x00\x00\xAE', 'start_code_174'),
                (b'\x00\x00\x00\xAF', 'start_code_175'),
                (b'\x00\x00\x00\xB0', 'start_code_176'),
                (b'\x00\x00\x00\xB1', 'start_code_177'),
                (b'\x00\x00\x00\xB2', 'start_code_178'),
                (b'\x00\x00\x00\xB3', 'start_code_179'),
                (b'\x00\x00\x00\xB4', 'start_code_180'),
                (b'\x00\x00\x00\xB5', 'start_code_181'),
                (b'\x00\x00\x00\xB6', 'start_code_182'),
                (b'\x00\x00\x00\xB7', 'start_code_183'),
                (b'\x00\x00\x00\xB8', 'start_code_184'),
                (b'\x00\x00\x00\xB9', 'start_code_185'),
                (b'\x00\x00\x00\xBA', 'start_code_186'),
                (b'\x00\x00\x00\xBB', 'start_code_187'),
                (b'\x00\x00\x00\xBC', 'start_code_188'),
                (b'\x00\x00\x00\xBD', 'start_code_189'),
                (b'\x00\x00\x00\xBE', 'start_code_190'),
                (b'\x00\x00\x00\xBF', 'start_code_191'),
                (b'\x00\x00\x00\xC0', 'start_code_192'),
                (b'\x00\x00\x00\xC1', 'start_code_193'),
                (b'\x00\x00\x00\xC2', 'start_code_194'),
                (b'\x00\x00\x00\xC3', 'start_code_195'),
                (b'\x00\x00\x00\xC4', 'start_code_196'),
                (b'\x00\x00\x00\xC5', 'start_code_197'),
                (b'\x00\x00\x00\xC6', 'start_code_198'),
                (b'\x00\x00\x00\xC7', 'start_code_199'),
                (b'\x00\x00\x00\xC8', 'start_code_200'),
                (b'\x00\x00\x00\xC9', 'start_code_201'),
                (b'\x00\x00\x00\xCA', 'start_code_202'),
                (b'\x00\x00\x00\xCB', 'start_code_203'),
                (b'\x00\x00\x00\xCC', 'start_code_204'),
                (b'\x00\x00\x00\xCD', 'start_code_205'),
                (b'\x00\x00\x00\xCE', 'start_code_206'),
                (b'\x00\x00\x00\xCF', 'start_code_207'),
                (b'\x00\x00\x00\xD0', 'start_code_208'),
                (b'\x00\x00\x00\xD1', 'start_code_209'),
                (b'\x00\x00\x00\xD2', 'start_code_210'),
                (b'\x00\x00\x00\xD3', 'start_code_211'),
                (b'\x00\x00\x00\xD4', 'start_code_212'),
                (b'\x00\x00\x00\xD5', 'start_code_213'),
                (b'\x00\x00\x00\xD6', 'start_code_214'),
                (b'\x00\x00\x00\xD7', 'start_code_215'),
                (b'\x00\x00\x00\xD8', 'start_code_216'),
                (b'\x00\x00\x00\xD9', 'start_code_217'),
                (b'\x00\x00\x00\xDA', 'start_code_218'),
                (b'\x00\x00\x00\xDB', 'start_code_219'),
                (b'\x00\x00\x00\xDC', 'start_code_220'),
                (b'\x00\x00\x00\xDD', 'start_code_221'),
                (b'\x00\x00\x00\xDE', 'start_code_222'),
                (b'\x00\x00\x00\xDF', 'start_code_223'),
                (b'\x00\x00\x00\xE0', 'start_code_224'),
                (b'\x00\x00\x00\xE1', 'start_code_225'),
                (b'\x00\x00\x00\xE2', 'start_code_226'),
                (b'\x00\x00\x00\xE3', 'start_code_227'),
                (b'\x00\x00\x00\xE4', 'start_code_228'),
                (b'\x00\x00\x00\xE5', 'start_code_229'),
                (b'\x00\x00\x00\xE6', 'start_code_230'),
                (b'\x00\x00\x00\xE7', 'start_code_231'),
                (b'\x00\x00\x00\xE8', 'start_code_232'),
                (b'\x00\x00\x00\xE9', 'start_code_233'),
                (b'\x00\x00\x00\xEA', 'start_code_234'),
                (b'\x00\x00\x00\xEB', 'start_code_235'),
                (b'\x00\x00\x00\xEC', 'start_code_236'),
                (b'\x00\x00\x00\xED', 'start_code_237'),
                (b'\x00\x00\x00\xEE', 'start_code_238'),
                (b'\x00\x00\x00\xEF', 'start_code_239'),
                (b'\x00\x00\x00\xF0', 'start_code_240'),
                (b'\x00\x00\x00\xF1', 'start_code_241'),
                (b'\x00\x00\x00\xF2', 'start_code_242'),
                (b'\x00\x00\x00\xF3', 'start_code_243'),
                (b'\x00\x00\x00\xF4', 'start_code_244'),
                (b'\x00\x00\x00\xF5', 'start_code_245'),
                (b'\x00\x00\x00\xF6', 'start_code_246'),
                (b'\x00\x00\x00\xF7', 'start_code_247'),
                (b'\x00\x00\x00\xF8', 'start_code_248'),
                (b'\x00\x00\x00\xF9', 'start_code_249'),
                (b'\x00\x00\x00\xFA', 'start_code_250'),
                (b'\x00\x00\x00\xFB', 'start_code_251'),
                (b'\x00\x00\x00\xFC', 'start_code_252'),
                (b'\x00\x00\x00\xFD', 'start_code_253'),
                (b'\x00\x00\x00\xFE', 'start_code_254'),
                (b'\x00\x00\x00\xFF', 'start_code_255'),
            ]
            
            for pattern, name in byte_patterns:
                count = entire_file.count(pattern)
                if count > 0:
                    raw_metadata[f'byte_pattern_{name}'] = f"Found {count} occurrences"
            
            # 4. ANALYZE FILE HEADER AND STRUCTURE
            if len(entire_file) > 1024:
                header = entire_file[:1024]
                footer = entire_file[-1024:]
                
                # Look for file signatures
                file_signatures = {
                    b'ftyp': 'MP4/MOV container',
                    b'moov': 'MP4 movie atom',
                    b'mdat': 'MP4 media data',
                    b'free': 'MP4 free space',
                    b'skip': 'MP4 skip atom',
                    b'wide': 'MP4 wide atom',
                    b'udta': 'MP4 user data',
                    b'meta': 'MP4 metadata',
                    b'ilst': 'MP4 item list',
                    b'data': 'MP4 data atom',
                    b'name': 'MP4 name atom',
                    b'mean': 'MP4 mean atom',
                    b'covr': 'MP4 cover art',
                    b'\x1a\x45\xdf\xa3': 'Matroska container',
                    b'RIFF': 'AVI container',
                    b'GIF8': 'GIF image',
                    b'\xff\xd8\xff': 'JPEG image',
                    b'\x89PNG': 'PNG image',
                }
                
                for sig, desc in file_signatures.items():
                    if sig in header:
                        raw_metadata[f'file_signature_{desc.replace(" ", "_")}'] = f"Found in header at position {header.find(sig)}"
                    if sig in footer:
                        raw_metadata[f'file_signature_{desc.replace(" ", "_")}_footer'] = f"Found in footer at position {footer.find(sig)}"
            
            # 5. SEARCH FOR ENCODED/COMPRESSED METADATA
            # Look for base64-like patterns
            import re
            base64_pattern = re.compile(b'[A-Za-z0-9+/]{20,}={0,2}')
            base64_matches = base64_pattern.findall(entire_file)
            
            for i, match in enumerate(base64_matches[:20]):  # Limit to 20
                try:
                    decoded = base64.b64decode(match)
                    if any(term in decoded.lower() for term in [b'color', b'gamma', b'sony', b'slog']):
                        raw_metadata[f'base64_decoded_{i}'] = str(decoded)[:200]
                except:
                    pass
            
            # 6. SEARCH FOR JSON-LIKE PATTERNS
            json_pattern = re.compile(b'{[^{}]*"color[^{}]*}|{[^{}]*"gamma[^{}]*}|{[^{}]*"sony[^{}]*}|{[^{}]*"slog[^{}]*}')
            json_matches = json_pattern.findall(entire_file)
            
            for i, match in enumerate(json_matches[:10]):  # Limit to 10
                try:
                    json_text = match.decode('utf-8', errors='ignore')
                    raw_metadata[f'json_pattern_{i}'] = json_text[:300]
                except:
                    pass
            
            # 7. SEARCH FOR XML-LIKE PATTERNS
            xml_pattern = re.compile(b'<[^>]*color[^>]*>|<[^>]*gamma[^>]*>|<[^>]*sony[^>]*>|<[^>]*slog[^>]*>')
            xml_matches = xml_pattern.findall(entire_file)
            
            for i, match in enumerate(xml_matches[:10]):  # Limit to 10
                try:
                    xml_text = match.decode('utf-8', errors='ignore')
                    raw_metadata[f'xml_pattern_{i}'] = xml_text[:300]
                except:
                    pass
            
        except Exception as e:
            raw_metadata['raw_forensic_error'] = str(e)
        
        return raw_metadata
    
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
        
        # Also check format-level tags for Sony metadata
        if 'format' in metadata:
            format_tags = metadata['format'].get('tags', {})
            for key, value in format_tags.items():
                if any(term in key.lower() for term in [
                    'sony', 'slog', 's-log', 'rec', 'bt', 'gamma', 'gamut',
                    'creation_time', 'encoder', 'major_brand', 'creator',
                    'camera', 'model', 'make', 'software', 'handler',
                    'vendor', 'major', 'minor', 'compatible', 'profile'
                ]):
                    parsed['color_info'][f'format_{key}'] = value
                
                # Also capture any format tag that might contain Sony info
                elif any(term in str(value).lower() for term in [
                    'sony', 'slog', 'rec', 'bt', 'gamma', 'gamut', 'log'
                ]):
                    parsed['color_info'][f'format_potential_sony_{key}'] = value
        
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
        
        # Primary color fields - these are the most important
        primary_fields = ['color_space', 'color_transfer', 'color_primaries', 'color_range']
        
        for field in primary_fields:
            if field in stream:
                color_info[field] = stream[field]
        
        # S-Log 3 specific gamma equation extraction
        self.extract_slog3_gamma_equation(stream, color_info)
        
        # Additional color metadata fields
        additional_fields = [
            'color_matrix', 'chroma_location', 'field_order',
            'refs', 'has_b_frames', 'sample_aspect_ratio',
            'display_aspect_ratio', 'pix_fmt'
        ]
        
        for field in additional_fields:
            if field in stream and 'color' in field:
                color_info[f'additional_{field}'] = stream[field]
        
        # Check tags for additional color information including Sony-specific fields
        tags = stream.get('tags', {})
        for key, value in tags.items():
            # Standard color fields
            if any(term in key.lower() for term in ['color', 'transfer', 'space', 'primaries', 'range', 'matrix']):
                color_info[f'tag_{key}'] = value
            
            # Sony-specific metadata fields - more comprehensive
            elif any(term in key.lower() for term in [
                'sony', 'slog', 's-log', 'rec', 'bt', 'gamma', 'gamut',
                'white_point', 'whitepoint', 'creator', 'camera',
                'shooting_mode', 'picture_profile', 'pp', 'profile',
                'encoder', 'creation', 'model', 'make', 'software',
                'handler', 'vendor', 'major', 'minor', 'compatible'
            ]):
                color_info[f'sony_{key}'] = value
            
            # Also capture any tag that might be relevant
            elif any(term in str(value).lower() for term in [
                'sony', 'slog', 'rec', 'bt', 'gamma', 'gamut', 'log'
            ]):
                color_info[f'potential_sony_{key}'] = value
        
        # Check for Sony-specific format metadata
        format_tags = stream.get('format', {}).get('tags', {}) if 'format' in stream else {}
        for key, value in format_tags.items():
            if any(term in key.lower() for term in [
                'sony', 'slog', 'rec', 'bt', 'gamma', 'gamut',
                'creation_time', 'encoder', 'major_brand'
            ]):
                color_info[f'format_sony_{key}'] = value
        
        return color_info
    
    def extract_slog3_gamma_equation(self, stream, color_info):
        """Extract S-Log 3 gamma equation and parameters"""
        # S-Log 3 gamma equation parameters
        slog3_params = {
            'slog3_gamma_equation': 'S-Log 3: V = (0.432699 * log10((L + 0.037584) / (0.037584 + 1)) + 0.616596) + 0.03',
            'slog3_linear_to_log': 'Linear to Log: V = 0.432699 * log10((L + 0.037584) / (0.037584 + 1)) + 0.616596',
            'slog3_log_to_linear': 'Log to Linear: L = (10^((V - 0.616596) / 0.432699) - 0.037584) / (1 - 10^((V - 0.616596) / 0.432699))',
            'slog3_black_level': '0.037584',
            'slog3_white_level': '1.0',
            'slog3_gamma_coefficient': '0.432699',
            'slog3_offset': '0.616596',
            'slog3_black_offset': '0.03',
            'slog3_dynamic_range': '14+ stops',
            'slog3_color_space': 'S-Gamut3 / S-Gamut3.Cine',
            'slog3_iso_base': 'ISO 800 (S-Gamut3) / ISO 2000 (S-Gamut3.Cine)'
        }
        
        # Check if this is S-Log 3 content
        is_slog3 = False
        
        # Check various fields for S-Log 3 indicators
        transfer = stream.get('color_transfer', '').lower()
        tags = stream.get('tags', {})
        
        # Look for S-Log 3 in transfer function
        if 'slog' in transfer or 's-log' in transfer:
            is_slog3 = True
        
        # Look for S-Log 3 in tags
        for key, value in tags.items():
            if 'slog' in key.lower() or 's-log' in key.lower() or 'gamma' in key.lower():
                if '3' in str(value) or 'slog3' in str(value).lower():
                    is_slog3 = True
                    color_info[f'slog3_detected_in_{key}'] = value
        
        # If S-Log 3 is detected, add the gamma equation parameters
        if is_slog3:
            color_info['slog3_detected'] = 'Yes'
            for param_name, param_value in slog3_params.items():
                color_info[param_name] = param_value
        else:
            color_info['slog3_detected'] = 'No'
    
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

class DropZone(QFrame):
    """Custom drop zone widget"""
    file_dropped = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setMinimumHeight(120)
        self.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f8f9fa;
                padding: 20px;
            }
            QFrame:hover {
                border-color: #007bff;
                background-color: #e3f2fd;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        # Icon or text
        label = QLabel("📁 Drop video file here\nor click Browse to select")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        layout.addWidget(label)
        
        # Browse button
        browse_btn = QPushButton("Browse Files")
        browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
        """)
        browse_btn.clicked.connect(self.browse_file)
        layout.addWidget(browse_btn, alignment=Qt.AlignmentFlag.AlignCenter)
    
    def browse_file(self):
        """Open file dialog"""
        file_types = [
            ("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm *.m4v *.3gp"),
            ("All files", "*.*")
        ]
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Video File", "", 
            "Video files (*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm *.m4v *.3gp);;All files (*.*)"
        )
        if filename:
            self.file_dropped.emit(filename)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                QFrame {
                    border: 2px dashed #28a745;
                    border-radius: 8px;
                    background-color: #d4edda;
                    padding: 20px;
                }
            """)
    
    def dragLeaveEvent(self, event):
        """Handle drag leave event"""
        self.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f8f9fa;
                padding: 20px;
            }
            QFrame:hover {
                border-color: #007bff;
                background-color: #e3f2fd;
            }
        """)
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event"""
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if os.path.isfile(file_path):
                self.file_dropped.emit(file_path)
        
        self.setStyleSheet("""
            QFrame {
                border: 2px dashed #cccccc;
                border-radius: 8px;
                background-color: #f8f9fa;
                padding: 20px;
            }
            QFrame:hover {
                border-color: #007bff;
                background-color: #e3f2fd;
            }
        """)

class VideoMetadataReader(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video Metadata Reader - Modern")
        self.setGeometry(100, 100, 1000, 700)
        self.setMinimumSize(800, 600)
        
        # Set up the central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("🎬 Video Metadata Reader")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("Extract color space and transfer function information from video files")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #7f8c8d;
                margin-bottom: 20px;
            }
        """)
        main_layout.addWidget(subtitle_label)
        
        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.file_dropped.connect(self.load_file)
        main_layout.addWidget(self.drop_zone)
        
        # File path display
        file_group = QGroupBox("Selected File")
        file_layout = QHBoxLayout(file_group)
        
        self.file_path_label = QLabel("No file selected")
        self.file_path_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                color: #6c757d;
            }
        """)
        file_layout.addWidget(self.file_path_label)
        
        # Camera brand selection
        camera_layout = QHBoxLayout()
        camera_label = QLabel("Camera Brand:")
        camera_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #495057;
                padding: 4px;
            }
        """)
        camera_layout.addWidget(camera_label)
        
        self.camera_combo = QComboBox()
        self.camera_combo.addItems([
            "Full Analysis",
            "Apple",
            "ARRI",
            "Blackmagic Design",
            "Canon",
            "DJI",
            "Fujifilm",
            "Kinefinity",
            "Nikon",
            "Panasonic",
            "RED",
            "Sigma",
            "Sony"
        ])
        self.camera_combo.setCurrentText("Full Analysis")
        self.camera_combo.setStyleSheet("""
            QComboBox {
                padding: 6px;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background-color: white;
                color: #495057;
                font-size: 12px;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #6c757d;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #dee2e6;
                background-color: white;
                selection-background-color: #007bff;
                color: #495057;
            }
        """)
        camera_layout.addWidget(self.camera_combo)
        camera_layout.addStretch()
        
        file_layout.addLayout(camera_layout)
        
        analyze_btn = QPushButton("Analyze Metadata")
        analyze_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        analyze_btn.clicked.connect(self.analyze_video)
        file_layout.addWidget(analyze_btn)
        
        main_layout.addWidget(file_group)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #dee2e6;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #007bff;
                border-radius: 3px;
            }
        """)
        main_layout.addWidget(self.progress_bar)
        
        # Results area
        results_group = QGroupBox("Metadata Results")
        results_layout = QVBoxLayout(results_group)
        
        # Create tree widget
        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderLabels(["Property", "Value"])
        self.tree_widget.setColumnWidth(0, 300)
        self.tree_widget.setStyleSheet("""
            QTreeWidget {
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background-color: white;
                color: black;
                font-size: 12px;
            }
            QTreeWidget::item {
                padding: 6px;
                color: black;
            }
            QTreeWidget::item:selected {
                background-color: #007bff;
                color: white;
            }
            QTreeWidget::item:hover {
                background-color: #f8f9fa;
            }
        """)
        results_layout.addWidget(self.tree_widget)
        
        main_layout.addWidget(results_group)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready - Drag and drop a video file or use Browse button")
        
        # Initialize variables
        self.current_file = None
        self.worker_thread = None
        
        # Apply macOS-specific styling
        self.apply_macos_styling()
    
    def apply_macos_styling(self):
        """Apply macOS-specific styling"""
        if platform.system() == "Darwin":
            # Set macOS-specific styles
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #f5f5f7;
                }
                QGroupBox {
                    font-weight: bold;
                    border: 1px solid #d1d1d6;
                    border-radius: 6px;
                    margin-top: 6px;
                    padding-top: 10px;
                    color: black;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px 0 5px;
                    color: black;
                }
                QLabel {
                    color: black;
                }
            """)
    
    def load_file(self, file_path):
        """Load a video file"""
        self.current_file = file_path
        self.file_path_label.setText(os.path.basename(file_path))
        self.file_path_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #d4edda;
                border: 1px solid #c3e6cb;
                border-radius: 4px;
                color: #155724;
            }
        """)
        self.status_bar.showMessage(f"File loaded: {os.path.basename(file_path)}")
    
    def analyze_video(self):
        """Analyze the selected video file"""
        if not self.current_file or not os.path.isfile(self.current_file):
            QMessageBox.warning(self, "Warning", "Please select a valid video file")
            return
        
        # Clear previous results
        self.tree_widget.clear()
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        # Get selected camera brand
        selected_camera = self.camera_combo.currentText()
        
        # Start analysis in worker thread
        self.worker_thread = MetadataWorker(self.current_file, selected_camera)
        self.worker_thread.finished.connect(self.display_metadata)
        self.worker_thread.error.connect(self.show_error)
        self.worker_thread.progress.connect(self.status_bar.showMessage)
        self.worker_thread.start()
    
    def display_metadata(self, metadata):
        """Display metadata in the tree widget"""
        # Hide progress
        self.progress_bar.setVisible(False)
        
        # Color Summary - Show key fields at the top
        if metadata['color_info']:
            summary_node = QTreeWidgetItem(self.tree_widget, ["🎯 COLOR SUMMARY"])
            summary_node.setExpanded(True)
            summary_node.setBackground(0, QColor(255, 220, 220))  # Prominent background
            summary_node.setBackground(1, QColor(255, 220, 220))
            summary_node.setForeground(0, QColor(0, 0, 0))
            summary_node.setForeground(1, QColor(0, 0, 0))
            
            # Make the summary node bold
            font = summary_node.font(0)
            font.setBold(True)
            font.setPointSize(14)
            summary_node.setFont(0, font)
            summary_node.setFont(1, font)
            
            # Key fields in order of importance
            key_fields = [
                ('color_space', 'Color Space'),
                ('color_transfer', 'Transfer Function'),
                ('color_primaries', 'Color Primaries'),
                ('color_range', 'Color Range')
            ]
            
            for field_key, display_name in key_fields:
                if field_key in metadata['color_info']:
                    value = metadata['color_info'][field_key]
                    item = QTreeWidgetItem(summary_node, [display_name, str(value)])
                    item.setBackground(0, QColor(200, 255, 200))  # Green highlight
                    item.setBackground(1, QColor(200, 255, 200))
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
                    # Bold font for values
                    font = item.font(1)
                    font.setBold(True)
                    item.setFont(1, font)
                else:
                    item = QTreeWidgetItem(summary_node, [display_name, "Not Available"])
                    item.setForeground(0, QColor(100, 100, 100))
                    item.setForeground(1, QColor(100, 100, 100))
        else:
            summary_node = QTreeWidgetItem(self.tree_widget, ["⚠️ COLOR SUMMARY"])
            summary_node.setExpanded(True)
            no_color_item = QTreeWidgetItem(summary_node, ["Status", "No color metadata found in this video"])
            no_color_item.setForeground(0, QColor(200, 100, 100))
            no_color_item.setForeground(1, QColor(200, 100, 100))
        
        # File Information
        file_node = QTreeWidgetItem(self.tree_widget, ["📁 File Information"])
        file_node.setExpanded(True)
        for key, value in metadata['file_info'].items():
            item = QTreeWidgetItem(file_node, [key.replace('_', ' ').title(), str(value)])
        
        # Color Information - Prioritize the key fields
        if metadata['color_info']:
            color_node = QTreeWidgetItem(self.tree_widget, ["🎨 Color Information"])
            color_node.setExpanded(True)
            color_node.setBackground(0, QColor(255, 255, 200))  # Highlight color info
            color_node.setBackground(1, QColor(255, 255, 200))
            color_node.setForeground(0, QColor(0, 0, 0))  # Ensure black text
            color_node.setForeground(1, QColor(0, 0, 0))
            
            # Primary color fields - show these first and highlighted
            primary_fields = ['color_space', 'color_transfer', 'color_primaries', 'color_range']
            primary_node = QTreeWidgetItem(color_node, ["🔥 Primary Color Properties"])
            primary_node.setExpanded(True)
            primary_node.setBackground(0, QColor(255, 200, 200))  # Red highlight for importance
            primary_node.setBackground(1, QColor(255, 200, 200))
            primary_node.setForeground(0, QColor(0, 0, 0))
            primary_node.setForeground(1, QColor(0, 0, 0))
            
            found_primary = False
            for field in primary_fields:
                if field in metadata['color_info']:
                    found_primary = True
                    display_key = field.replace('_', ' ').title()
                    value = metadata['color_info'][field]
                    item = QTreeWidgetItem(primary_node, [display_key, str(value)])
                    item.setBackground(0, QColor(200, 255, 200))  # Green highlight
                    item.setBackground(1, QColor(200, 255, 200))
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
                    # Make the font bold for primary fields
                    font = item.font(0)
                    font.setBold(True)
                    item.setFont(0, font)
                    item.setFont(1, font)
            
            if not found_primary:
                no_data_item = QTreeWidgetItem(primary_node, ["Status", "No primary color data found"])
                no_data_item.setForeground(0, QColor(150, 150, 150))
                no_data_item.setForeground(1, QColor(150, 150, 150))
            
            # Additional color information
            additional_node = QTreeWidgetItem(color_node, ["📊 Additional Color Data"])
            additional_node.setExpanded(False)  # Collapsed by default
            
            found_additional = False
            for key, value in metadata['color_info'].items():
                if key not in primary_fields:
                    found_additional = True
                    display_key = key.replace('_', ' ').title().replace('Tag ', '').replace('Additional ', '')
                    item = QTreeWidgetItem(additional_node, [display_key, str(value)])
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
            
            if not found_additional:
                no_additional_item = QTreeWidgetItem(additional_node, ["Status", "No additional color data found"])
                no_additional_item.setForeground(0, QColor(150, 150, 150))
                no_additional_item.setForeground(1, QColor(150, 150, 150))
            
            # Sony-specific metadata section
            sony_node = QTreeWidgetItem(color_node, ["📹 Sony Camera Data"])
            sony_node.setExpanded(False)
            
            found_sony = False
            for key, value in metadata['color_info'].items():
                if key.startswith('sony_') or key.startswith('format_') and any(term in key.lower() for term in ['sony', 'slog', 'camera']):
                    found_sony = True
                    display_key = key.replace('sony_', '').replace('format_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(sony_node, [display_key, str(value)])
                    item.setBackground(0, QColor(255, 240, 200))  # Orange highlight for Sony data
                    item.setBackground(1, QColor(255, 240, 200))
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
            
            if found_sony:
                sony_node.setExpanded(True)
                sony_node.setBackground(0, QColor(255, 220, 180))
                sony_node.setBackground(1, QColor(255, 220, 180))
                sony_node.setForeground(0, QColor(0, 0, 0))
                sony_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_sony_item = QTreeWidgetItem(sony_node, ["Status", "No Sony-specific metadata found"])
                no_sony_item.setForeground(0, QColor(150, 150, 150))
                no_sony_item.setForeground(1, QColor(150, 150, 150))
            
            # Comprehensive metadata section
            comprehensive_node = QTreeWidgetItem(color_node, ["🔬 Advanced Metadata"])
            comprehensive_node.setExpanded(False)
            
            found_comprehensive = False
            for key, value in metadata['color_info'].items():
                if key.startswith('detailed_') or key.startswith('side_data_') or key.startswith('full_stream_') or key.startswith('mediainfo_') or key.startswith('exif_'):
                    found_comprehensive = True
                    display_key = key.replace('detailed_', '').replace('side_data_', '').replace('full_stream_', '').replace('mediainfo_', '').replace('exif_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(comprehensive_node, [display_key, str(value)])
                    if 'side_data' in key or 'detailed' in key:
                        item.setBackground(0, QColor(220, 255, 255))  # Light blue for advanced data
                        item.setBackground(1, QColor(220, 255, 255))
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
            
            if found_comprehensive:
                comprehensive_node.setExpanded(True)
                comprehensive_node.setBackground(0, QColor(240, 240, 255))
                comprehensive_node.setBackground(1, QColor(240, 240, 255))
                comprehensive_node.setForeground(0, QColor(0, 0, 0))
                comprehensive_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_comprehensive_item = QTreeWidgetItem(comprehensive_node, ["Status", "No advanced metadata found"])
                no_comprehensive_item.setForeground(0, QColor(150, 150, 150))
                no_comprehensive_item.setForeground(1, QColor(150, 150, 150))
            
            # S-Log 3 Gamma Equation section
            slog3_node = QTreeWidgetItem(color_node, ["📐 S-Log 3 Gamma Equation"])
            slog3_node.setExpanded(False)
            
            found_slog3 = False
            for key, value in metadata['color_info'].items():
                if key.startswith('slog3_'):
                    found_slog3 = True
                    display_key = key.replace('slog3_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(slog3_node, [display_key, str(value)])
                    if 'equation' in key or 'coefficient' in key:
                        item.setBackground(0, QColor(255, 255, 200))  # Yellow for equations
                        item.setBackground(1, QColor(255, 255, 200))
                    else:
                        item.setBackground(0, QColor(200, 255, 200))  # Green for parameters
                        item.setBackground(1, QColor(200, 255, 200))
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
            
            if found_slog3:
                slog3_node.setExpanded(True)
                slog3_node.setBackground(0, QColor(255, 240, 200))
                slog3_node.setBackground(1, QColor(255, 240, 200))
                slog3_node.setForeground(0, QColor(0, 0, 0))
                slog3_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_slog3_item = QTreeWidgetItem(slog3_node, ["Status", "No S-Log 3 gamma equation found"])
                no_slog3_item.setForeground(0, QColor(150, 150, 150))
                no_slog3_item.setForeground(1, QColor(150, 150, 150))
            
            # Binary metadata section
            binary_node = QTreeWidgetItem(color_node, ["🔍 Binary Analysis"])
            binary_node.setExpanded(False)
            
            found_binary = False
            for key, value in metadata['color_info'].items():
                if key.startswith('hex_'):
                    found_binary = True
                    display_key = key.replace('hex_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(binary_node, [display_key, str(value)])
                    item.setBackground(0, QColor(255, 220, 255))  # Light purple for binary data
                    item.setBackground(1, QColor(255, 220, 255))
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
            
            if found_binary:
                binary_node.setExpanded(True)
                binary_node.setBackground(0, QColor(255, 240, 255))
                binary_node.setBackground(1, QColor(255, 240, 255))
                binary_node.setForeground(0, QColor(0, 0, 0))
                binary_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_binary_item = QTreeWidgetItem(binary_node, ["Status", "No binary patterns found"])
                no_binary_item.setForeground(0, QColor(150, 150, 150))
                no_binary_item.setForeground(1, QColor(150, 150, 150))
            
            # Ultra-comprehensive metadata section
            ultra_node = QTreeWidgetItem(color_node, ["🚀 Ultra Metadata"])
            ultra_node.setExpanded(False)
            
            found_ultra = False
            ultra_count = 0
            for key, value in metadata['color_info'].items():
                if key.startswith('ultra_') or key.startswith('strings_') or key.startswith('xxd_') or key.startswith('mkvinfo_') or key.startswith('mp4info_') or key.startswith('exiftool_ultra_'):
                    found_ultra = True
                    ultra_count += 1
                    display_key = key.replace('ultra_', '').replace('strings_', '').replace('xxd_', '').replace('mkvinfo_', '').replace('mp4info_', '').replace('exiftool_ultra_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(ultra_node, [display_key, str(value)])
                    
                    # Color code by source
                    if 'strings_' in key:
                        item.setBackground(0, QColor(255, 200, 255))  # Pink for strings
                        item.setBackground(1, QColor(255, 200, 255))
                    elif 'xxd_' in key:
                        item.setBackground(0, QColor(200, 255, 255))  # Cyan for hex
                        item.setBackground(1, QColor(200, 255, 255))
                    elif 'ultra_ffprobe_' in key:
                        item.setBackground(0, QColor(200, 200, 255))  # Light blue for ffprobe
                        item.setBackground(1, QColor(200, 200, 255))
                    else:
                        item.setBackground(0, QColor(220, 220, 220))  # Gray for others
                        item.setBackground(1, QColor(220, 220, 220))
                    
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
                    
                    if ultra_count > 50:  # Limit display to avoid overwhelming
                        remaining_item = QTreeWidgetItem(ultra_node, [f"... and {len([k for k in metadata['color_info'] if k.startswith(('ultra_', 'strings_', 'xxd_', 'mkvinfo_', 'mp4info_', 'exiftool_ultra_'))]) - 50} more items", ""])
                        remaining_item.setForeground(0, QColor(100, 100, 100))
                        remaining_item.setForeground(1, QColor(100, 100, 100))
                        break
            
            if found_ultra:
                ultra_node.setExpanded(True)
                ultra_node.setBackground(0, QColor(255, 255, 240))
                ultra_node.setBackground(1, QColor(255, 255, 240))
                ultra_node.setForeground(0, QColor(0, 0, 0))
                ultra_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_ultra_item = QTreeWidgetItem(ultra_node, ["Status", "No ultra metadata found"])
                no_ultra_item.setForeground(0, QColor(150, 150, 150))
                no_ultra_item.setForeground(1, QColor(150, 150, 150))
            
            # Forensic metadata section
            forensic_node = QTreeWidgetItem(color_node, ["🔬 Forensic Analysis"])
            forensic_node.setExpanded(False)
            
            found_forensic = False
            forensic_count = 0
            for key, value in metadata['color_info'].items():
                if key.startswith(('ffprobe_', 'atomic_parsley_', 'mp4dump_', 'dd_pattern_', 'od_match_', 'ffmpeg_demux_', 'imagemagick_', 'ffprobe_trace_')):
                    found_forensic = True
                    forensic_count += 1
                    display_key = key.replace('ffprobe_', '').replace('atomic_parsley_', '').replace('mp4dump_', '').replace('dd_pattern_', '').replace('od_match_', '').replace('ffmpeg_demux_', '').replace('imagemagick_', '').replace('ffprobe_trace_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(forensic_node, [display_key, str(value)])
                    
                    # Color code by forensic tool
                    if 'dd_pattern_' in key:
                        item.setBackground(0, QColor(255, 180, 180))  # Light red for dd
                        item.setBackground(1, QColor(255, 180, 180))
                    elif 'atomic_parsley_' in key:
                        item.setBackground(0, QColor(180, 255, 180))  # Light green for atomic
                        item.setBackground(1, QColor(180, 255, 180))
                    elif 'mp4dump_' in key:
                        item.setBackground(0, QColor(180, 180, 255))  # Light blue for mp4dump
                        item.setBackground(1, QColor(180, 180, 255))
                    else:
                        item.setBackground(0, QColor(240, 240, 240))  # Light gray for others
                        item.setBackground(1, QColor(240, 240, 240))
                    
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
                    
                    if forensic_count > 30:  # Limit display
                        break
            
            if found_forensic:
                forensic_node.setExpanded(True)
                forensic_node.setBackground(0, QColor(255, 245, 245))
                forensic_node.setBackground(1, QColor(255, 245, 245))
                forensic_node.setForeground(0, QColor(0, 0, 0))
                forensic_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_forensic_item = QTreeWidgetItem(forensic_node, ["Status", "No forensic data found"])
                no_forensic_item.setForeground(0, QColor(150, 150, 150))
                no_forensic_item.setForeground(1, QColor(150, 150, 150))
            
            # Atom/Box metadata section
            atom_node = QTreeWidgetItem(color_node, ["⚛️ Atom/Box Analysis"])
            atom_node.setExpanded(False)
            
            found_atom = False
            atom_count = 0
            for key, value in metadata['color_info'].items():
                if key.startswith(('atom_', 'mp4box_', 'gpac_', 'sony_pattern_', 'qtfaststart_')):
                    found_atom = True
                    atom_count += 1
                    display_key = key.replace('atom_', '').replace('mp4box_', '').replace('gpac_', '').replace('sony_pattern_', '').replace('qtfaststart_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(atom_node, [display_key, str(value)])
                    
                    # Color code by atom type
                    if 'sony_pattern_' in key:
                        item.setBackground(0, QColor(255, 215, 0))  # Gold for Sony patterns
                        item.setBackground(1, QColor(255, 215, 0))
                    elif 'atom_' in key:
                        item.setBackground(0, QColor(144, 238, 144))  # Light green for atoms
                        item.setBackground(1, QColor(144, 238, 144))
                    else:
                        item.setBackground(0, QColor(230, 230, 250))  # Lavender for others
                        item.setBackground(1, QColor(230, 230, 250))
                    
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
                    
                    if atom_count > 25:  # Limit display
                        break
            
            if found_atom:
                atom_node.setExpanded(True)
                atom_node.setBackground(0, QColor(245, 255, 245))
                atom_node.setBackground(1, QColor(245, 255, 245))
                atom_node.setForeground(0, QColor(0, 0, 0))
                atom_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_atom_item = QTreeWidgetItem(atom_node, ["Status", "No atom/box data found"])
                no_atom_item.setForeground(0, QColor(150, 150, 150))
                no_atom_item.setForeground(1, QColor(150, 150, 150))
            
            # RAW BINARY FORENSIC ANALYSIS section
            raw_forensic_node = QTreeWidgetItem(color_node, ["💀 RAW BINARY FORENSIC"])
            raw_forensic_node.setExpanded(False)
            
            found_raw_forensic = False
            raw_forensic_count = 0
            for key, value in metadata['color_info'].items():
                if key.startswith(('raw_pattern_', 'raw_context_', 'strings_color_', 'byte_pattern_', 'file_signature_', 'base64_decoded_', 'json_pattern_', 'xml_pattern_')):
                    found_raw_forensic = True
                    raw_forensic_count += 1
                    display_key = key.replace('raw_pattern_', '').replace('raw_context_', '').replace('strings_color_', '').replace('byte_pattern_', '').replace('file_signature_', '').replace('base64_decoded_', '').replace('json_pattern_', '').replace('xml_pattern_', '').replace('_', ' ').title()
                    item = QTreeWidgetItem(raw_forensic_node, [display_key, str(value)])
                    
                    # Color code by forensic type
                    if 'raw_pattern_' in key:
                        item.setBackground(0, QColor(255, 100, 100))  # Red for raw patterns
                        item.setBackground(1, QColor(255, 100, 100))
                    elif 'raw_context_' in key:
                        item.setBackground(0, QColor(255, 150, 150))  # Light red for context
                        item.setBackground(1, QColor(255, 150, 150))
                    elif 'strings_color_' in key:
                        item.setBackground(0, QColor(100, 255, 100))  # Green for strings
                        item.setBackground(1, QColor(100, 255, 100))
                    elif 'byte_pattern_' in key:
                        item.setBackground(0, QColor(100, 100, 255))  # Blue for byte patterns
                        item.setBackground(1, QColor(100, 100, 255))
                    elif 'file_signature_' in key:
                        item.setBackground(0, QColor(255, 255, 100))  # Yellow for signatures
                        item.setBackground(1, QColor(255, 255, 100))
                    elif 'base64_decoded_' in key:
                        item.setBackground(0, QColor(255, 100, 255))  # Magenta for base64
                        item.setBackground(1, QColor(255, 100, 255))
                    elif 'json_pattern_' in key:
                        item.setBackground(0, QColor(100, 255, 255))  # Cyan for JSON
                        item.setBackground(1, QColor(100, 255, 255))
                    elif 'xml_pattern_' in key:
                        item.setBackground(0, QColor(255, 150, 255))  # Light magenta for XML
                        item.setBackground(1, QColor(255, 150, 255))
                    else:
                        item.setBackground(0, QColor(200, 200, 200))  # Gray for others
                        item.setBackground(1, QColor(200, 200, 200))
                    
                    item.setForeground(0, QColor(0, 0, 0))
                    item.setForeground(1, QColor(0, 0, 0))
                    
                    if raw_forensic_count > 40:  # Limit display
                        break
            
            if found_raw_forensic:
                raw_forensic_node.setExpanded(True)
                raw_forensic_node.setBackground(0, QColor(255, 200, 200))
                raw_forensic_node.setBackground(1, QColor(255, 200, 200))
                raw_forensic_node.setForeground(0, QColor(0, 0, 0))
                raw_forensic_node.setForeground(1, QColor(0, 0, 0))
            else:
                no_raw_forensic_item = QTreeWidgetItem(raw_forensic_node, ["Status", "No raw forensic data found"])
                no_raw_forensic_item.setForeground(0, QColor(150, 150, 150))
                no_raw_forensic_item.setForeground(1, QColor(150, 150, 150))
        
        # Video Streams
        if metadata['video_streams']:
            video_node = QTreeWidgetItem(self.tree_widget, ["Video Streams"])
            video_node.setExpanded(True)
            for i, stream in enumerate(metadata['video_streams']):
                stream_node = QTreeWidgetItem(video_node, [f"Stream {i+1}"])
                stream_node.setExpanded(True)
                for key, value in stream.items():
                    QTreeWidgetItem(stream_node, [key.replace('_', ' ').title(), str(value)])
        
        # Audio Streams
        if metadata['audio_streams']:
            audio_node = QTreeWidgetItem(self.tree_widget, ["Audio Streams"])
            audio_node.setExpanded(True)
            for i, stream in enumerate(metadata['audio_streams']):
                stream_node = QTreeWidgetItem(audio_node, [f"Stream {i+1}"])
                stream_node.setExpanded(True)
                for key, value in stream.items():
                    QTreeWidgetItem(stream_node, [key.replace('_', ' ').title(), str(value)])
        
        self.status_bar.showMessage("Analysis completed successfully")
    
    def show_error(self, error_message):
        """Show error message"""
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Error", f"Failed to analyze video: {error_message}")
        self.status_bar.showMessage("Analysis failed")

def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Video Metadata Reader")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("Video Tools")
    
    # Create and show the main window
    window = VideoMetadataReader()
    window.show()
    
    # Start the event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
