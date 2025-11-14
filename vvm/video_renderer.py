"""Модуль для рендеринга видео из кадров."""
from pathlib import Path
from typing import List

from moviepy.editor import ImageClip, concatenate_videoclips, VideoClip

from .settings import VerticalVideoSettings


class VideoRenderer:
    """
    Создаёт видеоряд из кадров с плавными переходами.

    Объединяет изображения в слайдшоу с возможностью добавления
    плавных переходов между слайдами.
    """

    def __init__(self, settings: VerticalVideoSettings) -> None:
        """
        Инициализация рендерера.

        Args:
            settings: Настройки генерации видео.
        """
        self.settings = settings

    def build_slideshow(self, frame_files: List[Path]) -> VideoClip:
        """
        Создаёт видеоряд из списка кадров.

        Args:
            frame_files: Список путей к файлам кадров.

        Returns:
            Готовый видеоклип.
        """
        # Создаём клипы из кадров
        clips = [
            ImageClip(str(frame)).set_duration(
                self.settings.image_duration
            )
            for frame in frame_files
        ]

        # Добавляем плавные переходы, если включены
        if (self.settings.enable_transitions and
                self.settings.transition_duration > 0):
            transition_duration = self.settings.transition_duration

            # Применяем crossfade к каждому клипу (кроме первого)
            for i in range(1, len(clips)):
                clips[i] = clips[i].crossfadein(transition_duration)

            # Объединяем клипы с учётом перекрытия
            video = concatenate_videoclips(
                clips,
                method="compose",
                padding=-transition_duration,
            )
        else:
            # Объединяем без переходов
            video = concatenate_videoclips(clips, method="compose")

        return video.set_fps(self.settings.fps)
