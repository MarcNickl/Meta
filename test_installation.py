#!/usr/bin/env python3
"""
Test script to verify Video Metadata Reader installation
"""

import sys
import subprocess
import importlib

def test_python_version():
    """Test Python version"""
    print("Testing Python version...")
    if sys.version_info >= (3, 7):
        print(f"✅ Python {sys.version.split()[0]} - OK")
        return True
    else:
        print(f"❌ Python {sys.version.split()[0]} - Too old (need 3.7+)")
        return False

def test_ffmpeg():
    """Test FFmpeg installation"""
    print("\nTesting FFmpeg...")
    try:
        result = subprocess.run(['ffprobe', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg: {version_line}")
            return True
        else:
            print("❌ FFmpeg: Command failed")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ FFmpeg: Not found in PATH")
        return False

def test_python_modules():
    """Test Python module imports"""
    print("\nTesting Python modules...")
    
    modules = [
        ('tkinter', 'GUI framework'),
        ('json', 'JSON parsing'),
        ('subprocess', 'Process execution'),
        ('threading', 'Threading support'),
        ('queue', 'Queue support'),
        ('pathlib', 'Path handling')
    ]
    
    all_ok = True
    for module_name, description in modules:
        try:
            importlib.import_module(module_name)
            print(f"✅ {module_name}: {description}")
        except ImportError:
            print(f"❌ {module_name}: {description} - Import failed")
            all_ok = False
    
    # Test optional modules
    try:
        import tkinterdnd2
        print("✅ tkinterdnd2: Drag and drop support")
    except ImportError:
        print("⚠️  tkinterdnd2: Drag and drop support - Not installed (optional)")
    
    return all_ok

def test_main_application():
    """Test if the main application can be imported"""
    print("\nTesting main application...")
    try:
        # Try to import the main application
        import video_metadata_reader
        print("✅ Main application: Can be imported")
        return True
    except ImportError as e:
        print(f"❌ Main application: Import failed - {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Video Metadata Reader - Installation Test")
    print("=" * 50)
    
    tests = [
        test_python_version,
        test_ffmpeg,
        test_python_modules,
        test_main_application
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    if all(results):
        print("🎉 All tests passed! Installation is complete.")
        print("\n🚀 You can now run the application with:")
        print("   python video_metadata_reader.py")
        return True
    else:
        print("❌ Some tests failed. Please check the installation.")
        print("\n💡 Run the installation script:")
        print("   python install.py")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
