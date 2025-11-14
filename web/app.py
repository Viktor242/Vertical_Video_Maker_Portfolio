import os
from uuid import uuid4
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_from_directory,
)

from vvm.settings import VerticalVideoSettings
from vvm.project import VerticalVideoProject
from vvm.constants import (
    COLOR_BLACK,
    COLOR_WHITE,
    ALLOWED_IMAGE_EXTENSIONS,
    ALLOWED_AUDIO_EXTENSIONS,
)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploaded"
IMAGES_DIR = UPLOAD_DIR / "images"
AUDIO_DIR = UPLOAD_DIR / "audio"
VIDEOS_DIR = UPLOAD_DIR / "videos"

for d in [IMAGES_DIR, AUDIO_DIR, VIDEOS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # до 500MB


def save_images(files, session_id: str) -> Path:
    session_img_dir = IMAGES_DIR / session_id
    session_img_dir.mkdir(parents=True, exist_ok=True)

    valid_found = False

    for f in files:
        if not f or not f.filename:
            continue
        ext = os.path.splitext(f.filename)[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            continue
        dst = session_img_dir / f.filename
        dst.write_bytes(f.read())
        valid_found = True

    if not valid_found:
        raise ValueError("Нет валидных изображений (JPG/PNG)")

    return session_img_dir


def save_audio(file, session_id: str) -> Path:
    if not file or not file.filename:
        raise ValueError("Аудиофайл не загружен")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_AUDIO_EXTENSIONS:
        raise ValueError("Поддерживаются только MP3/WAV")

    audio_filename = f"{session_id}{ext}"
    audio_path = AUDIO_DIR / audio_filename
    audio_path.write_bytes(file.read())
    return audio_path


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            image_files = request.files.getlist("images")
            audio_file = request.files.get("audio")
            audio_mode = request.form.get("audio_mode", "file")  # file | tts
            tts_text = request.form.get("tts_text", "").strip()

            fps = int(request.form.get("fps", 30))
            duration = float(request.form.get("duration", 4.0))
            bg_color = request.form.get("bg_color", "black")
            enable_transitions = request.form.get("enable_transitions") == "on"

            if not image_files:
                return render_template("index.html", error="Загрузите хотя бы одно изображение")

            session_id = uuid4().hex
            print(f"[INFO] Начало генерации видео, session_id: {session_id}")

            images_dir = save_images(image_files, session_id)
            print(f"[INFO] Изображения сохранены: {images_dir}")

            audio_path = None
            tts_text_final = None

            if audio_mode == "file":
                if audio_file and audio_file.filename:
                    audio_path = save_audio(audio_file, session_id)
                    print(f"[INFO] Аудиофайл сохранен: {audio_path}")
            elif audio_mode == "tts":
                if not tts_text:
                    return render_template("index.html", error="Введите текст для озвучки (TTS)")
                tts_text_final = tts_text
                print(f"[INFO] TTS режим, текст: {tts_text[:50]}...")
            # audio_mode == "none" - без аудио, ничего не делаем

            bg = COLOR_BLACK if bg_color == "black" else COLOR_WHITE

            settings = VerticalVideoSettings(
                fps=fps,
                image_duration=duration,
                background_color=bg,
                enable_transitions=enable_transitions,
                enable_tts=(audio_mode == "tts"),
                crop_audio=False if audio_mode == "tts" else True,  # не обрезаем TTS по длине видео
            )

            project = VerticalVideoProject(settings=settings)

            output_filename = f"{session_id}.mp4"
            output_path = VIDEOS_DIR / output_filename

            print(f"[INFO] Начало генерации видео: {output_path}")
            project.generate(
                images_dir=str(images_dir),
                output_path=str(output_path),
                audio_path=str(audio_path) if audio_path else None,
                tts_text=tts_text_final,
            )
            print(f"[INFO] Видео успешно создано: {output_path}")

            return redirect(url_for("result", video_id=output_filename))

        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"ERROR: {str(e)}")
            print(error_trace)
            return render_template("index.html", error=f"Ошибка: {str(e)}")

    return render_template("index.html")


@app.route("/result/<video_id>")
def result(video_id: str):
    video_url = url_for("get_video", filename=video_id)
    return render_template("result.html", video_url=video_url)


@app.route("/videos/<filename>")
def get_video(filename: str):
    return send_from_directory(VIDEOS_DIR, filename, as_attachment=False)


if __name__ == "__main__":
    print("=" * 60)
    print("Vertical Video Maker - Web Server")
    print("=" * 60)
    print()
    print("Сервер запускается...")
    print()
    print("Веб-интерфейс доступен по адресу:")
    print("  http://127.0.0.1:5000")
    print("  http://localhost:5000")
    print()
    print("Для остановки нажмите Ctrl+C")
    print("=" * 60)
    print()
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
