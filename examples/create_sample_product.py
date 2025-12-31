#!/usr/bin/env python3
"""
Create a sample product image for testing the video generator.
This script generates a simple geometric product with transparency.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from PIL import Image, ImageDraw, ImageFilter
import numpy as np


def create_sample_product(output_path: str = "sample_product.png"):
    """
    Create a sample product image (a stylized geometric shape).
    """
    # Create image with transparency
    size = (800, 800)
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    center_x, center_y = size[0] // 2, size[1] // 2

    # Draw a stylized "product" - a 3D-looking box/cube shape
    # Base rectangle (main body)
    body_color = (70, 130, 180)  # Steel blue
    highlight_color = (100, 160, 210)
    shadow_color = (40, 80, 120)

    # Draw box face (front)
    front_points = [
        (center_x - 200, center_y - 100),
        (center_x + 200, center_y - 100),
        (center_x + 200, center_y + 200),
        (center_x - 200, center_y + 200),
    ]
    draw.polygon(front_points, fill=body_color)

    # Draw box top (with perspective)
    top_points = [
        (center_x - 200, center_y - 100),
        (center_x - 100, center_y - 200),
        (center_x + 300, center_y - 200),
        (center_x + 200, center_y - 100),
    ]
    draw.polygon(top_points, fill=highlight_color)

    # Draw box side (right)
    side_points = [
        (center_x + 200, center_y - 100),
        (center_x + 300, center_y - 200),
        (center_x + 300, center_y + 100),
        (center_x + 200, center_y + 200),
    ]
    draw.polygon(side_points, fill=shadow_color)

    # Add some detail - a circular element on front
    circle_center = (center_x, center_y + 50)
    circle_radius = 80
    draw.ellipse(
        [circle_center[0] - circle_radius, circle_center[1] - circle_radius,
         circle_center[0] + circle_radius, circle_center[1] + circle_radius],
        fill=(255, 255, 255, 200),
        outline=(200, 200, 200),
        width=3
    )

    # Inner circle
    inner_radius = 50
    draw.ellipse(
        [circle_center[0] - inner_radius, circle_center[1] - inner_radius,
         circle_center[0] + inner_radius, circle_center[1] + inner_radius],
        fill=highlight_color,
        outline=(100, 160, 210),
        width=2
    )

    # Add subtle edge highlights
    draw.line([front_points[0], front_points[1]], fill=(150, 190, 230), width=2)
    draw.line([top_points[0], top_points[1]], fill=(180, 210, 240), width=2)
    draw.line([top_points[1], top_points[2]], fill=(180, 210, 240), width=2)

    # Save the image
    img.save(output_path, 'PNG')
    print(f"Sample product image saved to: {output_path}")
    return output_path


def create_sample_background(output_path: str = "sample_background.png"):
    """
    Create a sample background image.
    """
    size = (1920, 1080)
    img = Image.new('RGB', size)
    pixels = img.load()

    # Create a nice gradient
    for y in range(size[1]):
        for x in range(size[0]):
            # Radial gradient from center
            cx, cy = size[0] // 2, size[1] // 2
            dist = np.sqrt((x - cx)**2 + (y - cy)**2)
            max_dist = np.sqrt(cx**2 + cy**2)
            ratio = dist / max_dist

            # Purple to dark blue gradient
            r = int(80 - ratio * 50)
            g = int(60 - ratio * 40)
            b = int(120 - ratio * 60)
            pixels[x, y] = (max(0, r), max(0, g), max(0, b))

    img.save(output_path, 'PNG')
    print(f"Sample background image saved to: {output_path}")
    return output_path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Create sample images for testing")
    parser.add_argument('--product', default='sample_product.png', help='Output path for product image')
    parser.add_argument('--background', default='sample_background.png', help='Output path for background image')
    parser.add_argument('--all', action='store_true', help='Create both product and background')

    args = parser.parse_args()

    if args.all:
        create_sample_product(args.product)
        create_sample_background(args.background)
    else:
        create_sample_product(args.product)

    print("\nYou can now test the video generator:")
    print(f"  python main.py generate {args.product} output.mp4 --preset elegant")
