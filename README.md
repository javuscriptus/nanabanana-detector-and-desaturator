# Gemini Watermark Detector & Remover

<div align="center">

![Watermark Detector Logo](https://img.shields.io/badge/Gemini-Watermark%20Detector-blue?style=for-the-badge&logo=search)
![Python](https://img.shields.io/badge/Python-3.10+-green?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0+-red?style=for-the-badge&logo=flask)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge&logo=docker)

**Веб-приложение и Telegram-бот для обнаружения скрытых водяных знаков Gemini и их удаления**

[🇷🇺 Русский](#русский) | [🇺🇸 English](#english)

</div>

---

## 🇷🇺 Русский

### 📋 Описание

Gemini Watermark Detector & Remover — это современное веб-приложение и Telegram-бот, которые позволяют:

- 🔍 **Обнаруживать скрытые водяные знаки Gemini** с указанием процента уверенности
- 🎨 **Удалять водяные знаки** путем обесцвечивания изображений (saturate(0%))
- 🌐 **Поддерживать два языка** (русский и английский)
- 📱 **Работать на всех устройствах** благодаря адаптивному дизайну
- 🤖 **Использовать Telegram-бота** для удобной работы с изображениями

**Основано на открытии пользователей Reddit:** [Скрытые водяные знаки Gemini](https://www.reddit.com/r/nanobanana/comments/1o1tvbm/nano_bananas_watermark/)

### ✨ Особенности

- **Многоязычность**: Полная поддержка русского и английского языков
- **Безопасность**: Все изображения обрабатываются локально и не сохраняются
- **Производительность**: Быстрое обнаружение водяных знаков за несколько секунд
- **Адаптивность**: Работает на компьютерах, планшетах и смартфонах
- **Production-ready**: Готов к развертыванию на Railway.com
- **Научная основа**: Основано на реальном открытии скрытых водяных знаков Gemini

### 🛠 Технологии

- **Backend**: Python 3.10+, Flask 3.0+
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Telegram Bot**: python-telegram-bot 20.7+
- **Обработка изображений**: Pillow 10.1+
- **Контейнеризация**: Docker, Docker Compose
- **WSGI Server**: Gunicorn (для production)
- **Деплой**: Railway.com

### 📁 Структура проекта

```
gemini-watermark-detector/
├── app.py                 # Flask веб-сервер
├── bot.py                 # Telegram-бот
├── watermark_detector.py  # Детектор водяных знаков
├── requirements.txt       # Python зависимости
├── Dockerfile            # Docker образ
├── docker-compose.yml    # Docker Compose
├── .env.example          # Пример переменных окружения
├── README.md             # Документация
├── static/
│   ├── css/
│   │   └── style.css     # Стили
│   └── js/
│       └── script.js     # Клиентская логика
└── templates/
    └── index.html        # HTML шаблон
```

### 🚀 Быстрый старт

#### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd ai-image-detector
```

#### 2. Настройка переменных окружения

```bash
cp .env.example .env
```

Отредактируйте файл `.env`:

```env
# Telegram Bot
TELEGRAM_TOKEN=YOUR_TELEGRAM_BOT_TOKEN_HERE

# Flask
FLASK_ENV=development
SECRET_KEY=your_secret_key_here

# Application
UPLOAD_FOLDER=temp
MAX_CONTENT_LENGTH=10485760
PORT=5000
```

#### 3. Запуск через Docker Compose

```bash
# Сборка и запуск
docker-compose up --build

# Запуск в фоновом режиме
docker-compose up -d --build
```

#### 4. Локальная разработка

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск Flask-приложения
python app.py
```

### 🌐 Использование

#### Веб-интерфейс

1. Откройте браузер и перейдите на `http://localhost:5000`
2. Выберите язык (RU/EN) в правом верхнем углу
3. **Обнаружение водяных знаков**:
   - Загрузите изображение
   - Нажмите "Проверить на водяные знаки"
   - Получите результат с процентом уверенности
4. **Удаление водяных знаков**:
   - Загрузите изображение
   - Изображение автоматически обесцветится
   - Нажмите "Скачать" для сохранения

#### Telegram-бот

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Отправьте любое изображение
4. Выберите действие:
   - 🔍 **Обнаружить водяные знаки** — анализ на скрытые водяные знаки
   - 🎨 **Удалить водяные знаки** — обесцвечивание

### 🚀 Деплой на Railway.com

#### 1. Подготовка

1. Создайте аккаунт на [Railway.com](https://railway.com)
2. Подключите ваш GitHub репозиторий
3. Настройте переменные окружения в Railway Dashboard

#### 2. Переменные окружения в Railway

```env
TELEGRAM_TOKEN=your_telegram_bot_token
FLASK_ENV=production
SECRET_KEY=your_production_secret_key
UPLOAD_FOLDER=temp
MAX_CONTENT_LENGTH=10485760
PORT=5000
```

#### 3. Автоматический деплой

Railway автоматически:

- Обнаружит `Dockerfile`
- Соберет Docker образ
- Запустит приложение
- Предоставит публичный URL

#### 4. Настройка домена (опционально)

В Railway Dashboard:

1. Перейдите в Settings → Domains
2. Добавьте ваш домен
3. Настройте DNS записи

### 🔧 API Документация

#### POST /detect-ai

Анализ изображения на AI-генерацию.

**Параметры:**

- `file` (multipart/form-data) — файл изображения

**Ответ:**

```json
{
  "is_ai": true,
  "confidence": 85,
  "message": "Analysis completed successfully"
}
```

**Коды ошибок:**

- `400` — Неверный запрос
- `413` — Файл слишком большой
- `500` — Внутренняя ошибка сервера

#### GET /api/languages

Получение переводов для текущего языка.

**Ответ:**

```json
{
  "title": "Детектор Водяных Знаков Gemini",
  "detector_title": "Обнаружить водяные знаки",
  "desaturator_title": "Удалить водяные знаки",
  ...
}
```

### 🧪 Тестирование

```bash
# Запуск тестов (если есть)
python -m pytest tests/

# Проверка линтера
flake8 app.py bot.py ai_detector.py

# Проверка типов
mypy app.py bot.py ai_detector.py
```

### 📝 Логирование

Приложение ведет подробные логи:

- **app.log** — логи веб-приложения
- **Консоль** — логи в реальном времени
- **Railway** — автоматическое логирование в облаке

### 🔒 Безопасность

- Все файлы обрабатываются временно и удаляются после обработки
- Валидация типов и размеров файлов
- Защита от CSRF атак
- Безопасная обработка пользовательских данных

### 🤝 Вклад в проект

1. Fork репозитория
2. Создайте feature branch (`git checkout -b feature/amazing-feature`)
3. Commit изменения (`git commit -m 'Add amazing feature'`)
4. Push в branch (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

### 📄 Лицензия

Этот проект распространяется под лицензией MIT. См. файл `LICENSE` для подробностей.

### 🆘 Поддержка

Если у вас возникли вопросы или проблемы:

1. Проверьте [Issues](https://github.com/your-repo/issues)
2. Создайте новый Issue с подробным описанием
3. Свяжитесь с разработчиком

---

## 🇺🇸 English

### 📋 Description

Gemini Watermark Detector & Remover is a modern web application and Telegram bot that allows you to:

- 🔍 **Detect hidden Gemini watermarks** with confidence percentage
- 🎨 **Remove watermarks** by desaturating images (saturate(0%))
- 🌐 **Support two languages** (Russian and English)
- 📱 **Work on all devices** thanks to responsive design
- 🤖 **Use Telegram bot** for convenient image processing

**Based on Reddit user discovery:** [Hidden Gemini Watermarks](https://www.reddit.com/r/nanobanana/comments/1o1tvbm/nano_bananas_watermark/)

### ✨ Features

- **Multilingual**: Full support for Russian and English
- **Security**: All images are processed locally and not saved
- **Performance**: Fast watermark detection in seconds
- **Responsive**: Works on computers, tablets, and smartphones
- **Production-ready**: Ready for deployment on Railway.com
- **Scientific basis**: Based on real discovery of hidden Gemini watermarks

### 🛠 Technologies

- **Backend**: Python 3.10+, Flask 3.0+
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Telegram Bot**: python-telegram-bot 20.7+
- **Image Processing**: Pillow 10.1+
- **Containerization**: Docker, Docker Compose
- **WSGI Server**: Gunicorn (for production)
- **Deployment**: Railway.com

### 📁 Project Structure

```
gemini-watermark-detector/
├── app.py                 # Flask web server
├── bot.py                 # Telegram bot
├── watermark_detector.py  # Watermark detector
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker image
├── docker-compose.yml    # Docker Compose
├── .env.example          # Environment variables example
├── README.md             # Documentation
├── static/
│   ├── css/
│   │   └── style.css     # Styles
│   └── js/
│       └── script.js     # Client logic
└── templates/
    └── index.html        # HTML template
```

### 🚀 Quick Start

#### 1. Clone Repository

```bash
git clone <repository-url>
cd ai-image-detector
```

#### 2. Environment Setup

```bash
cp .env.example .env
```

Edit `.env` file:

```env
# Telegram Bot
TELEGRAM_TOKEN=YOUR_TELEGRAM_BOT_TOKEN_HERE

# Flask
FLASK_ENV=development
SECRET_KEY=your_secret_key_here

# Application
UPLOAD_FOLDER=temp
MAX_CONTENT_LENGTH=10485760
PORT=5000
```

#### 3. Run with Docker Compose

```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d --build
```

#### 4. Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run Flask application
python app.py
```

### 🌐 Usage

#### Web Interface

1. Open browser and go to `http://localhost:5000`
2. Select language (RU/EN) in top right corner
3. **Watermark Detection**:
   - Upload an image
   - Click "Check for Watermarks"
   - Get result with confidence percentage
4. **Remove Watermarks**:
   - Upload an image
   - Image automatically desaturates
   - Click "Download" to save

#### Telegram Bot

1. Find your bot in Telegram
2. Send `/start` command
3. Send any image
4. Choose action:
   - 🔍 **Detect Watermarks** — hidden watermark analysis
   - 🎨 **Remove Watermarks** — desaturation

### 🚀 Deploy to Railway.com

#### 1. Preparation

1. Create account on [Railway.com](https://railway.com)
2. Connect your GitHub repository
3. Configure environment variables in Railway Dashboard

#### 2. Railway Environment Variables

```env
TELEGRAM_TOKEN=your_telegram_bot_token
FLASK_ENV=production
SECRET_KEY=your_production_secret_key
UPLOAD_FOLDER=temp
MAX_CONTENT_LENGTH=10485760
PORT=5000
```

#### 3. Automatic Deployment

Railway automatically:

- Detects `Dockerfile`
- Builds Docker image
- Runs application
- Provides public URL

#### 4. Domain Setup (Optional)

In Railway Dashboard:

1. Go to Settings → Domains
2. Add your domain
3. Configure DNS records

### 🔧 API Documentation

#### POST /detect-ai

Analyze image for AI generation.

**Parameters:**

- `file` (multipart/form-data) — image file

**Response:**

```json
{
  "is_ai": true,
  "confidence": 85,
  "message": "Analysis completed successfully"
}
```

**Error Codes:**

- `400` — Bad Request
- `413` — File too large
- `500` — Internal Server Error

#### GET /api/languages

Get translations for current language.

**Response:**

```json
{
  "title": "Gemini Watermark Detector",
  "detector_title": "Detect Watermarks",
  "desaturator_title": "Remove Watermarks",
  ...
}
```

### 🧪 Testing

```bash
# Run tests (if available)
python -m pytest tests/

# Linter check
flake8 app.py bot.py ai_detector.py

# Type checking
mypy app.py bot.py ai_detector.py
```

### 📝 Logging

Application maintains detailed logs:

- **app.log** — web application logs
- **Console** — real-time logs
- **Railway** — automatic cloud logging

### 🔒 Security

- All files are processed temporarily and deleted after processing
- File type and size validation
- CSRF attack protection
- Secure user data handling

### 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### 📄 License

This project is distributed under the MIT License. See `LICENSE` file for details.

### 🆘 Support

If you have questions or issues:

1. Check [Issues](https://github.com/your-repo/issues)
2. Create new Issue with detailed description
3. Contact developer

---

<div align="center">

**Made with ❤️ for AI detection and image processing**

[⭐ Star this repo](https://github.com/your-repo) | [🐛 Report Bug](https://github.com/your-repo/issues) | [💡 Request Feature](https://github.com/your-repo/issues)

</div>
