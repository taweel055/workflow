"""
Product Video Generator - A professional promotional video generation toolkit.
"""

__version__ = "1.0.0"
__author__ = "Product Video Generator"

from .image_processor import ImageProcessor
from .background_remover import BackgroundRemover
from .animation_engine import AnimationEngine
from .video_generator import VideoGenerator
from .effects import EffectsEngine

__all__ = [
    "ImageProcessor",
    "BackgroundRemover",
    "AnimationEngine",
    "VideoGenerator",
    "EffectsEngine",
]
