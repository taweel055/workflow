# Product Video Generator

A Python-based workflow that generates professional promotional videos from product images. Supports automatic background removal, smooth animations, and various visual effects.

## Features

- **Automatic Background Removal**: Uses rembg for intelligent background removal
- **Multiple Animation Effects**: Slide, fade, zoom, rotate, float, pulse, and more
- **Customizable Backgrounds**: Solid colors, gradients (vertical, horizontal, diagonal, radial), or custom images
- **Professional Effects**: Glow, shadows, reflections, vignettes, and color grading
- **Multiple Output Formats**: Vertical (1080x1920), horizontal (1920x1080), or square (1080x1080)
- **Preset Configurations**: Quick start with elegant, energetic, minimal, luxury, tech, or social presets
- **CLI Interface**: Easy command-line usage with rich progress display
- **Programmatic API**: Full Python API for integration into other workflows

## Installation

```bash
# Clone or download the project
cd product-video-generator

# Install dependencies
pip install -r requirements.txt
```

### Dependencies

- `opencv-python` - Video generation
- `Pillow` - Image processing
- `numpy` - Numerical operations
- `rembg` - Background removal
- `click` - CLI interface
- `rich` - Terminal output formatting

## Quick Start

### CLI Usage

```bash
# Basic usage - generate video with default settings
python main.py generate product.png output.mp4

# Use a preset configuration
python main.py generate product.png output.mp4 --preset elegant

# Custom background image
python main.py generate product.png output.mp4 --background bg.jpg

# Full customization
python main.py generate product.png output.mp4 \
    --orientation vertical \
    --duration 20 \
    --entrance zoom_in \
    --main float \
    --exit fade_in \
    --gradient-start "50,40,70" \
    --gradient-end "20,15,30" \
    --glow-color "255,200,255" \
    --glow-intensity 0.5
```

### Available Commands

```bash
# Generate a promotional video
python main.py generate [OPTIONS] PRODUCT_IMAGE OUTPUT

# List available presets
python main.py presets

# List available animations
python main.py animations

# Remove background from an image
python main.py remove-bg PRODUCT_IMAGE [-o OUTPUT]

# Create a gradient background
python main.py create-gradient [OPTIONS] [-o OUTPUT]

# Check system dependencies
python main.py info
```

## CLI Options

### Generate Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `--background, -b` | Custom background image path | None |
| `--preset, -p` | Use preset configuration | None |
| `--orientation, -o` | Video orientation (vertical/horizontal/square) | vertical |
| `--duration, -d` | Video duration in seconds | 20.0 |
| `--fps` | Frames per second | 30 |
| `--entrance` | Entrance animation type | zoom_in |
| `--main` | Main animation type | float |
| `--exit` | Exit animation type | fade_in |
| `--bg-color` | Background color (#RRGGBB or R,G,B) | 30,30,40 |
| `--gradient-start` | Gradient start color | None |
| `--gradient-end` | Gradient end color | None |
| `--gradient-dir` | Gradient direction | radial |
| `--no-glow` | Disable glow effect | False |
| `--glow-color` | Glow color | 255,255,255 |
| `--glow-intensity` | Glow intensity (0.0-1.0) | 0.4 |
| `--no-shadow` | Disable shadow effect | False |
| `--no-vignette` | Disable vignette effect | False |
| `--reflection` | Add reflection effect | False |
| `--keep-bg` | Keep original product background | False |
| `--padding` | Product padding (0.0-0.5) | 0.15 |

## Available Presets

| Preset | Description | Orientation | Duration |
|--------|-------------|-------------|----------|
| elegant | Subtle animations with soft glow | Vertical | 20s |
| energetic | Dynamic zoom and pulse effects | Vertical | 15s |
| minimal | Clean white background, simple shadows | Vertical | 20s |
| luxury | Ken Burns effect with reflections | Vertical | 25s |
| tech | Blue glow with swing animation | Horizontal | 20s |
| social | Square format for social media | Square | 15s |

## Animation Types

### Entrance/Exit Animations
- `slide_in_left` - Slide in from left edge
- `slide_in_right` - Slide in from right edge
- `slide_in_top` - Slide in from top edge
- `slide_in_bottom` - Slide in from bottom edge
- `fade_in` - Fade in from transparent
- `zoom_in` - Zoom in from small to normal
- `zoom_out` - Zoom out from large to normal

### Main Animations
- `float` - Gentle up/down floating motion
- `pulse` - Rhythmic scale pulsing
- `rotate` - Full rotation animation
- `swing` - Side-to-side swinging
- `ken_burns` - Slow zoom with pan
- `pan_left` - Pan from right to left
- `pan_right` - Pan from left to right

### Easing Functions
- `linear` - Constant speed
- `ease_in` - Start slow, end fast
- `ease_out` - Start fast, end slow
- `ease_in_out` - Start and end slow
- `bounce` - Bouncy effect
- `elastic` - Elastic spring effect
- `back` - Overshoot effect

## Programmatic Usage

```python
from src.video_generator import VideoGenerator, VideoConfig, VideoOrientation
from src.animation_engine import AnimationType, EasingFunction

# Create custom configuration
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

# Create generator
generator = VideoGenerator(config)

# Generate video with progress callback
def on_progress(message, percent):
    print(f"{message}: {percent}%")

output = generator.generate_video(
    product_path="my_product.png",
    output_path="promotional_video.mp4",
    background_path=None,
    remove_bg=True,
    progress_callback=on_progress
)
```

### Using Individual Components

```python
from src.image_processor import ImageProcessor
from src.background_remover import BackgroundRemover
from src.effects import EffectsEngine

# Remove background from image
remover = BackgroundRemover()
product = remover.process_product_image("product.png")
product.save("product_nobg.png")

# Create gradient background
processor = ImageProcessor()
background = processor.create_gradient_background(
    size=(1080, 1920),
    color1=(50, 40, 70),
    color2=(20, 15, 30),
    direction="radial"
)
background.save("background.png")

# Add effects
effects = EffectsEngine()
product_with_glow = effects.add_glow(
    product,
    glow_color=(255, 200, 255),
    glow_radius=20,
    glow_intensity=0.5
)
```

## Output Specifications

- **Format**: MP4 (H.264 codec)
- **Resolutions**:
  - Vertical: 1080x1920 (9:16 aspect ratio)
  - Horizontal: 1920x1080 (16:9 aspect ratio)
  - Square: 1080x1080 (1:1 aspect ratio)
- **Frame Rate**: 30 fps (configurable)
- **Duration**: 15-30 seconds (configurable)

## Project Structure

```
product-video-generator/
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── src/
│   ├── __init__.py        # Package initialization
│   ├── image_processor.py # Image manipulation utilities
│   ├── background_remover.py # Background removal
│   ├── animation_engine.py # Animation system
│   ├── effects.py         # Visual effects
│   └── video_generator.py # Main video generation pipeline
├── examples/
│   └── example_usage.py   # Usage examples
├── assets/                # Place product images here
└── output/                # Generated videos
```

## Tips for Best Results

1. **Product Images**: Use high-resolution images (at least 1000x1000 pixels)
2. **Clean Backgrounds**: While auto-removal works well, images with simple backgrounds yield better results
3. **Lighting**: Products with good, even lighting produce better cutouts
4. **File Formats**: PNG with transparency works best; JPG is also supported
5. **Duration**: 15-25 seconds is optimal for social media promotional videos

## Troubleshooting

### Missing Dependencies
```bash
python main.py info  # Check which dependencies are installed
pip install -r requirements.txt  # Install all dependencies
```

### Background Removal Issues
- Try using `--keep-bg` if the product already has a transparent background
- Use high-quality source images for better edge detection

### Video Codec Issues
- The default codec is 'mp4v'. If you encounter issues, the system will attempt to use available alternatives
- Ensure ffmpeg is installed for best codec support

## License

MIT License - See LICENSE file for details.
