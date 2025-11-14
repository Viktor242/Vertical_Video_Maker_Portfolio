"""Модуль для обработки аудио и генерации TTS."""
from pathlib import Path
from typing import Optional

from moviepy.editor import AudioFileClip

from .settings import VerticalVideoSettings
from .constants import SUPPORTED_AUDIO_EXTENSIONS


class AudioProcessor:
    """
    Обработка аудио и генерация речи из текста (TTS).

    Поддерживает загрузку аудиофайлов и генерацию MP3 из текста
    с помощью Google Text-to-Speech (gTTS).
    """

    def __init__(self, settings: VerticalVideoSettings) -> None:
        """
        Инициализация процессора аудио.

        Args:
            settings: Настройки генерации видео.
        """
        self.settings = settings

    def load_audio(self, path: Path) -> AudioFileClip:
        """
        Загружает аудиофайл.

        Args:
            path: Путь к аудиофайлу.

        Returns:
            Аудио клип MoviePy.

        Raises:
            ValueError: Если формат файла не поддерживается.
        """
        if path.suffix.lower() not in SUPPORTED_AUDIO_EXTENSIONS:
            raise ValueError(f"Unsupported audio format: {path.suffix}")
        return AudioFileClip(str(path))

    def fit_to_duration(
        self, audio: AudioFileClip, target_duration: float
    ) -> AudioFileClip:
        """
        Подгоняет длительность аудио под целевую длительность.

        Если аудио длиннее целевой длительности и включена обрезка,
        обрезает аудио до нужной длины.

        Args:
            audio: Аудио клип.
            target_duration: Целевая длительность в секундах.

        Returns:
            Аудио клип с нужной длительностью.
        """
        if self.settings.crop_audio and audio.duration > target_duration:
            audio = audio.subclip(0, target_duration)
        # loop_audio на будущее
        return audio

    def generate_mp3_from_text(self, text: str, output_path: Path) -> Path:
        """
        Генерирует MP3 файл из текста с помощью Google TTS.

        Args:
            text: Текст для озвучки.
            output_path: Путь для сохранения MP3 файла.

        Returns:
            Путь к созданному MP3 файлу.
        """
        from gtts import gTTS

        tts = gTTS(text=text, lang="ru")
        tts.save(str(output_path))
        return output_path

    def get_audio_clip(
        self,
        audio_path: Optional[Path] = None,
        tts_text: Optional[str] = None,
        tts_output_path: Optional[Path] = None,
    ) -> AudioFileClip:
        """
        Логика:
        - если есть audio_path → используем его;
        - иначе, если есть tts_text → генерируем mp3 и используем его.
        """
        if audio_path:
            clip = self.load_audio(audio_path)
        elif tts_text and tts_output_path:
            mp3_path = self.generate_mp3_from_text(tts_text, tts_output_path)
            clip = self.load_audio(mp3_path)
        else:
            raise ValueError("No audio source provided")

        return clip
