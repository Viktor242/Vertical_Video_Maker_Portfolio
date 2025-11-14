"""Модуль для генерации вертикальных видео из изображений."""
from pathlib import Path
from typing import Optional, List, Tuple
import tempfile
import shutil
import os
import subprocess
import time

from moviepy.editor import AudioFileClip
import imageio_ffmpeg

from .captions import CaptionOverlay
from .settings import VerticalVideoSettings
from .image_processor import ImageLoader, ImageAdapter
from .audio_processor import AudioProcessor
from .video_renderer import VideoRenderer


class VerticalVideoProject:
    """
    Основной класс для генерации вертикальных видео.
    
    Объединяет все компоненты: загрузку изображений, обработку аудио,
    рендеринг видео и наложение подписей.
    """

    def __init__(self, settings: Optional[VerticalVideoSettings] = None) -> None:
        """
        Инициализация проекта.
        
        Args:
            settings: Настройки генерации видео. Если не указаны,
                     используются настройки по умолчанию.
        """
        self.settings = settings or VerticalVideoSettings()

        self.image_loader = ImageLoader()
        self.image_adapter = ImageAdapter(self.settings)
        self.audio_processor = AudioProcessor(self.settings)
        self.video_renderer = VideoRenderer(self.settings)

        # Наложение текста (подписей) на видео
        self.caption_overlay = CaptionOverlay(
            fontsize=48,
            color="white",
            stroke_color="black",
            stroke_width=3,
        )

        # Список временных аудио файлов для очистки
        self._temp_audio_files: List[str] = []

    def generate(
        self,
        images_dir: str,
        output_path: str,
        audio_path: Optional[str] = None,
        tts_text: Optional[str] = None,
        captions: Optional[List[Tuple[float, float, str]]] = None,
    ) -> str:
        """
        Генерирует вертикальное видео.
        :param images_dir: папка с изображениями
        :param output_path: путь к итоговому .mp4
        :param audio_path: путь к mp3/wav (если есть)
        :param tts_text: текст для TTS (если аудиофайла нет)
        :param captions: список (start, end, text) для подписей
        :return: строка с путём к готовому файлу
        """
        images_dir_path = Path(images_dir)
        output_file_path = Path(output_path)

        image_paths = self.image_loader.load_from_dir(images_dir_path)

        temp_dir = Path(tempfile.mkdtemp(prefix="vvm_frames_"))
        frame_files: List[Path] = []
        temp_audio_files_to_clean: List[str] = []  # Список временных аудио файлов для очистки

        try:
            # 1. Обработка изображений -> кадры 1080x1920
            for idx, img_path in enumerate(image_paths, start=1):
                frame = self.image_adapter.make_vertical_frame(img_path)
                frame_file = temp_dir / f"frame_{idx:03d}.jpg"
                frame.save(frame_file, "JPEG", quality=95)
                frame_files.append(frame_file)

            # 2. Видеоряд
            video = self.video_renderer.build_slideshow(frame_files)

            # 3. Текстовые подписи (если есть)
            if captions:
                video = self.caption_overlay.apply(video, captions)

            # 4. Аудио (файл или TTS) - опционально
            if audio_path or tts_text:
                audio_clip = self.audio_processor.get_audio_clip(
                    audio_path=Path(audio_path) if audio_path else None,
                    tts_text=tts_text,
                    tts_output_path=temp_dir / "tts_audio.mp3" if tts_text else None,
                )
                # Ускоряем TTS-аудио в 1.5 раза (без изменения высоты тона)
                if tts_text:
                    audio_clip = self._speedup_tts_audio(audio_clip)
                    # Добавляем файлы в список для очистки в конце
                    temp_audio_files_to_clean.extend(self._temp_audio_files)
                audio_clip = self.audio_processor.fit_to_duration(audio_clip, video.duration)
                video = video.set_audio(audio_clip)

            # 5. Экспорт
            video.write_videofile(
                str(output_file_path),
                codec="libx264",
                audio_codec="aac",
                threads=4,
                temp_audiofile=str(temp_dir / "temp-audio.m4a"),
                remove_temp=True,
            )

            return str(output_file_path)

        finally:
            # Удаляем временные файлы аудио
            time.sleep(0.2)  # Небольшая задержка перед удалением
            for temp_file in temp_audio_files_to_clean:
                try:
                    if os.path.exists(temp_file):
                        os.unlink(temp_file)
                except Exception:
                    pass  # Игнорируем ошибки при удалении

            # Удаляем временную директорию с кадрами
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _speedup_tts_audio(self, audio_clip: AudioFileClip) -> AudioFileClip:
        """
        Ускоряет TTS-аудио в 1.5 раза без изменения высоты тона.
        
        Использует FFmpeg напрямую для ускорения аудио с сохранением
        высоты тона (без писка).
        
        Args:
            audio_clip: Исходный аудио клип.
            
        Returns:
            Ускоренный аудио клип.
        """
        # Получаем путь к FFmpeg
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

        # Сохраняем аудио во временный файл
        temp_audio = tempfile.NamedTemporaryFile(
            suffix='.mp3', delete=False
        )
        temp_audio.close()  # Закрываем файл перед использованием
        audio_clip.write_audiofile(
            temp_audio.name, verbose=False, logger=None
        )

        # Небольшая задержка, чтобы убедиться, что файл записан
        time.sleep(0.1)

        # Создаём выходной файл
        temp_audio_fast = tempfile.NamedTemporaryFile(
            suffix='.mp3', delete=False
        )
        temp_audio_fast.close()  # Закрываем файл перед использованием

        # Используем FFmpeg для ускорения без изменения высоты тона
        # atempo=1.5 ускоряет в 1.5 раза без изменения высоты
        cmd = [
            ffmpeg_path,
            '-i', temp_audio.name,
            '-filter:a', 'atempo=1.5',
            '-y',  # перезаписать выходной файл
            temp_audio_fast.name
        ]

        subprocess.run(cmd, check=True, capture_output=True)

        # Небольшая задержка перед загрузкой файла
        time.sleep(0.1)

        # Загружаем обратно в MoviePy
        audio_clip = AudioFileClip(temp_audio_fast.name)

        # Сохраняем пути к временным файлам для очистки
        self._temp_audio_files = [temp_audio.name, temp_audio_fast.name]

        return audio_clip
