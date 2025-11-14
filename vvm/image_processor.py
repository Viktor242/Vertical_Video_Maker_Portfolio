"""Модуль для обработки изображений."""
from pathlib import Path
from typing import List

from PIL import Image

from .settings import VerticalVideoSettings
from .constants import SUPPORTED_IMAGE_EXTENSIONS


class ImageLoader:
    """Загружает список путей к изображениям из папки."""

    def load_from_dir(self, directory: Path) -> List[Path]:
        """
        Загружает список путей к изображениям из указанной директории.

        Args:
            directory: Путь к директории с изображениями.

        Returns:
            Отсортированный список путей к изображениям.

        Raises:
            FileNotFoundError: Если директория не существует.
            ValueError: Если в директории нет поддерживаемых изображений.
        """
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        images = sorted(
            p for p in directory.iterdir()
            if p.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
        )

        if not images:
            raise ValueError(f"No images found in directory: {directory}")

        return images


class ImageAdapter:
    """
    Приводит изображения к вертикальному формату.
    Масштабирование с сохранением пропорций + фон.
    """

    def __init__(self, settings: VerticalVideoSettings) -> None:
        self.settings = settings

    def make_vertical_frame(self, image_path: Path) -> Image.Image:
        """
        Преобразует изображение в вертикальный формат 1080x1920.

        Масштабирует изображение с сохранением пропорций и размещает
        его на фоне указанного цвета по центру.

        Args:
            image_path: Путь к исходному изображению.

        Returns:
            Изображение в формате 1080x1920 с фоном.
        """
        img = Image.open(image_path).convert("RGB")

        target_w, target_h = self.settings.size
        bg = Image.new(
            "RGB", (target_w, target_h), self.settings.background_color
        )

        # Вычисляем соотношение сторон
        img_ratio = img.width / img.height
        target_ratio = target_w / target_h

        # Масштабируем с сохранением пропорций
        if img_ratio > target_ratio:
            # Изображение шире целевого формата
            new_w = target_w
            new_h = int(new_w / img_ratio)
        else:
            # Изображение выше целевого формата
            new_h = target_h
            new_w = int(new_h * img_ratio)

        # Изменяем размер с высоким качеством
        resized = img.resize((new_w, new_h), Image.LANCZOS)

        # Центрируем изображение на фоне
        x = (target_w - new_w) // 2
        y = (target_h - new_h) // 2
        bg.paste(resized, (x, y))

        return bg
