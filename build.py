"""
Build script for creating standalone Windows executable
"""
import PyInstaller.__main__
import os
import shutil

def build_exe():
    """Build standalone .exe file using PyInstaller"""
    
    # Clean previous builds
    if os.path.exists('build'):
        shutil.rmtree('build')
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    
    # PyInstaller arguments
    args = [
        'src/main.py',
        '--name=CafePOS',
        '--onefile',
        '--windowed',
        '--icon=assets/icons/app_icon.ico',
        '--add-data=assets;assets',
        '--add-data=data;data',
        '--hidden-import=PyQt5',
        '--hidden-import=sqlalchemy',
        '--hidden-import=flask',
        '--hidden-import=reportlab',
        '--hidden-import=qrcode',
        '--hidden-import=pyzbar',
        '--hidden-import=twilio',
        '--collect-all=PyQt5',
        '--noconsole',
    ]
    
    PyInstaller.__main__.run(args)
    print("\nBuild complete! Executable is in the 'dist' folder.")

if __name__ == '__main__':
    build_exe()
