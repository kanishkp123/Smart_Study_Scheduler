"""
Setup script for building the Smart Study Scheduler macOS application
"""

from setuptools import setup
import os
import subprocess

# Check if we need to create the icon
if not os.path.exists('app_icon.icns'):
    print("Creating application icon...")
    try:
        import icon_maker
        icon_maker.IconMaker().create_icns()
    except Exception as e:
        print(f"Warning: Could not create icon: {e}")
        print("Will use default icon instead.")

APP = ['main.py']
DATA_FILES = ['study_tasks.json']  # Include data files
OPTIONS = {
    'argv_emulation': True,
    'iconfile': 'app_icon.icns' if os.path.exists('app_icon.icns') else None,
    'plist': {
        'CFBundleName': 'Smart Study Scheduler',
        'CFBundleDisplayName': 'Smart Study Scheduler',
        'CFBundleIdentifier': 'com.study.smartscheduler',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHumanReadableCopyright': 'Copyright © 2025',
        'CFBundleDevelopmentRegion': 'English',
    },
    'packages': ['tkinter', 'PIL', 'matplotlib', 'plyer'],
    'includes': ['tkinter', 'PIL', 'matplotlib', 'plyer', 'tkcalendar'],
}

setup(
    name='Smart Study Scheduler',
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)

