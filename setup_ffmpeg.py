#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для настройки FFmpeg через imageio-ffmpeg.
Запустите этот скрипт после установки зависимостей.
"""

import sys
from pathlib import Path


def setup_ffmpeg():
    """Проверяет и настраивает FFmpeg через imageio-ffmpeg."""
    print("Проверка FFmpeg...")
    
    try:
        import imageio_ffmpeg
        
        # Получаем путь к FFmpeg
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        
        if ffmpeg_path and Path(ffmpeg_path).exists():
            print(f"[OK] FFmpeg найден: {ffmpeg_path}")
            print("[OK] FFmpeg готов к использованию!")
            return True
        else:
            print("[INFO] FFmpeg не найден, загружаем...")
            # imageio-ffmpeg автоматически загрузит FFmpeg при первом использовании
            # Просто импортируем и используем
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            if ffmpeg_path:
                print(f"[OK] FFmpeg загружен: {ffmpeg_path}")
                return True
            
    except ImportError:
        print("[ERROR] Ошибка: imageio-ffmpeg не установлен")
        print("  Установите зависимости: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"[ERROR] Ошибка при настройке FFmpeg: {e}")
        return False
    
    print("[ERROR] Не удалось настроить FFmpeg")
    return False


def test_moviepy():
    """Проверяет, что MoviePy может использовать FFmpeg."""
    print("\nПроверка MoviePy...")
    
    try:
        from moviepy.editor import VideoFileClip
        print("[OK] MoviePy импортирован успешно")
        
        # Проверяем, что FFmpeg доступен через MoviePy
        import imageio_ffmpeg
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        
        if ffmpeg_path:
            print(f"[OK] MoviePy может использовать FFmpeg: {ffmpeg_path}")
            return True
        else:
            print("[WARNING] FFmpeg не найден для MoviePy")
            return False
            
    except ImportError as e:
        print(f"[ERROR] Ошибка импорта MoviePy: {e}")
        print("  Установите зависимости: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"[ERROR] Ошибка при проверке MoviePy: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("Настройка FFmpeg для Vertical Video Maker")
    print("=" * 50)
    print()
    
    ffmpeg_ok = setup_ffmpeg()
    moviepy_ok = test_moviepy()
    
    print()
    print("=" * 50)
    if ffmpeg_ok and moviepy_ok:
        print("[OK] Все готово! FFmpeg настроен и работает.")
        sys.exit(0)
    else:
        print("[ERROR] Настройка не завершена. Проверьте ошибки выше.")
        print("\nСначала установите зависимости:")
        print("  pip install -r requirements.txt")
        sys.exit(1)

