"""Модуль с настройками генерации вертикального видео."""
from dataclasses import dataclass
from typing import Tuple

from .constants import (
    VIDEO_WIDTH,
    VIDEO_HEIGHT,
    DEFAULT_FPS,
    DEFAULT_IMAGE_DURATION,
    COLOR_BLACK,
)


@dataclass
class VerticalVideoSettings:
    """
    Настройки генерации вертикального видео.

    Содержит все параметры для создания вертикального видео:
    размер, FPS, длительность кадров, фон, переходы, аудио и т.д.
    """

    # Размер и параметры видео
    size: Tuple[int, int] = (VIDEO_WIDTH, VIDEO_HEIGHT)
    """Размер видео в пикселях (ширина, высота)."""
    fps: int = DEFAULT_FPS
    """Частота кадров в секунду."""
    image_duration: float = DEFAULT_IMAGE_DURATION
    """Длительность отображения каждого изображения в секундах."""

    # Фон
    background_color: Tuple[int, int, int] = COLOR_BLACK
    """Цвет фона в формате RGB."""
    background_mode: str = "solid"
    """Режим фона: 'solid' (сплошной) или 'blur' (размытие, на будущее)."""

    # Переходы между слайдами
    enable_transitions: bool = True
    """Включить плавные переходы между слайдами."""
    transition_duration: float = 0.4
    """Длительность перехода в секундах (crossfade между слайдами)."""

    # Аудио
    crop_audio: bool = False
    """Обрезать аудио по длине видео, если оно длиннее."""
    loop_audio: bool = False
    """Зацикливать аудио, если оно короче видео (на будущее)."""

    # TTS (Text-to-Speech)
    enable_tts: bool = False
    """Включена ли генерация речи из текста."""
