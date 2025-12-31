"""
Animation engine for creating smooth product animations.
"""

import numpy as np
from PIL import Image
from typing import Tuple, List, Callable, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import math


class EasingFunction(Enum):
    """Available easing functions for animations."""
    LINEAR = "linear"
    EASE_IN = "ease_in"
    EASE_OUT = "ease_out"
    EASE_IN_OUT = "ease_in_out"
    BOUNCE = "bounce"
    ELASTIC = "elastic"
    BACK = "back"


class AnimationType(Enum):
    """Available animation types."""
    SLIDE_IN_LEFT = "slide_in_left"
    SLIDE_IN_RIGHT = "slide_in_right"
    SLIDE_IN_TOP = "slide_in_top"
    SLIDE_IN_BOTTOM = "slide_in_bottom"
    FADE_IN = "fade_in"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"
    ROTATE = "rotate"
    FLOAT = "float"
    PULSE = "pulse"
    SWING = "swing"
    PAN_LEFT = "pan_left"
    PAN_RIGHT = "pan_right"
    KEN_BURNS = "ken_burns"


@dataclass
class AnimationKeyframe:
    """Represents a keyframe in an animation."""
    time: float  # 0.0 to 1.0
    position: Tuple[float, float]  # x, y offset from center
    scale: float  # scale factor
    rotation: float  # rotation in degrees
    opacity: float  # 0.0 to 1.0


class Easing:
    """Collection of easing functions."""

    @staticmethod
    def linear(t: float) -> float:
        return t

    @staticmethod
    def ease_in(t: float) -> float:
        return t * t

    @staticmethod
    def ease_out(t: float) -> float:
        return 1 - (1 - t) * (1 - t)

    @staticmethod
    def ease_in_out(t: float) -> float:
        if t < 0.5:
            return 2 * t * t
        return 1 - pow(-2 * t + 2, 2) / 2

    @staticmethod
    def bounce(t: float) -> float:
        if t < 1 / 2.75:
            return 7.5625 * t * t
        elif t < 2 / 2.75:
            t -= 1.5 / 2.75
            return 7.5625 * t * t + 0.75
        elif t < 2.5 / 2.75:
            t -= 2.25 / 2.75
            return 7.5625 * t * t + 0.9375
        else:
            t -= 2.625 / 2.75
            return 7.5625 * t * t + 0.984375

    @staticmethod
    def elastic(t: float) -> float:
        if t == 0 or t == 1:
            return t
        p = 0.3
        s = p / 4
        return pow(2, -10 * t) * math.sin((t - s) * (2 * math.pi) / p) + 1

    @staticmethod
    def back(t: float) -> float:
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)

    @staticmethod
    def get_function(easing: EasingFunction) -> Callable[[float], float]:
        """Get easing function by enum."""
        mapping = {
            EasingFunction.LINEAR: Easing.linear,
            EasingFunction.EASE_IN: Easing.ease_in,
            EasingFunction.EASE_OUT: Easing.ease_out,
            EasingFunction.EASE_IN_OUT: Easing.ease_in_out,
            EasingFunction.BOUNCE: Easing.bounce,
            EasingFunction.ELASTIC: Easing.elastic,
            EasingFunction.BACK: Easing.back,
        }
        return mapping.get(easing, Easing.linear)


class AnimationEngine:
    """Engine for creating and applying animations to images."""

    def __init__(self, frame_size: Tuple[int, int], fps: int = 30):
        """
        Initialize the animation engine.

        Args:
            frame_size: Output frame size (width, height)
            fps: Frames per second
        """
        self.frame_size = frame_size
        self.fps = fps

    def interpolate_keyframes(
        self,
        keyframes: List[AnimationKeyframe],
        t: float,
        easing: EasingFunction = EasingFunction.EASE_IN_OUT
    ) -> AnimationKeyframe:
        """
        Interpolate between keyframes at time t.

        Args:
            keyframes: List of keyframes sorted by time
            t: Current time (0.0 to 1.0)
            easing: Easing function to use

        Returns:
            Interpolated keyframe
        """
        if not keyframes:
            return AnimationKeyframe(t, (0, 0), 1.0, 0.0, 1.0)

        # Find surrounding keyframes
        prev_kf = keyframes[0]
        next_kf = keyframes[-1]

        for i, kf in enumerate(keyframes):
            if kf.time <= t:
                prev_kf = kf
            if kf.time >= t and (i == 0 or keyframes[i-1].time <= t):
                next_kf = kf
                break

        # Calculate local progress between keyframes
        if prev_kf.time == next_kf.time:
            local_t = 1.0
        else:
            local_t = (t - prev_kf.time) / (next_kf.time - prev_kf.time)

        # Apply easing
        easing_func = Easing.get_function(easing)
        eased_t = easing_func(local_t)

        # Interpolate all properties
        position = (
            prev_kf.position[0] + (next_kf.position[0] - prev_kf.position[0]) * eased_t,
            prev_kf.position[1] + (next_kf.position[1] - prev_kf.position[1]) * eased_t
        )
        scale = prev_kf.scale + (next_kf.scale - prev_kf.scale) * eased_t
        rotation = prev_kf.rotation + (next_kf.rotation - prev_kf.rotation) * eased_t
        opacity = prev_kf.opacity + (next_kf.opacity - prev_kf.opacity) * eased_t

        return AnimationKeyframe(t, position, scale, rotation, opacity)

    def create_entrance_animation(
        self,
        animation_type: AnimationType,
        duration_frames: int,
        easing: EasingFunction = EasingFunction.EASE_OUT
    ) -> List[AnimationKeyframe]:
        """
        Create entrance animation keyframes.

        Args:
            animation_type: Type of entrance animation
            duration_frames: Duration in frames
            easing: Easing function

        Returns:
            List of keyframes
        """
        keyframes = []
        width, height = self.frame_size

        if animation_type == AnimationType.SLIDE_IN_LEFT:
            keyframes = [
                AnimationKeyframe(0.0, (-width, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.SLIDE_IN_RIGHT:
            keyframes = [
                AnimationKeyframe(0.0, (width, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.SLIDE_IN_TOP:
            keyframes = [
                AnimationKeyframe(0.0, (0, -height), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.SLIDE_IN_BOTTOM:
            keyframes = [
                AnimationKeyframe(0.0, (0, height), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.FADE_IN:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 0.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.ZOOM_IN:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 0.0, 0.0, 0.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.ZOOM_OUT:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 2.0, 0.0, 0.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]

        return keyframes

    def create_main_animation(
        self,
        animation_type: AnimationType,
        duration_frames: int,
        intensity: float = 1.0
    ) -> List[AnimationKeyframe]:
        """
        Create main loop animation keyframes.

        Args:
            animation_type: Type of animation
            duration_frames: Duration in frames
            intensity: Animation intensity multiplier

        Returns:
            List of keyframes
        """
        keyframes = []

        if animation_type == AnimationType.FLOAT:
            # Gentle floating motion
            float_amount = 20 * intensity
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(0.25, (0, -float_amount), 1.0, 0.0, 1.0),
                AnimationKeyframe(0.5, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(0.75, (0, float_amount), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.PULSE:
            # Pulsing scale effect
            pulse_scale = 0.05 * intensity
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(0.5, (0, 0), 1.0 + pulse_scale, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.ROTATE:
            # Full rotation
            rotation = 360 * intensity
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, rotation, 1.0),
            ]
        elif animation_type == AnimationType.SWING:
            # Gentle swinging motion
            swing_angle = 15 * intensity
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(0.25, (0, 0), 1.0, swing_angle, 1.0),
                AnimationKeyframe(0.5, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(0.75, (0, 0), 1.0, -swing_angle, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.KEN_BURNS:
            # Slow zoom with pan
            keyframes = [
                AnimationKeyframe(0.0, (-50 * intensity, -30 * intensity), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (50 * intensity, 30 * intensity), 1.15, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.PAN_LEFT:
            pan_amount = 100 * intensity
            keyframes = [
                AnimationKeyframe(0.0, (pan_amount, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (-pan_amount, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.PAN_RIGHT:
            pan_amount = 100 * intensity
            keyframes = [
                AnimationKeyframe(0.0, (-pan_amount, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (pan_amount, 0), 1.0, 0.0, 1.0),
            ]

        return keyframes

    def create_exit_animation(
        self,
        animation_type: AnimationType,
        duration_frames: int,
        easing: EasingFunction = EasingFunction.EASE_IN
    ) -> List[AnimationKeyframe]:
        """
        Create exit animation keyframes.

        Args:
            animation_type: Type of exit animation
            duration_frames: Duration in frames
            easing: Easing function

        Returns:
            List of keyframes
        """
        keyframes = []
        width, height = self.frame_size

        if animation_type == AnimationType.SLIDE_IN_LEFT:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (width, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.SLIDE_IN_RIGHT:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (-width, 0), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.SLIDE_IN_TOP:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, height), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.SLIDE_IN_BOTTOM:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, -height), 1.0, 0.0, 1.0),
            ]
        elif animation_type == AnimationType.FADE_IN:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 1.0, 0.0, 0.0),
            ]
        elif animation_type == AnimationType.ZOOM_IN:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 2.0, 0.0, 0.0),
            ]
        elif animation_type == AnimationType.ZOOM_OUT:
            keyframes = [
                AnimationKeyframe(0.0, (0, 0), 1.0, 0.0, 1.0),
                AnimationKeyframe(1.0, (0, 0), 0.0, 0.0, 0.0),
            ]

        return keyframes

    def apply_transform(
        self,
        image: Image.Image,
        keyframe: AnimationKeyframe,
        center_position: Tuple[int, int]
    ) -> Tuple[Image.Image, Tuple[int, int]]:
        """
        Apply transformation from keyframe to image.

        Args:
            image: Source image
            keyframe: Animation keyframe with transform properties
            center_position: Center position for the image in the frame

        Returns:
            Tuple of (transformed image, new position)
        """
        # Apply scale
        if keyframe.scale != 1.0 and keyframe.scale > 0:
            new_width = int(image.width * keyframe.scale)
            new_height = int(image.height * keyframe.scale)
            if new_width > 0 and new_height > 0:
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Apply rotation
        if keyframe.rotation != 0:
            image = image.rotate(
                -keyframe.rotation,
                resample=Image.Resampling.BICUBIC,
                expand=True
            )

        # Apply opacity
        if keyframe.opacity < 1.0:
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            alpha = image.split()[3]
            alpha = alpha.point(lambda p: int(p * keyframe.opacity))
            image.putalpha(alpha)

        # Calculate new position with offset
        new_x = int(center_position[0] + keyframe.position[0] - image.width // 2)
        new_y = int(center_position[1] + keyframe.position[1] - image.height // 2)

        return image, (new_x, new_y)

    def generate_animation_sequence(
        self,
        product_image: Image.Image,
        background: Image.Image,
        entrance_type: AnimationType,
        main_type: AnimationType,
        exit_type: AnimationType,
        total_frames: int,
        entrance_duration: float = 0.15,
        exit_duration: float = 0.15,
        entrance_easing: EasingFunction = EasingFunction.EASE_OUT,
        main_easing: EasingFunction = EasingFunction.EASE_IN_OUT,
        exit_easing: EasingFunction = EasingFunction.EASE_IN,
        product_position: Optional[Tuple[int, int]] = None
    ) -> List[Image.Image]:
        """
        Generate complete animation sequence.

        Args:
            product_image: Product image with transparency
            background: Background image
            entrance_type: Entrance animation type
            main_type: Main animation type
            exit_type: Exit animation type
            total_frames: Total number of frames
            entrance_duration: Entrance animation duration (0.0 to 1.0)
            exit_duration: Exit animation duration (0.0 to 1.0)
            entrance_easing: Easing for entrance
            main_easing: Easing for main animation
            exit_easing: Easing for exit
            product_position: Optional custom product position

        Returns:
            List of animation frames
        """
        frames = []

        # Calculate frame ranges
        entrance_frames = int(total_frames * entrance_duration)
        exit_frames = int(total_frames * exit_duration)
        main_frames = total_frames - entrance_frames - exit_frames

        # Create keyframes for each phase
        entrance_keyframes = self.create_entrance_animation(
            entrance_type, entrance_frames, entrance_easing
        )
        main_keyframes = self.create_main_animation(
            main_type, main_frames
        )
        exit_keyframes = self.create_exit_animation(
            exit_type, exit_frames, exit_easing
        )

        # Default product position (center)
        if product_position is None:
            product_position = (self.frame_size[0] // 2, self.frame_size[1] // 2)

        # Generate entrance frames
        for i in range(entrance_frames):
            t = i / max(entrance_frames - 1, 1)
            keyframe = self.interpolate_keyframes(entrance_keyframes, t, entrance_easing)
            transformed, pos = self.apply_transform(
                product_image.copy(), keyframe, product_position
            )

            frame = background.copy()
            if transformed.mode == 'RGBA':
                frame.paste(transformed, pos, transformed)
            else:
                frame.paste(transformed, pos)
            frames.append(frame)

        # Generate main animation frames
        for i in range(main_frames):
            t = i / max(main_frames - 1, 1)
            keyframe = self.interpolate_keyframes(main_keyframes, t, main_easing)
            transformed, pos = self.apply_transform(
                product_image.copy(), keyframe, product_position
            )

            frame = background.copy()
            if transformed.mode == 'RGBA':
                frame.paste(transformed, pos, transformed)
            else:
                frame.paste(transformed, pos)
            frames.append(frame)

        # Generate exit frames
        for i in range(exit_frames):
            t = i / max(exit_frames - 1, 1)
            keyframe = self.interpolate_keyframes(exit_keyframes, t, exit_easing)
            transformed, pos = self.apply_transform(
                product_image.copy(), keyframe, product_position
            )

            frame = background.copy()
            if transformed.mode == 'RGBA':
                frame.paste(transformed, pos, transformed)
            else:
                frame.paste(transformed, pos)
            frames.append(frame)

        return frames
