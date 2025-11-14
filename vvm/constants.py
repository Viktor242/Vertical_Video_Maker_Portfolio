"""Константы для генерации вертикального видео."""

# Размер видео (вертикальный формат для Stories/Reels/Shorts)
VIDEO_WIDTH: int = 1080
"""Ширина видео в пикселях."""
VIDEO_HEIGHT: int = 1920
"""Высота видео в пикселях."""
VIDEO_SIZE = (VIDEO_WIDTH, VIDEO_HEIGHT)
"""Кортеж с размером видео (ширина, высота)."""

# Видео-параметры по умолчанию
DEFAULT_FPS: int = 30
"""Частота кадров по умолчанию."""
DEFAULT_IMAGE_DURATION: float = 4.0
"""Длительность отображения изображения по умолчанию (в секундах)."""

# Цвета в формате RGB
COLOR_BLACK = (0, 0, 0)
"""Чёрный цвет в формате RGB."""
COLOR_WHITE = (255, 255, 255)
"""Белый цвет в формате RGB."""

# Поддерживаемые расширения файлов
SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
"""Множество поддерживаемых расширений изображений."""
SUPPORTED_AUDIO_EXTENSIONS = {".mp3", ".wav"}
"""Множество поддерживаемых расширений аудиофайлов."""

# Для валидации в Flask/CLI
ALLOWED_IMAGE_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS
"""Разрешённые расширения изображений для загрузки."""
ALLOWED_AUDIO_EXTENSIONS = SUPPORTED_AUDIO_EXTENSIONS
"""Разрешённые расширения аудио для загрузки."""
