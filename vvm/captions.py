"""Модуль для наложения текстовых подписей на видео."""
from typing import List, Tuple
from moviepy.editor import TextClip, CompositeVideoClip, VideoClip

# Тип для подписи: (время начала, время окончания, текст)
Caption = Tuple[float, float, str]


class CaptionOverlay:
    """
    Наложение текстовых блоков (субтитров/подписей) на видео.

    Создаёт текстовые подписи с настраиваемым шрифтом, цветом
    и обводкой, которые отображаются в указанное время.
    """

    def __init__(
        self,
        fontsize: int = 48,
        color: str = "white",
        stroke_color: str = "black",
        stroke_width: int = 2
    ) -> None:
        """
        Инициализация наложения подписей.

        Args:
            fontsize: Размер шрифта в пикселях.
            color: Цвет текста.
            stroke_color: Цвет обводки текста.
            stroke_width: Толщина обводки в пикселях.
        """
        self.fontsize = fontsize
        self.color = color
        self.stroke_color = stroke_color
        self.stroke_width = stroke_width

    def apply(self, video: VideoClip, captions: List[Caption]) -> VideoClip:
        """
        Применяет список подписей к видео.

        Args:
            video: Исходное видео.
            captions: Список подписей в формате
                     [(время_начала, время_окончания, "текст"), ...].

        Returns:
            Видео с наложенными подписями.
        """
        layers = []

        # Создаём текстовые клипы для каждой подписи
        for start, end, text in captions:
            duration = end - start
            txt = (
                TextClip(
                    text,
                    fontsize=self.fontsize,
                    color=self.color,
                    stroke_color=self.stroke_color,
                    stroke_width=self.stroke_width,
                    method="caption",
                    align="center",
                    size=(video.w - 100, None),
                )
                .set_start(start)
                .set_duration(duration)
                .set_position(("center", "bottom"))
            )
            layers.append(txt)

        # Накладываем все подписи на видео
        return CompositeVideoClip([video, *layers])
