"""
Background removal functionality using rembg.
"""

import numpy as np
from PIL import Image
from typing import Optional, Union
from pathlib import Path
import io


class BackgroundRemover:
    """Handles background removal from product images."""

    def __init__(self, model_name: str = "u2net"):
        """
        Initialize the background remover.

        Args:
            model_name: Model to use for background removal.
                       Options: "u2net", "u2netp", "u2net_human_seg", "silueta"
        """
        self.model_name = model_name
        self._session = None

    def _get_session(self):
        """Lazy load the rembg session."""
        if self._session is None:
            try:
                from rembg import new_session
                self._session = new_session(self.model_name)
            except ImportError:
                raise ImportError(
                    "rembg is required for background removal. "
                    "Install it with: pip install rembg"
                )
        return self._session

    def remove_background(
        self,
        image: Union[Image.Image, str, Path],
        alpha_matting: bool = False,
        alpha_matting_foreground_threshold: int = 240,
        alpha_matting_background_threshold: int = 10,
        alpha_matting_erode_size: int = 10
    ) -> Image.Image:
        """
        Remove background from an image.

        Args:
            image: PIL Image or path to image file
            alpha_matting: Whether to use alpha matting for better edges
            alpha_matting_foreground_threshold: Foreground threshold for alpha matting
            alpha_matting_background_threshold: Background threshold for alpha matting
            alpha_matting_erode_size: Erode size for alpha matting

        Returns:
            PIL Image with transparent background
        """
        try:
            from rembg import remove
        except ImportError:
            raise ImportError(
                "rembg is required for background removal. "
                "Install it with: pip install rembg"
            )

        # Load image if path provided
        if isinstance(image, (str, Path)):
            image = Image.open(image)

        # Ensure image is in correct mode
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        # Remove background
        session = self._get_session()
        result = remove(
            image,
            session=session,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold,
            alpha_matting_erode_size=alpha_matting_erode_size
        )

        return result

    def has_transparency(self, image: Image.Image) -> bool:
        """
        Check if an image already has transparency.

        Args:
            image: PIL Image to check

        Returns:
            True if image has meaningful transparency
        """
        if image.mode != 'RGBA':
            return False

        # Get alpha channel
        alpha = np.array(image.split()[3])

        # Check if there are transparent pixels (not just fully opaque)
        transparent_pixels = np.sum(alpha < 255)
        total_pixels = alpha.size

        # If more than 1% of pixels are transparent, consider it has transparency
        return (transparent_pixels / total_pixels) > 0.01

    def process_product_image(
        self,
        image: Union[Image.Image, str, Path],
        force_remove_bg: bool = False,
        alpha_matting: bool = True
    ) -> Image.Image:
        """
        Process a product image, removing background if needed.

        Args:
            image: PIL Image or path to image file
            force_remove_bg: Force background removal even if image has transparency
            alpha_matting: Use alpha matting for better edge quality

        Returns:
            Processed PIL Image with transparent background
        """
        # Load image if path provided
        if isinstance(image, (str, Path)):
            image = Image.open(image)

        # Ensure RGBA mode
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        # Check if background removal is needed
        if not force_remove_bg and self.has_transparency(image):
            return image

        # Remove background
        return self.remove_background(image, alpha_matting=alpha_matting)

    def refine_edges(
        self,
        image: Image.Image,
        feather_radius: int = 2,
        edge_threshold: int = 128
    ) -> Image.Image:
        """
        Refine edges of a transparent image.

        Args:
            image: PIL Image with transparency
            feather_radius: Radius for edge feathering
            edge_threshold: Threshold for edge detection

        Returns:
            Image with refined edges
        """
        from PIL import ImageFilter

        if image.mode != 'RGBA':
            return image

        # Get alpha channel
        r, g, b, a = image.split()

        # Apply slight blur to alpha for smoother edges
        if feather_radius > 0:
            a = a.filter(ImageFilter.GaussianBlur(feather_radius))

        # Recombine
        result = Image.merge('RGBA', (r, g, b, a))
        return result

    def crop_to_content(
        self,
        image: Image.Image,
        padding: int = 0
    ) -> Image.Image:
        """
        Crop image to its non-transparent content.

        Args:
            image: PIL Image with transparency
            padding: Padding to add around content

        Returns:
            Cropped image
        """
        if image.mode != 'RGBA':
            return image

        # Get bounding box of non-transparent pixels
        bbox = image.getbbox()

        if bbox is None:
            return image

        # Add padding
        left = max(0, bbox[0] - padding)
        top = max(0, bbox[1] - padding)
        right = min(image.width, bbox[2] + padding)
        bottom = min(image.height, bbox[3] + padding)

        return image.crop((left, top, right, bottom))
