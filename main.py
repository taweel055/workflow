#!/usr/bin/env python3
"""
Product Video Generator - CLI Interface

Generate professional promotional videos from product images.
"""

import click
from pathlib import Path
from typing import Optional
import sys

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich.table import Table

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.video_generator import (
    VideoGenerator,
    VideoConfig,
    VideoOrientation,
    create_preset_config,
)
from src.animation_engine import AnimationType, EasingFunction

console = Console()


def parse_color(color_str: str) -> tuple:
    """Parse color string to RGB tuple."""
    color_str = color_str.strip()

    # Handle hex format
    if color_str.startswith('#'):
        color_str = color_str[1:]
        if len(color_str) == 6:
            return (
                int(color_str[0:2], 16),
                int(color_str[2:4], 16),
                int(color_str[4:6], 16)
            )

    # Handle RGB format "r,g,b"
    if ',' in color_str:
        parts = [int(p.strip()) for p in color_str.split(',')]
        if len(parts) == 3:
            return tuple(parts)

    raise ValueError(f"Invalid color format: {color_str}. Use #RRGGBB or R,G,B")


def list_presets():
    """Display available presets."""
    table = Table(title="Available Presets")
    table.add_column("Preset", style="cyan")
    table.add_column("Description", style="white")
    table.add_column("Orientation", style="green")
    table.add_column("Duration", style="yellow")

    presets_info = [
        ("elegant", "Subtle animations with soft glow", "Vertical", "20s"),
        ("energetic", "Dynamic zoom and pulse effects", "Vertical", "15s"),
        ("minimal", "Clean white background, simple shadows", "Vertical", "20s"),
        ("luxury", "Ken Burns effect with reflections", "Vertical", "25s"),
        ("tech", "Blue glow with swing animation", "Horizontal", "20s"),
        ("social", "Square format for social media", "Square", "15s"),
    ]

    for name, desc, orient, duration in presets_info:
        table.add_row(name, desc, orient, duration)

    console.print(table)


def list_animations():
    """Display available animation types."""
    table = Table(title="Available Animations")
    table.add_column("Animation", style="cyan")
    table.add_column("Description", style="white")
    table.add_column("Best For", style="green")

    animations = [
        ("slide_in_left", "Slide in from left edge", "Entrance"),
        ("slide_in_right", "Slide in from right edge", "Entrance"),
        ("slide_in_top", "Slide in from top edge", "Entrance"),
        ("slide_in_bottom", "Slide in from bottom edge", "Entrance"),
        ("fade_in", "Fade in from transparent", "Entrance/Exit"),
        ("zoom_in", "Zoom in from small to normal", "Entrance"),
        ("zoom_out", "Zoom out from large to normal", "Entrance"),
        ("float", "Gentle up/down floating motion", "Main"),
        ("pulse", "Rhythmic scale pulsing", "Main"),
        ("rotate", "Full rotation animation", "Main"),
        ("swing", "Side-to-side swinging", "Main"),
        ("ken_burns", "Slow zoom with pan", "Main"),
        ("pan_left", "Pan from right to left", "Main"),
        ("pan_right", "Pan from left to right", "Main"),
    ]

    for name, desc, best_for in animations:
        table.add_row(name, desc, best_for)

    console.print(table)


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Product Video Generator - Create professional promotional videos from product images."""
    pass


@cli.command()
@click.argument('product_image', type=click.Path(exists=True))
@click.argument('output', type=click.Path())
@click.option('--background', '-b', type=click.Path(exists=True), help='Custom background image')
@click.option('--preset', '-p', type=str, help='Use a preset configuration (elegant, energetic, minimal, luxury, tech, social)')
@click.option('--orientation', '-o', type=click.Choice(['vertical', 'horizontal', 'square']), default='vertical', help='Video orientation')
@click.option('--duration', '-d', type=float, default=20.0, help='Video duration in seconds (15-30)')
@click.option('--fps', type=int, default=30, help='Frames per second')
@click.option('--entrance', type=str, default='zoom_in', help='Entrance animation type')
@click.option('--main', type=str, default='float', help='Main animation type')
@click.option('--exit', type=str, default='fade_in', help='Exit animation type')
@click.option('--bg-color', type=str, help='Background color (#RRGGBB or R,G,B)')
@click.option('--gradient-start', type=str, help='Gradient start color')
@click.option('--gradient-end', type=str, help='Gradient end color')
@click.option('--gradient-dir', type=click.Choice(['vertical', 'horizontal', 'diagonal', 'radial']), default='radial', help='Gradient direction')
@click.option('--no-glow', is_flag=True, help='Disable glow effect')
@click.option('--glow-color', type=str, default='255,255,255', help='Glow color')
@click.option('--glow-intensity', type=float, default=0.4, help='Glow intensity (0.0-1.0)')
@click.option('--no-shadow', is_flag=True, help='Disable shadow effect')
@click.option('--no-vignette', is_flag=True, help='Disable vignette effect')
@click.option('--reflection', is_flag=True, help='Add reflection effect')
@click.option('--keep-bg', is_flag=True, help='Keep original product background')
@click.option('--padding', type=float, default=0.15, help='Product padding (0.0-0.5)')
def generate(
    product_image: str,
    output: str,
    background: Optional[str],
    preset: Optional[str],
    orientation: str,
    duration: float,
    fps: int,
    entrance: str,
    main: str,
    exit: str,
    bg_color: Optional[str],
    gradient_start: Optional[str],
    gradient_end: Optional[str],
    gradient_dir: str,
    no_glow: bool,
    glow_color: str,
    glow_intensity: float,
    no_shadow: bool,
    no_vignette: bool,
    reflection: bool,
    keep_bg: bool,
    padding: float,
):
    """
    Generate a promotional video from a product image.

    PRODUCT_IMAGE: Path to the product image (PNG/JPG)
    OUTPUT: Path for the output video file (MP4)
    """
    console.print(Panel.fit(
        "[bold blue]Product Video Generator[/bold blue]\n"
        "Creating professional promotional video...",
        border_style="blue"
    ))

    # Validate duration
    if duration < 5 or duration > 60:
        console.print("[yellow]Warning: Duration adjusted to valid range (5-60 seconds)[/yellow]")
        duration = max(5, min(60, duration))

    try:
        # Create configuration
        if preset:
            console.print(f"[cyan]Using preset: {preset}[/cyan]")
            config = create_preset_config(preset)
        else:
            # Build custom configuration
            config = VideoConfig()

        # Apply command-line overrides
        orientation_map = {
            'vertical': VideoOrientation.VERTICAL,
            'horizontal': VideoOrientation.HORIZONTAL,
            'square': VideoOrientation.SQUARE,
        }
        config.orientation = orientation_map.get(orientation, VideoOrientation.VERTICAL)
        config.duration = duration
        config.fps = fps

        # Parse animation types
        entrance_map = {
            'slide_in_left': AnimationType.SLIDE_IN_LEFT,
            'slide_in_right': AnimationType.SLIDE_IN_RIGHT,
            'slide_in_top': AnimationType.SLIDE_IN_TOP,
            'slide_in_bottom': AnimationType.SLIDE_IN_BOTTOM,
            'fade_in': AnimationType.FADE_IN,
            'zoom_in': AnimationType.ZOOM_IN,
            'zoom_out': AnimationType.ZOOM_OUT,
        }
        main_map = {
            'float': AnimationType.FLOAT,
            'pulse': AnimationType.PULSE,
            'rotate': AnimationType.ROTATE,
            'swing': AnimationType.SWING,
            'ken_burns': AnimationType.KEN_BURNS,
            'pan_left': AnimationType.PAN_LEFT,
            'pan_right': AnimationType.PAN_RIGHT,
        }

        if entrance in entrance_map:
            config.entrance_animation = entrance_map[entrance]
        if main in main_map:
            config.main_animation = main_map[main]
        if exit in entrance_map:
            config.exit_animation = entrance_map[exit]

        # Background settings
        if bg_color:
            config.background_color = parse_color(bg_color)
        if gradient_start:
            config.gradient_start = parse_color(gradient_start)
        if gradient_end:
            config.gradient_end = parse_color(gradient_end)
        config.gradient_direction = gradient_dir

        # Effects
        config.add_glow = not no_glow
        if glow_color:
            config.glow_color = parse_color(glow_color)
        config.glow_intensity = glow_intensity
        config.add_shadow = not no_shadow
        config.add_vignette = not no_vignette
        config.add_reflection = reflection
        config.product_padding = padding

        # Display configuration
        res = config.get_resolution()
        console.print(f"[dim]Resolution: {res[0]}x{res[1]} @ {config.fps}fps[/dim]")
        console.print(f"[dim]Duration: {config.duration}s ({int(config.duration * config.fps)} frames)[/dim]")

        # Create generator
        generator = VideoGenerator(config)

        # Generate video with progress
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("Generating video...", total=100)

            def update_progress(message, percent):
                progress.update(task, completed=percent, description=message)

            output_path = generator.generate_video(
                product_image,
                output,
                background_path=background,
                remove_bg=not keep_bg,
                progress_callback=update_progress
            )

        console.print(Panel.fit(
            f"[bold green]Video generated successfully![/bold green]\n"
            f"Output: [cyan]{output_path}[/cyan]",
            border_style="green"
        ))

    except FileNotFoundError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise SystemExit(1)
    except ValueError as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        raise SystemExit(1)
    except ImportError as e:
        console.print(f"[bold red]Missing Dependency:[/bold red] {e}")
        console.print("[yellow]Run: pip install -r requirements.txt[/yellow]")
        raise SystemExit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise SystemExit(1)


@cli.command()
def presets():
    """List available preset configurations."""
    list_presets()


@cli.command()
def animations():
    """List available animation types."""
    list_animations()


@cli.command()
@click.argument('product_image', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Output path for processed image')
def remove_bg(product_image: str, output: Optional[str]):
    """
    Remove background from a product image.

    PRODUCT_IMAGE: Path to the product image
    """
    from src.background_remover import BackgroundRemover

    console.print("[cyan]Removing background...[/cyan]")

    try:
        remover = BackgroundRemover()
        result = remover.process_product_image(product_image, force_remove_bg=True)

        if output is None:
            path = Path(product_image)
            output = str(path.parent / f"{path.stem}_nobg.png")

        result.save(output, 'PNG')
        console.print(f"[green]Saved to: {output}[/green]")

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise SystemExit(1)


@cli.command()
@click.option('--width', type=int, default=1080, help='Image width')
@click.option('--height', type=int, default=1920, help='Image height')
@click.option('--color1', type=str, default='40,40,60', help='Start color')
@click.option('--color2', type=str, default='20,20,30', help='End color')
@click.option('--direction', type=click.Choice(['vertical', 'horizontal', 'diagonal', 'radial']), default='radial')
@click.option('--output', '-o', type=click.Path(), default='gradient_background.png', help='Output path')
def create_gradient(width: int, height: int, color1: str, color2: str, direction: str, output: str):
    """Create a gradient background image."""
    from src.image_processor import ImageProcessor

    console.print("[cyan]Creating gradient background...[/cyan]")

    try:
        processor = ImageProcessor()
        gradient = processor.create_gradient_background(
            (width, height),
            parse_color(color1),
            parse_color(color2),
            direction
        )
        gradient.save(output, 'PNG')
        console.print(f"[green]Saved to: {output}[/green]")

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise SystemExit(1)


@cli.command()
def info():
    """Display system information and dependencies."""
    table = Table(title="System Information")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="white")

    # Check dependencies
    deps = [
        ('opencv-python', 'cv2'),
        ('Pillow', 'PIL'),
        ('numpy', 'numpy'),
        ('moviepy', 'moviepy'),
        ('rembg', 'rembg'),
        ('click', 'click'),
        ('rich', 'rich'),
    ]

    for name, module in deps:
        try:
            __import__(module)
            table.add_row(name, "[green]Installed[/green]")
        except ImportError:
            table.add_row(name, "[red]Missing[/red]")

    console.print(table)


if __name__ == '__main__':
    cli()
