"""
Image processing utilities for product video generation.
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from pathlib import Path
from typing import Tuple, Optional, Union, List
import cv2


class ImageProcessor:
    """Handles all image processing operations for the video generator."""

    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff'}

    def __init__(self):
        pass

    @staticmethod
    def load_image(image_path: Union[str, Path]) -> Image.Image:
        """
        Load an image from file path.

        Args:
            image_path: Path to the image file

        Returns:
            PIL Image object

        Raises:
            FileNotFoundError: If image file doesn't exist
            ValueError: If image format is not supported
        """
        path = Path(image_path)

        if not path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        if path.suffix.lower() not in ImageProcessor.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported image format: {path.suffix}. "
                f"Supported formats: {ImageProcessor.SUPPORTED_FORMATS}"
            )

        img = Image.open(path)
        # Convert to RGBA for consistent processing
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        return img

    @staticmethod
    def resize_image(
        image: Image.Image,
        target_size: Tuple[int, int],
        maintain_aspect: bool = True,
        fill_color: Tuple[int, int, int, int] = (0, 0, 0, 0)
    ) -> Image.Image:
        """
        Resize image to target size.

        Args:
            image: PIL Image to resize
            target_size: Target (width, height)
            maintain_aspect: Whether to maintain aspect ratio
            fill_color: Background color for padding (RGBA)

        Returns:
            Resized PIL Image
        """
        if not maintain_aspect:
            return image.resize(target_size, Image.Resampling.LANCZOS)

        # Calculate scaling factor
        img_ratio = image.width / image.height
        target_ratio = target_size[0] / target_size[1]

        if img_ratio > target_ratio:
            # Image is wider than target
            new_width = target_size[0]
            new_height = int(new_width / img_ratio)
        else:
            # Image is taller than target
            new_height = target_size[1]
            new_width = int(new_height * img_ratio)

        # Resize the image
        resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Create new image with target size and center the resized image
        result = Image.new('RGBA', target_size, fill_color)
        paste_x = (target_size[0] - new_width) // 2
        paste_y = (target_size[1] - new_height) // 2
        result.paste(resized, (paste_x, paste_y), resized)

        return result

    @staticmethod
    def fit_product_to_frame(
        product: Image.Image,
        frame_size: Tuple[int, int],
        padding_percent: float = 0.1,
        position: str = "center"
    ) -> Tuple[Image.Image, Tuple[int, int]]:
        """
        Fit a product image within a frame with padding.

        Args:
            product: Product image (RGBA)
            frame_size: Target frame size (width, height)
            padding_percent: Percentage of frame to use as padding
            position: Position of product ("center", "bottom", "top")

        Returns:
            Tuple of (resized product image, position offset)
        """
        # Calculate available area after padding
        padding_x = int(frame_size[0] * padding_percent)
        padding_y = int(frame_size[1] * padding_percent)
        available_width = frame_size[0] - (2 * padding_x)
        available_height = frame_size[1] - (2 * padding_y)

        # Calculate scaling factor
        scale_x = available_width / product.width
        scale_y = available_height / product.height
        scale = min(scale_x, scale_y)

        # Resize product
        new_width = int(product.width * scale)
        new_height = int(product.height * scale)
        resized = product.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Calculate position
        if position == "center":
            offset_x = (frame_size[0] - new_width) // 2
            offset_y = (frame_size[1] - new_height) // 2
        elif position == "bottom":
            offset_x = (frame_size[0] - new_width) // 2
            offset_y = frame_size[1] - new_height - padding_y
        elif position == "top":
            offset_x = (frame_size[0] - new_width) // 2
            offset_y = padding_y
        else:
            offset_x = (frame_size[0] - new_width) // 2
            offset_y = (frame_size[1] - new_height) // 2

        return resized, (offset_x, offset_y)

    @staticmethod
    def create_gradient_background(
        size: Tuple[int, int],
        color1: Tuple[int, int, int],
        color2: Tuple[int, int, int],
        direction: str = "vertical"
    ) -> Image.Image:
        """
        Create a gradient background.

        Args:
            size: Image size (width, height)
            color1: Start color (RGB)
            color2: End color (RGB)
            direction: Gradient direction ("vertical", "horizontal", "diagonal", "radial")

        Returns:
            PIL Image with gradient
        """
        width, height = size
        img = Image.new('RGBA', size)
        pixels = img.load()

        if direction == "vertical":
            for y in range(height):
                ratio = y / height
                r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                for x in range(width):
                    pixels[x, y] = (r, g, b, 255)

        elif direction == "horizontal":
            for x in range(width):
                ratio = x / width
                r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                for y in range(height):
                    pixels[x, y] = (r, g, b, 255)

        elif direction == "diagonal":
            for y in range(height):
                for x in range(width):
                    ratio = (x + y) / (width + height)
                    r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                    g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                    b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                    pixels[x, y] = (r, g, b, 255)

        elif direction == "radial":
            center_x, center_y = width // 2, height // 2
            max_dist = np.sqrt(center_x**2 + center_y**2)
            for y in range(height):
                for x in range(width):
                    dist = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                    ratio = min(dist / max_dist, 1.0)
                    r = int(color1[0] + (color2[0] - color1[0]) * ratio)
                    g = int(color1[1] + (color2[1] - color1[1]) * ratio)
                    b = int(color1[2] + (color2[2] - color1[2]) * ratio)
                    pixels[x, y] = (r, g, b, 255)

        return img

    @staticmethod
    def create_solid_background(
        size: Tuple[int, int],
        color: Tuple[int, int, int, int] = (255, 255, 255, 255)
    ) -> Image.Image:
        """Create a solid color background."""
        return Image.new('RGBA', size, color)

    @staticmethod
    def composite_images(
        background: Image.Image,
        foreground: Image.Image,
        position: Tuple[int, int] = (0, 0),
        opacity: float = 1.0
    ) -> Image.Image:
        """
        Composite foreground onto background.

        Args:
            background: Background image
            foreground: Foreground image (with alpha channel)
            position: Position to place foreground (x, y)
            opacity: Opacity of foreground (0.0 to 1.0)

        Returns:
            Composited image
        """
        result = background.copy()

        if opacity < 1.0:
            # Adjust alpha channel based on opacity
            foreground = foreground.copy()
            alpha = foreground.split()[3]
            alpha = alpha.point(lambda p: int(p * opacity))
            foreground.putalpha(alpha)

        result.paste(foreground, position, foreground)
        return result

    @staticmethod
    def pil_to_cv2(image: Image.Image) -> np.ndarray:
        """Convert PIL Image to OpenCV format (BGR)."""
        # Convert RGBA to RGB first if needed
        if image.mode == 'RGBA':
            # Create a white background
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')

        # Convert to numpy array and BGR
        cv_image = np.array(image)
        cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGB2BGR)
        return cv_image

    @staticmethod
    def pil_to_cv2_rgba(image: Image.Image) -> np.ndarray:
        """Convert PIL Image to OpenCV format preserving alpha (BGRA)."""
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        cv_image = np.array(image)
        cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGBA2BGRA)
        return cv_image

    @staticmethod
    def cv2_to_pil(cv_image: np.ndarray) -> Image.Image:
        """Convert OpenCV image (BGR) to PIL Image."""
        if len(cv_image.shape) == 3 and cv_image.shape[2] == 4:
            # BGRA to RGBA
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGRA2RGBA)
            return Image.fromarray(cv_image)
        else:
            # BGR to RGB
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            return Image.fromarray(cv_image)

    @staticmethod
    def enhance_image(
        image: Image.Image,
        brightness: float = 1.0,
        contrast: float = 1.0,
        saturation: float = 1.0,
        sharpness: float = 1.0
    ) -> Image.Image:
        """
        Enhance image properties.

        Args:
            image: Input image
            brightness: Brightness factor (1.0 = original)
            contrast: Contrast factor (1.0 = original)
            saturation: Color saturation factor (1.0 = original)
            sharpness: Sharpness factor (1.0 = original)

        Returns:
            Enhanced image
        """
        result = image.copy()

        if brightness != 1.0:
            enhancer = ImageEnhance.Brightness(result)
            result = enhancer.enhance(brightness)

        if contrast != 1.0:
            enhancer = ImageEnhance.Contrast(result)
            result = enhancer.enhance(contrast)

        if saturation != 1.0:
            enhancer = ImageEnhance.Color(result)
            result = enhancer.enhance(saturation)

        if sharpness != 1.0:
            enhancer = ImageEnhance.Sharpness(result)
            result = enhancer.enhance(sharpness)

        return result

    @staticmethod
    def add_shadow(
        image: Image.Image,
        offset: Tuple[int, int] = (10, 10),
        blur_radius: int = 15,
        shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 128)
    ) -> Image.Image:
        """
        Add a drop shadow to an image.

        Args:
            image: Input image with transparency
            offset: Shadow offset (x, y)
            blur_radius: Shadow blur radius
            shadow_color: Shadow color (RGBA)

        Returns:
            Image with shadow
        """
        # Create shadow layer
        shadow = Image.new('RGBA', image.size, (0, 0, 0, 0))

        # Get alpha channel from original image
        if image.mode == 'RGBA':
            alpha = image.split()[3]
        else:
            alpha = Image.new('L', image.size, 255)

        # Create shadow from alpha
        shadow_alpha = alpha.copy()
        shadow_img = Image.new('RGBA', image.size, shadow_color[:3] + (0,))
        shadow_img.putalpha(shadow_alpha)

        # Apply blur to shadow
        shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(blur_radius))

        # Adjust shadow opacity
        shadow_data = shadow_img.split()
        shadow_alpha_adjusted = shadow_data[3].point(
            lambda p: int(p * (shadow_color[3] / 255))
        )
        shadow_img.putalpha(shadow_alpha_adjusted)

        # Create result with extra space for shadow
        result_width = image.width + abs(offset[0]) + blur_radius * 2
        result_height = image.height + abs(offset[1]) + blur_radius * 2
        result = Image.new('RGBA', (result_width, result_height), (0, 0, 0, 0))

        # Calculate positions
        shadow_x = blur_radius + max(0, offset[0])
        shadow_y = blur_radius + max(0, offset[1])
        image_x = blur_radius + max(0, -offset[0])
        image_y = blur_radius + max(0, -offset[1])

        # Paste shadow and image
        result.paste(shadow_img, (shadow_x, shadow_y), shadow_img)
        result.paste(image, (image_x, image_y), image)

        return result
