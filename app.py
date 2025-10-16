"""
Основной файл Flask-приложения для Gemini Watermark Detector & Remover.

Этот модуль содержит веб-сервер с API для обнаружения скрытых водяных знаков Gemini
и их удаления. Также запускает Telegram-бота в отдельном потоке.
"""

import os
import logging
import threading
from flask import Flask, request, jsonify, render_template, session
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from watermark_detector import has_watermark, apply_hyper_saturation, remove_watermark

# Загрузка переменных окружения
load_dotenv()

# Создание Flask-приложения
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Конфигурация
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'temp')
MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 10485760))  # 10MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

# Создание директории для загрузок, если её нет
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Ограничение размера загружаемых файлов
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH


def allowed_file(filename: str) -> bool:
    """
    Проверяет, разрешено ли расширение файла.

    Args:
        filename (str): Имя файла для проверки

    Returns:
        bool: True если расширение разрешено, False иначе
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """
    Главная страница приложения.

    Поддерживает переключение языка через параметр ?lang=ru|en
    """
    lang = request.args.get('lang', 'ru')
    if lang not in ['ru', 'en']:
        lang = 'ru'

    session['language'] = lang
    logger.info(f"Главная страница загружена, язык: {lang}")
    return render_template('index.html', language=lang)


@app.route('/api/languages')
def get_languages():
    """
    API endpoint для получения переводов интерфейса.

    Returns:
        JSON с переводами для текущего языка
    """
    lang = session.get('language', 'ru')

    translations = {
        'ru': {
            'title': 'Детектор Водяных Знаков Gemini',
            'detector_title': 'Обнаружить водяные знаки',
            'desaturator_title': 'Удалить водяные знаки',
            'select_file': 'Выберите изображение',
            'detect_button': 'Проверить на водяные знаки',
            'download_button': 'Скачать',
            'loading': 'Анализ...',
            'watermark_detected': 'Обнаружены водяные знаки Gemini',
            'no_watermark': 'Водяные знаки не обнаружены',
            'confidence': 'Уверенность',
            'error_file_too_large': 'Файл слишком большой (максимум 10 МБ)',
            'error_invalid_format': 'Неподдерживаемый формат файла',
            'error_processing': 'Ошибка обработки изображения'
        },
        'en': {
            'title': 'Gemini Watermark Detector',
            'detector_title': 'Detect Watermarks',
            'desaturator_title': 'Remove Watermarks',
            'select_file': 'Select Image',
            'detect_button': 'Check for Watermarks',
            'download_button': 'Download',
            'loading': 'Analyzing...',
            'watermark_detected': 'Gemini watermarks detected',
            'no_watermark': 'No watermarks found',
            'confidence': 'Confidence',
            'error_file_too_large': 'File too large (maximum 10 MB)',
            'error_invalid_format': 'Unsupported file format',
            'error_processing': 'Error processing image'
        }
    }

    return jsonify(translations.get(lang, translations['ru']))


@app.route('/detect-watermark', methods=['POST'])
def detect_watermark():
    """
    API endpoint для обнаружения скрытых водяных знаков Gemini.

    Принимает POST-запрос с файлом изображения и возвращает результат анализа.

    Returns:
        JSON с результатом обнаружения или ошибкой
    """
    try:
        # Проверка наличия файла в запросе
        if 'file' not in request.files:
            logger.warning("Запрос без файла")
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        # Проверка, что файл был выбран
        if file.filename == '':
            logger.warning("Пустое имя файла")
            return jsonify({'error': 'No file selected'}), 400

        # Проверка расширения файла
        if not allowed_file(file.filename):
            logger.warning(f"Неподдерживаемый формат файла: {file.filename}")
            return jsonify({'error': 'Unsupported file format'}), 400

        # Безопасное имя файла
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        logger.info(f"Обработка файла: {filename}")

        # Сохранение файла
        file.save(filepath)

        try:
            # Анализ изображения на наличие водяных знаков
            has_wm, confidence = has_watermark(filepath)

            result = {
                'has_watermark': has_wm,
                'confidence': confidence,
                'message': 'Watermark analysis completed successfully'
            }

            logger.info(
                f"Результат анализа: Watermark={has_wm}, Confidence={confidence}%")
            return jsonify(result)

        finally:
            # Гарантированное удаление временного файла
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
                    logger.info(f"Временный файл удален: {filepath}")
            except Exception as e:
                logger.error(f"Ошибка удаления временного файла: {e}")

    except Exception as e:
        logger.error(f"Ошибка обработки запроса: {e}")
        return jsonify({'error': 'Internal server error'}), 500


def start_telegram_bot():
    """
    Запускает Telegram-бота в отдельном потоке.

    Импорт bot.py происходит здесь, чтобы избежать циклических импортов.
    """
    try:
        from bot import start_bot
        logger.info("Запуск Telegram-бота...")
        start_bot()
    except Exception as e:
        logger.error(f"Ошибка запуска Telegram-бота: {e}")


if __name__ == '__main__':
    # Запуск Telegram-бота в отдельном потоке
    bot_thread = threading.Thread(target=start_telegram_bot, daemon=True)
    bot_thread.start()

    # Получение порта из переменных окружения (для Railway)
    port = int(os.getenv('PORT', 5000))

    logger.info(f"Запуск Flask-приложения на порту {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
