#!/usr/bin/env python3
"""
Example usage of the Product Video Generator.

This script demonstrates various ways to use the video generator
programmatically.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.video_generator import (
    VideoGenerator,
    VideoConfig,
    VideoOrientation,
    create_preset_config,
)
from src.animation_engine import AnimationType, EasingFunction
from src.image_processor import ImageProcessor
from src.background_remover import BackgroundRemover
from src.effects import EffectsEngine


def example_basic_usage():
    """
    Basic usage: Generate a video with default settings.
    """
    print("Example 1: Basic Usage")
    print("-" * 40)

    # Create generator with default settings
    generator = VideoGenerator()

    # Generate video (replace with actual image path)
    # generator.generate_video(
    #     "product.png",
    #     "output/basic_video.mp4"
    # )

    print("Would generate video with default settings")
    print()


def example_preset_usage():
    """
    Using presets: Quick configuration with predefined styles.
    """
    print("Example 2: Using Presets")
    print("-" * 40)

    # Available presets: elegant, energetic, minimal, luxury, tech, social
    presets = ["elegant", "energetic", "minimal", "luxury", "tech", "social"]

    for preset_name in presets:
        config = create_preset_config(preset_name)
        print(f"Preset '{preset_name}':")
        print(f"  - Orientation: {config.orientation.value}")
        print(f"  - Duration: {config.duration}s")
        print(f"  - Entrance: {config.entrance_animation.value}")
        print(f"  - Main: {config.main_animation.value}")

    print()


def example_custom_config():
    """
    Custom configuration: Fine-tuned control over video generation.
    """
    print("Example 3: Custom Configuration")
    print("-" * 40)

    # Create custom configuration
    config = VideoConfig(
        # Video settings
        orientation=VideoOrientation.VERTICAL,
        fps=30,
        duration=25.0,

        # Animation settings
        entrance_animation=AnimationType.SLIDE_IN_BOTTOM,
        main_animation=AnimationType.FLOAT,
        exit_animation=AnimationType.FADE_IN,
        entrance_duration=0.2,
        exit_duration=0.15,
        entrance_easing=EasingFunction.BOUNCE,
        main_easing=EasingFunction.EASE_IN_OUT,

        # Background (gradient)
        gradient_start=(60, 40, 80),
        gradient_end=(20, 10, 30),
        gradient_direction="radial",

        # Effects
        add_glow=True,
        glow_color=(200, 150, 255),
        glow_radius=20,
        glow_intensity=0.5,
        add_shadow=True,
        shadow_offset=(20, 20),
        shadow_blur=25,
        add_vignette=True,
        vignette_intensity=0.4,
        add_reflection=True,
        reflection_opacity=0.2,

        # Product positioning
        product_padding=0.12,
        product_position="center",

        # Parallax effect
        enable_parallax=True,
        parallax_intensity=0.03,
    )

    generator = VideoGenerator(config)
    print(f"Custom config created with resolution: {config.get_resolution()}")
    print()


def example_background_removal():
    """
    Background removal: Process product images.
    """
    print("Example 4: Background Removal")
    print("-" * 40)

    remover = BackgroundRemover()

    # Methods available:
    # - remover.remove_background(image) - Remove background
    # - remover.has_transparency(image) - Check if image has transparency
    # - remover.process_product_image(image) - Smart processing
    # - remover.refine_edges(image) - Smooth edges
    # - remover.crop_to_content(image) - Crop to product bounds

    print("BackgroundRemover methods:")
    print("  - remove_background(image, alpha_matting=True)")
    print("  - has_transparency(image)")
    print("  - process_product_image(image, force_remove_bg=False)")
    print("  - refine_edges(image, feather_radius=2)")
    print("  - crop_to_content(image, padding=10)")
    print()


def example_image_processing():
    """
    Image processing: Utility functions.
    """
    print("Example 5: Image Processing")
    print("-" * 40)

    processor = ImageProcessor()

    # Create a gradient background
    # gradient = processor.create_gradient_background(
    #     size=(1080, 1920),
    #     color1=(50, 50, 70),
    #     color2=(20, 20, 30),
    #     direction="radial"
    # )

    # Available gradient directions: vertical, horizontal, diagonal, radial

    print("ImageProcessor methods:")
    print("  - load_image(path)")
    print("  - resize_image(image, target_size, maintain_aspect=True)")
    print("  - fit_product_to_frame(product, frame_size, padding=0.1)")
    print("  - create_gradient_background(size, color1, color2, direction)")
    print("  - create_solid_background(size, color)")
    print("  - composite_images(background, foreground, position)")
    print("  - enhance_image(image, brightness, contrast, saturation)")
    print("  - add_shadow(image, offset, blur_radius)")
    print()


def example_effects():
    """
    Visual effects: Available effect functions.
    """
    print("Example 6: Visual Effects")
    print("-" * 40)

    effects = EffectsEngine()

    print("EffectsEngine methods:")
    print("  - add_glow(image, glow_color, radius, intensity)")
    print("  - add_highlight(image, position, size, intensity)")
    print("  - add_reflection(image, height, opacity)")
    print("  - apply_vignette(image, intensity, radius)")
    print("  - create_particle_overlay(size, count, color)")
    print("  - apply_color_grade(image, shadows, midtones, highlights)")
    print("  - create_lens_flare(size, position, color)")
    print("  - create_transition_frame(frame1, frame2, progress, type)")
    print()


def example_animation_types():
    """
    List all available animation types.
    """
    print("Example 7: Animation Types")
    print("-" * 40)

    print("Entrance/Exit Animations:")
    entrance_anims = [
        AnimationType.SLIDE_IN_LEFT,
        AnimationType.SLIDE_IN_RIGHT,
        AnimationType.SLIDE_IN_TOP,
        AnimationType.SLIDE_IN_BOTTOM,
        AnimationType.FADE_IN,
        AnimationType.ZOOM_IN,
        AnimationType.ZOOM_OUT,
    ]
    for anim in entrance_anims:
        print(f"  - {anim.value}")

    print("\nMain Animations:")
    main_anims = [
        AnimationType.FLOAT,
        AnimationType.PULSE,
        AnimationType.ROTATE,
        AnimationType.SWING,
        AnimationType.KEN_BURNS,
        AnimationType.PAN_LEFT,
        AnimationType.PAN_RIGHT,
    ]
    for anim in main_anims:
        print(f"  - {anim.value}")

    print("\nEasing Functions:")
    easings = [
        EasingFunction.LINEAR,
        EasingFunction.EASE_IN,
        EasingFunction.EASE_OUT,
        EasingFunction.EASE_IN_OUT,
        EasingFunction.BOUNCE,
        EasingFunction.ELASTIC,
        EasingFunction.BACK,
    ]
    for easing in easings:
        print(f"  - {easing.value}")
    print()


def example_full_workflow():
    """
    Complete workflow example with all steps.
    """
    print("Example 8: Complete Workflow")
    print("-" * 40)

    print("""
# Complete workflow for generating a promotional video:

from src.video_generator import VideoGenerator, VideoConfig, VideoOrientation
from src.animation_engine import AnimationType, EasingFunction

# 1. Configure the video
config = VideoConfig(
    orientation=VideoOrientation.VERTICAL,
    duration=20.0,
    fps=30,

    # Animations
    entrance_animation=AnimationType.ZOOM_IN,
    main_animation=AnimationType.FLOAT,
    exit_animation=AnimationType.FADE_IN,
    entrance_easing=EasingFunction.EASE_OUT,

    # Background gradient
    gradient_start=(50, 40, 70),
    gradient_end=(20, 15, 30),
    gradient_direction="radial",

    # Effects
    add_glow=True,
    glow_color=(255, 200, 255),
    glow_intensity=0.4,
    add_shadow=True,
    add_vignette=True,
)

# 2. Create generator
generator = VideoGenerator(config)

# 3. Generate video with progress callback
def on_progress(message, percent):
    print(f"{message}: {percent}%")

output = generator.generate_video(
    product_path="my_product.png",
    output_path="promotional_video.mp4",
    background_path=None,  # Use gradient background
    remove_bg=True,        # Auto-remove product background
    progress_callback=on_progress
)

print(f"Video saved to: {output}")
""")


def main():
    """Run all examples."""
    print("=" * 50)
    print("Product Video Generator - Usage Examples")
    print("=" * 50)
    print()

    example_basic_usage()
    example_preset_usage()
    example_custom_config()
    example_background_removal()
    example_image_processing()
    example_effects()
    example_animation_types()
    example_full_workflow()

    print("=" * 50)
    print("For CLI usage, run: python main.py --help")
    print("=" * 50)


if __name__ == "__main__":
    main()
