"""CLI-интерфейс для генерации вертикальных видео."""
import argparse

from .settings import VerticalVideoSettings
from .project import VerticalVideoProject
from .constants import COLOR_BLACK, COLOR_WHITE


def main() -> None:
    """
    Главная функция CLI-интерфейса.

    Парсит аргументы командной строки и запускает генерацию видео.
    """
    parser = argparse.ArgumentParser(
        description="Vertical Video Maker (CLI) — генератор вертикальных видео."
    )
    parser.add_argument("--images-dir", required=True, help="Папка с изображениями")
    parser.add_argument("--audio", help="Путь к аудио (MP3/WAV)")
    parser.add_argument("--tts-text", help="Текст для генерации озвучки (TTS)")
    parser.add_argument("--output", default="output.mp4", help="Имя выходного файла")

    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--duration", type=float, default=4.0)
    parser.add_argument("--bg", choices=["black", "white"], default="black")
    parser.add_argument("--no-transitions", action="store_true")

    args = parser.parse_args()

    if not args.audio and not args.tts_text:
        parser.error("Нужно указать либо --audio, либо --tts-text")

    bg = COLOR_BLACK if args.bg == "black" else COLOR_WHITE

    settings = VerticalVideoSettings(
        fps=args.fps,
        image_duration=args.duration,
        background_color=bg,
        enable_transitions=not args.no_transitions,
        enable_tts=bool(args.tts_text),
    )

    project = VerticalVideoProject(settings=settings)

    project.generate(
        images_dir=args.images_dir,
        output_path=args.output,
        audio_path=args.audio,
        tts_text=args.tts_text,
    )


if __name__ == "__main__":
    main()
