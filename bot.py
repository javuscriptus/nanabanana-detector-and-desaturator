"""
Telegram-бот для Gemini Watermark Detector & Remover.

Этот модуль содержит логику Telegram-бота, который позволяет пользователям
отправлять изображения и получать анализ на предмет скрытых водяных знаков Gemini
или обработанные версии изображений с удаленными водяными знаками.
"""

import os
import logging
import tempfile
from typing import Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    filters, ContextTypes
)
from PIL import Image, ImageEnhance
from watermark_detector import has_watermark, apply_hyper_saturation, remove_watermark

# Настройка логирования
logger = logging.getLogger(__name__)

# Получение токена бота из переменных окружения
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')

if not TELEGRAM_TOKEN:
    logger.error("TELEGRAM_TOKEN не найден в переменных окружения!")
    raise ValueError("TELEGRAM_TOKEN is required")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик команды /start.
    
    Приветствует пользователя и объясняет возможности бота.
    """
    welcome_message = """
🔍 **Gemini Watermark Detector & Remover Bot**

Привет! Я помогу вам:
🔍 **Обнаружить скрытые водяные знаки Gemini**
🎨 **Удалить водяные знаки** (обесцветить)

**Как использовать:**
1. Отправьте мне любое изображение
2. Выберите действие: обнаружение водяных знаков или их удаление
3. Получите результат!

**Особенности:**
• Водяные знаки становятся видимыми при гиперсатурации (saturate(999%))
• Удаление через обесцвечивание (saturate(0%))
• Работает с изображениями от Gemini

**Команды:**
/start - Показать это сообщение
/help - Справка

Отправьте изображение, чтобы начать! 📸
    """
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown')
    logger.info(f"Команда /start от пользователя {update.effective_user.id}")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик команды /help.
    
    Показывает подробную справку по использованию бота.
    """
    help_message = """
📖 **Справка по использованию бота**

**🔍 Обнаружение водяных знаков:**
• Отправьте изображение
• Нажмите "Обнаружить водяные знаки"
• Получите результат с процентом уверенности

**🎨 Удаление водяных знаков:**
• Отправьте изображение
• Нажмите "Удалить водяные знаки"
• Получите обесцвеченную версию

**📋 Поддерживаемые форматы:**
• PNG, JPG, JPEG, GIF, BMP, WEBP
• Максимальный размер: 10 МБ

**⚡ Особенности:**
• Водяные знаки Gemini видны при гиперсатурации (saturate(999%))
• Удаление через обесцвечивание (saturate(0%))
• Все файлы обрабатываются локально и не сохраняются

**🔬 О водяных знаках Gemini:**
Скрытые водяные знаки становятся видимыми при повышении насыщенности.
Они помогают Google отличать AI-изображения от реальных.

**🆘 Поддержка:**
Если возникли проблемы, попробуйте отправить другое изображение или обратитесь к разработчику.
    """
    
    await update.message.reply_text(help_message, parse_mode='Markdown')
    logger.info(f"Команда /help от пользователя {update.effective_user.id}")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик получения фотографий от пользователей.
    
    Создает инлайн-клавиатуру с двумя кнопками для выбора действия.
    """
    try:
        # Получение файла изображения
        photo = update.message.photo[-1]  # Берем самое большое разрешение
        file = await context.bot.get_file(photo.file_id)
        
        # Сохранение информации о файле в контексте
        context.user_data['photo_file_id'] = photo.file_id
        context.user_data['photo_file'] = file
        
        # Создание инлайн-клавиатуры
        keyboard = [
            [
                InlineKeyboardButton("🔍 Обнаружить водяные знаки", callback_data="detect_watermark"),
                InlineKeyboardButton("🎨 Удалить водяные знаки", callback_data="remove_watermark")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Отправка сообщения с кнопками
        await update.message.reply_text(
            "📸 Изображение получено! Выберите действие:",
            reply_markup=reply_markup
        )
        
        logger.info(f"Получено изображение от пользователя {update.effective_user.id}")
        
    except Exception as e:
        logger.error(f"Ошибка обработки фото: {e}")
        await update.message.reply_text(
            "❌ Произошла ошибка при обработке изображения. Попробуйте еще раз."
        )


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик нажатий на инлайн-кнопки.
    
    Выполняет выбранное пользователем действие с изображением.
    """
    query = update.callback_query
    await query.answer()  # Убираем "часики" с кнопки
    
    try:
        # Получение данных о фото из контекста
        photo_file_id = context.user_data.get('photo_file_id')
        photo_file = context.user_data.get('photo_file')
        
        if not photo_file_id or not photo_file:
            await query.edit_message_text("❌ Изображение не найдено. Отправьте новое изображение.")
            return
        
        if query.data == "detect_watermark":
            await handle_watermark_detection(query, photo_file)
        elif query.data == "remove_watermark":
            await handle_watermark_removal(query, photo_file)
            
    except Exception as e:
        logger.error(f"Ошибка обработки callback: {e}")
        await query.edit_message_text("❌ Произошла ошибка при обработке. Попробуйте еще раз.")


async def handle_watermark_detection(query, photo_file) -> None:
    """
    Обрабатывает обнаружение водяных знаков Gemini.
    
    Args:
        query: CallbackQuery объект
        photo_file: File объект с изображением
    """
    try:
        # Отправка сообщения о начале анализа
        await query.edit_message_text("🔍 Анализирую изображение на предмет водяных знаков Gemini...")
        
        # Создание временного файла
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_path = temp_file.name
        
        try:
            # Скачивание и сохранение изображения
            await photo_file.download_to_drive(temp_path)
            
            # Анализ изображения на водяные знаки
            has_wm, confidence = has_watermark(temp_path)
            
            # Формирование результата
            if has_wm:
                result_text = f"""
🔍 **Водяные знаки Gemini обнаружены!**

📊 **Уверенность:** {confidence}%
⚠️ **Статус:** Скрытые водяные знаки присутствуют

💡 **Рекомендация:** Используйте функцию "Удалить водяные знаки" для очистки изображения.

🔬 **Информация:** Водяные знаки становятся видимыми при гиперсатурации (saturate(999%))
                """
            else:
                result_text = f"""
✅ **Водяные знаки не обнаружены**

📊 **Уверенность:** {confidence}%
✅ **Статус:** Изображение чистое от водяных знаков

💡 **Информация:** Это изображение не содержит скрытых водяных знаков Gemini.
                """
            
            await query.edit_message_text(result_text, parse_mode='Markdown')
            logger.info(f"Обнаружение водяных знаков завершено: Watermark={has_wm}, Confidence={confidence}%")
            
        finally:
            # Удаление временного файла
            if os.path.exists(temp_path):
                os.unlink(temp_path)
                
    except Exception as e:
        logger.error(f"Ошибка обнаружения водяных знаков: {e}")
        await query.edit_message_text("❌ Ошибка при анализе изображения. Попробуйте еще раз.")


async def handle_watermark_removal(query, photo_file) -> None:
    """
    Обрабатывает удаление водяных знаков из изображений.
    
    Args:
        query: CallbackQuery объект
        photo_file: File объект с изображением
    """
    try:
        # Отправка сообщения о начале обработки
        await query.edit_message_text("🎨 Удаляю водяные знаки...")
        
        # Создание временных файлов
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_input:
            temp_input_path = temp_input.name
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_output:
            temp_output_path = temp_output.name
        
        try:
            # Скачивание изображения
            await photo_file.download_to_drive(temp_input_path)
            
            # Проверяем наличие водяных знаков
            has_wm, confidence = has_watermark(temp_input_path)
            
            # Обработка изображения
            if has_wm:
                # Применяем обесцвечивание для удаления водяных знаков
                success = remove_watermark(temp_input_path, temp_output_path)
                effect_description = f"водяные знаки удалены (обнаружены с уверенностью {confidence}%)"
            else:
                # Если водяных знаков нет, просто обесцвечиваем
                success = remove_watermark(temp_input_path, temp_output_path)
                effect_description = "обесцвечено (водяные знаки не обнаружены)"
            
            if success:
                # Отправка обработанного изображения
                with open(temp_output_path, 'rb') as processed_file:
                    await query.bot.send_photo(
                        chat_id=query.message.chat_id,
                        photo=processed_file,
                        caption=f"✅ Изображение {effect_description}",
                        reply_to_message_id=query.message.message_id
                    )
                
                # Удаление сообщения с кнопками
                await query.delete_message()
                
                logger.info(f"Удаление водяных знаков завершено: {effect_description}")
            else:
                await query.edit_message_text("❌ Ошибка при обработке изображения.")
            
        finally:
            # Удаление временных файлов
            for temp_path in [temp_input_path, temp_output_path]:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
    except Exception as e:
        logger.error(f"Ошибка удаления водяных знаков: {e}")
        await query.edit_message_text("❌ Ошибка при обработке изображения. Попробуйте еще раз.")


def start_bot() -> None:
    """
    Запускает Telegram-бота.
    
    Настраивает обработчики команд и сообщений, затем запускает polling.
    """
    try:
        # Создание приложения
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Добавление обработчиков команд
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        
        # Добавление обработчика фотографий
        application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
        
        # Добавление обработчика callback-запросов
        application.add_handler(CallbackQueryHandler(handle_callback_query))
        
        # Запуск бота
        logger.info("Telegram-бот запущен и готов к работе")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"Критическая ошибка Telegram-бота: {e}")
        raise


if __name__ == '__main__':
    # Настройка логирования для бота
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    start_bot()