#!/usr/bin/env python3
"""
Icon Maker for Smart Study Scheduler
Creates a .icns icon file for macOS from our logo design
"""

import os
import tkinter as tk
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageTk

# Colors from the app theme
PRIMARY_COLOR = "#3498db"  # Blue
SECONDARY_COLOR = "#2ecc71"  # Green
TEXT_COLOR = "white"

class IconMaker:
    """Class to generate an icon for the Smart Study Scheduler app"""
    
    def __init__(self, output_path="app_icon.icns"):
        self.output_path = output_path
        self.temp_dir = "icon.iconset"
        self.icon_sizes = [16, 32, 64, 128, 256, 512, 1024]
        
    def create_icon_image(self, size):
        """Create a single icon image of the specified size"""
        # Create a transparent background image
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Calculate sizes
        padding = size // 10
        circle_size = size - (2 * padding)
        circle_pos = padding
        
        # Draw circular background
        draw.ellipse(
            [circle_pos, circle_pos, circle_pos + circle_size, circle_pos + circle_size],
            fill=PRIMARY_COLOR,
            outline=SECONDARY_COLOR,
            width=max(1, size // 30)
        )
        
        # Add text "SSS"
        try:
            # Try to load Arial font
            font_size = size // 3
            font = ImageFont.truetype("Arial", font_size)
        except:
            # Fall back to default font
            font_size = size // 3
            font = ImageFont.load_default()
        
        # Calculate text position to center it
        text = "SSS"
        text_width, text_height = draw.textsize(text, font=font) if hasattr(draw, 'textsize') else (font_size * 1.5, font_size)
        text_x = (size - text_width) // 2
        text_y = (size - text_height) // 2
        
        # Draw the text
        draw.text((text_x, text_y), text, fill=TEXT_COLOR, font=font)
        
        return img
    
    def generate_iconset(self):
        """Generate all icon sizes needed for macOS"""
        # Create temporary directory if it doesn't exist
        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir)
        
        # Generate each icon size
        for size in self.icon_sizes:
            img = self.create_icon_image(size)
            
            # Save 1x version
            img.save(f"{self.temp_dir}/icon_{size}x{size}.png")
            
            # Save 2x version (for Retina displays)
            if size <= 512:  # macOS uses up to 1024x1024
                img_2x = self.create_icon_image(size * 2)
                img_2x.save(f"{self.temp_dir}/icon_{size}x{size}@2x.png")
        
    def create_icns(self):
        """Convert the iconset to .icns file using iconutil"""
        self.generate_iconset()
        
        try:
            # Use iconutil to convert the iconset to .icns
            subprocess.run(['iconutil', '-c', 'icns', self.temp_dir], check=True)
            print(f"Icon created successfully: {self.output_path}")
            
            # Clean up
            subprocess.run(['rm', '-rf', self.temp_dir], check=True)
            return True
        except Exception as e:
            print(f"Error creating icon: {e}")
            return False

# Direct execution
if __name__ == "__main__":
    icon_maker = IconMaker()
    icon_maker.create_icns()

