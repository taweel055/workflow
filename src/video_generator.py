"""
Video generation pipeline for creating promotional product videos.
"""

import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from typing import Tuple, Optional, List, Union, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
import tempfile
import os

from .image_processor import ImageProcessor
from .background_remover import BackgroundRemover
from .animation_engine import AnimationEngine, AnimationType, EasingFunction
from .effects import EffectsEngine


class VideoOrientation(Enum):
    """Video orientation options."""
    HORIZONTAL = "horizontal"  # 1920x1080
    VERTICAL = "vertical"  # 1080x1920
    SQUARE = "square"  # 1080x1080


@dataclass
class VideoConfig:
    """Configuration for video generation."""
    # Video settings
    orientation: VideoOrientation = VideoOrientation.VERTICAL
    fps: int = 30
    duration: float = 20.0  # seconds
    codec: str = "mp4v"  # or 'avc1' for H.264

    # Animation settings
    entrance_animation: AnimationType = AnimationType.ZOOM_IN
    main_animation: AnimationType = AnimationType.FLOAT
    exit_animation: AnimationType = AnimationType.FADE_IN
    entrance_duration: float = 0.15
    exit_duration: float = 0.15
    entrance_easing: EasingFunction = EasingFunction.EASE_OUT
    main_easing: EasingFunction = EasingFunction.EASE_IN_OUT
    exit_easing: EasingFunction = EasingFunction.EASE_IN

    # Background settings
    background_color: Tuple[int, int, int] = (30, 30, 40)
    gradient_start: Optional[Tuple[int, int, int]] = None
    gradient_end: Optional[Tuple[int, int, int]] = None
    gradient_direction: str = "radial"

    # Effects
    add_glow: bool = True
    glow_color: Tuple[int, int, int] = (255, 255, 255)
    glow_radius: int = 15
    glow_intensity: float = 0.4
    add_shadow: bool = True
    shadow_offset: Tuple[int, int] = (15, 15)
    shadow_blur: int = 20
    add_vignette: bool = True
    vignette_intensity: float = 0.3
    add_reflection: bool = False
    reflection_opacity: float = 0.2

    # Product settings
    product_padding: float = 0.15  # Padding as percentage of frame
    product_position: str = "center"  # "center", "top", "bottom"

    # Parallax (for background movement)
    enable_parallax: bool = True
    parallax_intensity: float = 0.02

    def get_resolution(self) -> Tuple[int, int]:
        """Get video resolution based on orientation."""
        resolutions = {
            VideoOrientation.HORIZONTAL: (1920, 1080),
            VideoOrientation.VERTICAL: (1080, 1920),
            VideoOrientation.SQUARE: (1080, 1080),
        }
        return resolutions[self.orientation]


class VideoGenerator:
    """Main class for generating promotional product videos."""

    def __init__(self, config: Optional[VideoConfig] = None):
        """
        Initialize the video generator.

        Args:
            config: Video configuration settings
        """
        self.config = config or VideoConfig()
        self.image_processor = ImageProcessor()
        self.bg_remover = BackgroundRemover()
        self.effects_engine = EffectsEngine()
        self.animation_engine = AnimationEngine(
            self.config.get_resolution(),
            self.config.fps
        )

    def prepare_product_image(
        self,
        product_path: Union[str, Path],
        remove_bg: bool = True
    ) -> Image.Image:
        """
        Load and prepare product image.

        Args:
            product_path: Path to product image
            remove_bg: Whether to remove background

        Returns:
            Prepared product image with transparency
        """
        # Load image
        product = self.image_processor.load_image(product_path)

        # Remove background if needed
        if remove_bg:
            product = self.bg_remover.process_product_image(product)
            product = self.bg_remover.crop_to_content(product, padding=10)

        return product

    def prepare_background(
        self,
        background_path: Optional[Union[str, Path]] = None
    ) -> Image.Image:
        """
        Prepare background image.

        Args:
            background_path: Optional path to custom background image

        Returns:
            Background image
        """
        resolution = self.config.get_resolution()

        if background_path:
            # Load custom background
            bg = self.image_processor.load_image(background_path)
            bg = self.image_processor.resize_image(
                bg, resolution, maintain_aspect=False
            )
        elif self.config.gradient_start and self.config.gradient_end:
            # Create gradient background
            bg = self.image_processor.create_gradient_background(
                resolution,
                self.config.gradient_start,
                self.config.gradient_end,
                self.config.gradient_direction
            )
        else:
            # Create solid background
            bg = self.image_processor.create_solid_background(
                resolution,
                self.config.background_color + (255,)
            )

        return bg

    def apply_product_effects(self, product: Image.Image) -> Image.Image:
        """
        Apply visual effects to product image.

        Args:
            product: Product image

        Returns:
            Product image with effects
        """
        result = product.copy()

        # Add glow effect
        if self.config.add_glow:
            result = self.effects_engine.add_glow(
                result,
                self.config.glow_color,
                self.config.glow_radius,
                self.config.glow_intensity
            )

        # Add shadow
        if self.config.add_shadow:
            result = self.image_processor.add_shadow(
                result,
                self.config.shadow_offset,
                self.config.shadow_blur
            )

        # Add reflection
        if self.config.add_reflection:
            result = self.effects_engine.add_reflection(
                result,
                reflection_opacity=self.config.reflection_opacity
            )

        return result

    def create_parallax_background(
        self,
        background: Image.Image,
        frame_index: int,
        total_frames: int
    ) -> Image.Image:
        """
        Create parallax effect on background.

        Args:
            background: Original background
            frame_index: Current frame index
            total_frames: Total number of frames

        Returns:
            Background with parallax offset
        """
        if not self.config.enable_parallax:
            return background

        resolution = self.config.get_resolution()
        intensity = self.config.parallax_intensity

        # Calculate offset based on frame position
        progress = frame_index / max(total_frames - 1, 1)
        offset_x = int((progress - 0.5) * resolution[0] * intensity * 2)
        offset_y = int((progress - 0.5) * resolution[1] * intensity)

        # Scale up background slightly for parallax room
        scale_factor = 1.0 + intensity * 2
        scaled_size = (
            int(background.width * scale_factor),
            int(background.height * scale_factor)
        )
        scaled_bg = background.resize(scaled_size, Image.Resampling.LANCZOS)

        # Calculate crop position
        crop_x = (scaled_size[0] - resolution[0]) // 2 + offset_x
        crop_y = (scaled_size[1] - resolution[1]) // 2 + offset_y

        # Clamp crop position
        crop_x = max(0, min(crop_x, scaled_size[0] - resolution[0]))
        crop_y = max(0, min(crop_y, scaled_size[1] - resolution[1]))

        # Crop to resolution
        result = scaled_bg.crop((
            crop_x, crop_y,
            crop_x + resolution[0],
            crop_y + resolution[1]
        ))

        return result

    def generate_frames(
        self,
        product: Image.Image,
        background: Image.Image,
        progress_callback: Optional[callable] = None
    ) -> List[Image.Image]:
        """
        Generate all video frames.

        Args:
            product: Prepared product image
            background: Background image
            progress_callback: Optional callback for progress updates

        Returns:
            List of video frames
        """
        resolution = self.config.get_resolution()
        total_frames = int(self.config.duration * self.config.fps)

        # Fit product to frame
        product_resized, base_position = self.image_processor.fit_product_to_frame(
            product,
            resolution,
            self.config.product_padding,
            self.config.product_position
        )

        # Apply effects to product
        product_with_effects = self.apply_product_effects(product_resized)

        # Recalculate position after effects (which may change size)
        size_diff_x = (product_with_effects.width - product_resized.width) // 2
        size_diff_y = (product_with_effects.height - product_resized.height) // 2
        adjusted_position = (
            base_position[0] - size_diff_x + product_with_effects.width // 2,
            base_position[1] - size_diff_y + product_with_effects.height // 2
        )

        # Generate animation frames
        frames = self.animation_engine.generate_animation_sequence(
            product_with_effects,
            background,
            self.config.entrance_animation,
            self.config.main_animation,
            self.config.exit_animation,
            total_frames,
            self.config.entrance_duration,
            self.config.exit_duration,
            self.config.entrance_easing,
            self.config.main_easing,
            self.config.exit_easing,
            adjusted_position
        )

        # Apply parallax to backgrounds and post-process frames
        processed_frames = []
        for i, frame in enumerate(frames):
            # Apply parallax to get background variation
            if self.config.enable_parallax:
                parallax_bg = self.create_parallax_background(
                    background, i, total_frames
                )
                # Recomposite with parallax background
                # (simplified - in production, would need to re-render)

            # Apply vignette
            if self.config.add_vignette:
                frame = self.effects_engine.apply_vignette(
                    frame,
                    self.config.vignette_intensity
                )

            processed_frames.append(frame)

            if progress_callback:
                progress_callback(i + 1, total_frames)

        return processed_frames

    def frames_to_video(
        self,
        frames: List[Image.Image],
        output_path: Union[str, Path],
        progress_callback: Optional[callable] = None
    ) -> Path:
        """
        Convert frames to video file.

        Args:
            frames: List of PIL Image frames
            output_path: Output video file path
            progress_callback: Optional callback for progress updates

        Returns:
            Path to output video
        """
        output_path = Path(output_path)
        resolution = self.config.get_resolution()

        # Determine codec
        fourcc = cv2.VideoWriter_fourcc(*self.config.codec)

        # Create video writer
        writer = cv2.VideoWriter(
            str(output_path),
            fourcc,
            self.config.fps,
            resolution
        )

        if not writer.isOpened():
            raise RuntimeError(f"Failed to create video writer for {output_path}")

        try:
            for i, frame in enumerate(frames):
                # Convert PIL to OpenCV format
                cv_frame = self.image_processor.pil_to_cv2(frame)

                # Ensure correct size
                if cv_frame.shape[:2] != (resolution[1], resolution[0]):
                    cv_frame = cv2.resize(cv_frame, resolution)

                writer.write(cv_frame)

                if progress_callback:
                    progress_callback(i + 1, len(frames))

        finally:
            writer.release()

        return output_path

    def generate_video(
        self,
        product_path: Union[str, Path],
        output_path: Union[str, Path],
        background_path: Optional[Union[str, Path]] = None,
        remove_bg: bool = True,
        progress_callback: Optional[callable] = None
    ) -> Path:
        """
        Generate complete promotional video.

        Args:
            product_path: Path to product image
            output_path: Path for output video
            background_path: Optional custom background image
            remove_bg: Whether to remove product background
            progress_callback: Optional progress callback

        Returns:
            Path to generated video
        """
        # Prepare product image
        if progress_callback:
            progress_callback("Preparing product image...", 0)

        product = self.prepare_product_image(product_path, remove_bg)

        # Prepare background
        if progress_callback:
            progress_callback("Preparing background...", 10)

        background = self.prepare_background(background_path)

        # Generate frames
        def frame_progress(current, total):
            if progress_callback:
                pct = 10 + int((current / total) * 70)
                progress_callback(f"Generating frame {current}/{total}", pct)

        frames = self.generate_frames(product, background, frame_progress)

        # Write video
        def video_progress(current, total):
            if progress_callback:
                pct = 80 + int((current / total) * 20)
                progress_callback(f"Writing video {current}/{total}", pct)

        output = self.frames_to_video(frames, output_path, video_progress)

        if progress_callback:
            progress_callback("Complete!", 100)

        return output


def create_preset_config(preset_name: str) -> VideoConfig:
    """
    Create a configuration from a preset.

    Args:
        preset_name: Name of the preset

    Returns:
        VideoConfig with preset values
    """
    presets = {
        "elegant": VideoConfig(
            orientation=VideoOrientation.VERTICAL,
            duration=20.0,
            entrance_animation=AnimationType.FADE_IN,
            main_animation=AnimationType.FLOAT,
            exit_animation=AnimationType.FADE_IN,
            gradient_start=(40, 40, 60),
            gradient_end=(20, 20, 30),
            gradient_direction="radial",
            add_glow=True,
            glow_color=(200, 200, 255),
            glow_intensity=0.3,
            add_vignette=True,
            vignette_intensity=0.4,
        ),
        "energetic": VideoConfig(
            orientation=VideoOrientation.VERTICAL,
            duration=15.0,
            entrance_animation=AnimationType.ZOOM_IN,
            main_animation=AnimationType.PULSE,
            exit_animation=AnimationType.ZOOM_OUT,
            entrance_easing=EasingFunction.ELASTIC,
            gradient_start=(255, 100, 50),
            gradient_end=(200, 50, 100),
            gradient_direction="diagonal",
            add_glow=True,
            glow_color=(255, 200, 100),
            glow_intensity=0.5,
        ),
        "minimal": VideoConfig(
            orientation=VideoOrientation.VERTICAL,
            duration=20.0,
            entrance_animation=AnimationType.SLIDE_IN_BOTTOM,
            main_animation=AnimationType.FLOAT,
            exit_animation=AnimationType.SLIDE_IN_TOP,
            background_color=(255, 255, 255),
            add_glow=False,
            add_shadow=True,
            shadow_offset=(10, 10),
            shadow_blur=25,
            add_vignette=False,
        ),
        "luxury": VideoConfig(
            orientation=VideoOrientation.VERTICAL,
            duration=25.0,
            entrance_animation=AnimationType.FADE_IN,
            main_animation=AnimationType.KEN_BURNS,
            exit_animation=AnimationType.FADE_IN,
            entrance_duration=0.2,
            exit_duration=0.2,
            gradient_start=(50, 40, 30),
            gradient_end=(20, 15, 10),
            gradient_direction="radial",
            add_glow=True,
            glow_color=(255, 220, 180),
            glow_intensity=0.25,
            add_reflection=True,
            reflection_opacity=0.15,
            add_vignette=True,
            vignette_intensity=0.5,
        ),
        "tech": VideoConfig(
            orientation=VideoOrientation.HORIZONTAL,
            duration=20.0,
            entrance_animation=AnimationType.SLIDE_IN_LEFT,
            main_animation=AnimationType.SWING,
            exit_animation=AnimationType.SLIDE_IN_RIGHT,
            gradient_start=(10, 20, 40),
            gradient_end=(5, 10, 20),
            gradient_direction="horizontal",
            add_glow=True,
            glow_color=(0, 200, 255),
            glow_intensity=0.4,
            add_vignette=True,
        ),
        "social": VideoConfig(
            orientation=VideoOrientation.SQUARE,
            duration=15.0,
            entrance_animation=AnimationType.ZOOM_IN,
            main_animation=AnimationType.PULSE,
            exit_animation=AnimationType.ZOOM_OUT,
            entrance_easing=EasingFunction.BOUNCE,
            gradient_start=(100, 50, 150),
            gradient_end=(50, 100, 150),
            gradient_direction="diagonal",
            add_glow=True,
            glow_color=(255, 100, 200),
        ),
    }

    if preset_name not in presets:
        available = ", ".join(presets.keys())
        raise ValueError(f"Unknown preset: {preset_name}. Available: {available}")

    return presets[preset_name]
