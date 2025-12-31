"""
Visual effects for product videos including glow, highlights, and transitions.
"""

import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
from typing import Tuple, List, Optional
import math


class EffectsEngine:
    """Engine for applying visual effects to images."""

    @staticmethod
    def add_glow(
        image: Image.Image,
        glow_color: Tuple[int, int, int] = (255, 255, 255),
        glow_radius: int = 20,
        glow_intensity: float = 0.5
    ) -> Image.Image:
        """
        Add a glow effect around the product.

        Args:
            image: Image with transparency (product)
            glow_color: Color of the glow (RGB)
            glow_radius: Radius of the glow effect
            glow_intensity: Intensity of the glow (0.0 to 1.0)

        Returns:
            Image with glow effect
        """
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        # Create glow layer from alpha channel
        alpha = image.split()[3]

        # Create colored glow
        glow = Image.new('RGBA', image.size, glow_color + (0,))
        glow.putalpha(alpha)

        # Blur the glow
        glow = glow.filter(ImageFilter.GaussianBlur(glow_radius))

        # Adjust glow intensity
        glow_alpha = glow.split()[3]
        glow_alpha = glow_alpha.point(lambda p: int(p * glow_intensity))
        glow.putalpha(glow_alpha)

        # Create result with extra space for glow
        padding = glow_radius * 2
        result_size = (image.width + padding * 2, image.height + padding * 2)
        result = Image.new('RGBA', result_size, (0, 0, 0, 0))

        # Paste glow and then image
        result.paste(glow, (padding, padding), glow)
        result.paste(image, (padding, padding), image)

        return result

    @staticmethod
    def add_highlight(
        image: Image.Image,
        highlight_position: Tuple[float, float] = (0.3, 0.3),
        highlight_size: float = 0.4,
        highlight_intensity: float = 0.3
    ) -> Image.Image:
        """
        Add a highlight/shine effect to the product.

        Args:
            image: Product image
            highlight_position: Position of highlight center (0.0 to 1.0)
            highlight_size: Size of the highlight relative to image
            highlight_intensity: Intensity of the highlight

        Returns:
            Image with highlight effect
        """
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        result = image.copy()

        # Create highlight layer
        highlight = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(highlight)

        # Calculate highlight position and size
        center_x = int(image.width * highlight_position[0])
        center_y = int(image.height * highlight_position[1])
        radius = int(min(image.width, image.height) * highlight_size)

        # Draw radial gradient for highlight
        for r in range(radius, 0, -1):
            alpha = int(255 * highlight_intensity * (1 - r / radius) ** 2)
            draw.ellipse(
                [center_x - r, center_y - r, center_x + r, center_y + r],
                fill=(255, 255, 255, alpha)
            )

        # Composite highlight with original using alpha mask
        alpha_mask = image.split()[3]
        highlight.putalpha(ImageEnhance.Brightness(alpha_mask).enhance(1.0))

        # Blend highlight with result
        result = Image.alpha_composite(result, highlight)

        return result

    @staticmethod
    def add_reflection(
        image: Image.Image,
        reflection_height: float = 0.3,
        reflection_opacity: float = 0.3,
        fade_start: float = 0.0
    ) -> Image.Image:
        """
        Add a reflection effect below the product.

        Args:
            image: Product image with transparency
            reflection_height: Height of reflection as fraction of original
            reflection_opacity: Starting opacity of reflection
            fade_start: Where the fade begins (0.0 = top, 1.0 = bottom)

        Returns:
            Image with reflection
        """
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        # Create flipped reflection
        reflection = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        reflection_h = int(image.height * reflection_height)
        reflection = reflection.crop((0, 0, reflection.width, reflection_h))

        # Create gradient mask for fade effect
        mask = Image.new('L', reflection.size, 0)
        for y in range(reflection.height):
            progress = y / reflection.height
            if progress >= fade_start:
                fade_progress = (progress - fade_start) / (1 - fade_start)
                alpha = int(255 * reflection_opacity * (1 - fade_progress))
            else:
                alpha = int(255 * reflection_opacity)
            for x in range(reflection.width):
                mask.putpixel((x, y), alpha)

        # Apply fade mask to reflection alpha
        r, g, b, a = reflection.split()
        # Multiply existing alpha with mask
        a_array = np.array(a, dtype=np.float32)
        mask_array = np.array(mask, dtype=np.float32) / 255.0
        new_alpha = (a_array * mask_array).astype(np.uint8)
        reflection.putalpha(Image.fromarray(new_alpha))

        # Create result image
        gap = 5  # Small gap between product and reflection
        result_height = image.height + gap + reflection.height
        result = Image.new('RGBA', (image.width, result_height), (0, 0, 0, 0))

        # Paste original and reflection
        result.paste(image, (0, 0), image)
        result.paste(reflection, (0, image.height + gap), reflection)

        return result

    @staticmethod
    def apply_vignette(
        image: Image.Image,
        intensity: float = 0.5,
        radius: float = 0.8
    ) -> Image.Image:
        """
        Apply a vignette effect to the image.

        Args:
            image: Input image
            intensity: Darkness intensity at edges (0.0 to 1.0)
            radius: Size of the clear center area (0.0 to 1.0)

        Returns:
            Image with vignette effect
        """
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        result = image.copy()
        width, height = result.size

        # Create vignette mask
        vignette = Image.new('L', (width, height), 255)
        center_x, center_y = width // 2, height // 2
        max_dist = math.sqrt(center_x**2 + center_y**2)

        pixels = vignette.load()
        for y in range(height):
            for x in range(width):
                dist = math.sqrt((x - center_x)**2 + (y - center_y)**2)
                normalized_dist = dist / max_dist

                if normalized_dist > radius:
                    # Apply darkening beyond radius
                    fade = (normalized_dist - radius) / (1 - radius)
                    darkness = int(255 * (1 - intensity * fade))
                    pixels[x, y] = darkness

        # Apply vignette by darkening
        rgb = result.convert('RGB')
        darkened = Image.composite(
            rgb,
            Image.new('RGB', (width, height), (0, 0, 0)),
            vignette
        )

        # Restore alpha channel
        if result.mode == 'RGBA':
            darkened = darkened.convert('RGBA')
            darkened.putalpha(result.split()[3])

        return darkened

    @staticmethod
    def create_particle_overlay(
        size: Tuple[int, int],
        particle_count: int = 50,
        particle_color: Tuple[int, int, int, int] = (255, 255, 255, 100),
        min_size: int = 2,
        max_size: int = 8,
        seed: Optional[int] = None
    ) -> Image.Image:
        """
        Create a particle/dust overlay effect.

        Args:
            size: Image size (width, height)
            particle_count: Number of particles
            particle_color: Particle color (RGBA)
            min_size: Minimum particle size
            max_size: Maximum particle size
            seed: Random seed for reproducibility

        Returns:
            Transparent image with particles
        """
        if seed is not None:
            np.random.seed(seed)

        overlay = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        for _ in range(particle_count):
            x = np.random.randint(0, size[0])
            y = np.random.randint(0, size[1])
            radius = np.random.randint(min_size, max_size)

            # Random opacity variation
            alpha = int(particle_color[3] * np.random.uniform(0.3, 1.0))
            color = particle_color[:3] + (alpha,)

            draw.ellipse(
                [x - radius, y - radius, x + radius, y + radius],
                fill=color
            )

        # Apply blur for softer particles
        overlay = overlay.filter(ImageFilter.GaussianBlur(1))

        return overlay

    @staticmethod
    def apply_color_grade(
        image: Image.Image,
        shadows_color: Tuple[int, int, int] = (0, 0, 20),
        midtones_color: Tuple[int, int, int] = (0, 0, 0),
        highlights_color: Tuple[int, int, int] = (255, 250, 240),
        intensity: float = 0.3
    ) -> Image.Image:
        """
        Apply cinematic color grading.

        Args:
            image: Input image
            shadows_color: Color tint for shadows
            midtones_color: Color tint for midtones
            highlights_color: Color tint for highlights
            intensity: Effect intensity (0.0 to 1.0)

        Returns:
            Color graded image
        """
        if image.mode == 'RGBA':
            rgb = image.convert('RGB')
            alpha = image.split()[3]
        else:
            rgb = image.convert('RGB')
            alpha = None

        # Convert to numpy for processing
        img_array = np.array(rgb, dtype=np.float32)

        # Calculate luminance
        luminance = 0.299 * img_array[:, :, 0] + 0.587 * img_array[:, :, 1] + 0.114 * img_array[:, :, 2]
        luminance = luminance / 255.0

        # Create color adjustment based on luminance
        result = img_array.copy()

        for i in range(3):
            # Shadow adjustment (low luminance)
            shadow_adj = shadows_color[i] * (1 - luminance) ** 2

            # Highlight adjustment (high luminance)
            highlight_adj = (highlights_color[i] - 128) * luminance ** 2

            # Apply adjustments
            result[:, :, i] = img_array[:, :, i] + (shadow_adj + highlight_adj) * intensity

        # Clip values
        result = np.clip(result, 0, 255).astype(np.uint8)

        # Convert back to PIL
        result_img = Image.fromarray(result, 'RGB')

        # Restore alpha if present
        if alpha is not None:
            result_img = result_img.convert('RGBA')
            result_img.putalpha(alpha)

        return result_img

    @staticmethod
    def create_lens_flare(
        size: Tuple[int, int],
        position: Tuple[int, int],
        flare_color: Tuple[int, int, int] = (255, 200, 100),
        intensity: float = 0.5,
        num_rays: int = 8
    ) -> Image.Image:
        """
        Create a lens flare effect.

        Args:
            size: Image size
            position: Flare center position
            flare_color: Color of the flare
            intensity: Flare intensity
            num_rays: Number of flare rays

        Returns:
            Transparent image with lens flare
        """
        flare = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(flare)

        x, y = position

        # Create central glow
        for r in range(100, 0, -2):
            alpha = int(255 * intensity * (1 - r / 100) ** 2)
            color = flare_color + (alpha,)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=color)

        # Create rays
        ray_length = min(size) // 3
        for i in range(num_rays):
            angle = (2 * math.pi * i) / num_rays
            end_x = x + int(ray_length * math.cos(angle))
            end_y = y + int(ray_length * math.sin(angle))

            # Draw tapered ray
            for w in range(10, 0, -1):
                alpha = int(100 * intensity * (w / 10))
                color = flare_color + (alpha,)
                draw.line([(x, y), (end_x, end_y)], fill=color, width=w)

        # Apply blur
        flare = flare.filter(ImageFilter.GaussianBlur(5))

        return flare

    @staticmethod
    def create_transition_frame(
        frame1: Image.Image,
        frame2: Image.Image,
        progress: float,
        transition_type: str = "fade"
    ) -> Image.Image:
        """
        Create a transition frame between two images.

        Args:
            frame1: Starting frame
            frame2: Ending frame
            progress: Transition progress (0.0 to 1.0)
            transition_type: Type of transition ("fade", "wipe_left", "wipe_right", "dissolve")

        Returns:
            Transition frame
        """
        if frame1.size != frame2.size:
            frame2 = frame2.resize(frame1.size, Image.Resampling.LANCZOS)

        if frame1.mode != 'RGBA':
            frame1 = frame1.convert('RGBA')
        if frame2.mode != 'RGBA':
            frame2 = frame2.convert('RGBA')

        if transition_type == "fade":
            # Simple cross-fade
            return Image.blend(frame1, frame2, progress)

        elif transition_type == "wipe_left":
            # Wipe from right to left
            result = frame1.copy()
            wipe_x = int(frame1.width * (1 - progress))
            if wipe_x < frame1.width:
                crop = frame2.crop((wipe_x, 0, frame2.width, frame2.height))
                result.paste(crop, (wipe_x, 0))
            return result

        elif transition_type == "wipe_right":
            # Wipe from left to right
            result = frame1.copy()
            wipe_x = int(frame1.width * progress)
            if wipe_x > 0:
                crop = frame2.crop((0, 0, wipe_x, frame2.height))
                result.paste(crop, (0, 0))
            return result

        elif transition_type == "dissolve":
            # Random pixel dissolve
            result = frame1.copy()
            mask = np.random.random((frame1.height, frame1.width)) < progress
            mask = Image.fromarray((mask * 255).astype(np.uint8), 'L')
            result = Image.composite(frame2, frame1, mask)
            return result

        return Image.blend(frame1, frame2, progress)
