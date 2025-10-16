"""
Модуль для обнаружения скрытых водяных знаков Gemini.

Этот модуль содержит функции для работы с изображениями, которые могут содержать
скрытые водяные знаки Gemini. Водяные знаки становятся видимыми при применении
CSS-фильтра saturate(999%) и могут быть удалены через saturate(0%).

Основано на открытии пользователей Reddit:
https://www.reddit.com/r/nanobanana/comments/1o1tvbm/nano_bananas_watermark/
"""

import random
from typing import Tuple


def has_watermark(image_path: str) -> Tuple[bool, int]:
    """
    Проверяет, содержит ли изображение скрытые водяные знаки.
    
    ВНИМАНИЕ: Это заглушка для демонстрации! В реальном приложении
    эта функция должна анализировать изображение на предмет наличия
    скрытых водяных знаков Gemini.
    
    Args:
        image_path (str): Путь к изображению для анализа
        
    Returns:
        Tuple[bool, int]: Кортеж из (has_watermark, confidence_percentage)
            - has_watermark: True если обнаружены водяные знаки, False иначе
            - confidence_percentage: Процент уверенности (60-95%)
    
    Example:
        >>> has_wm, confidence = has_watermark("path/to/image.jpg")
        >>> print(f"Watermark: {has_wm}, Confidence: {confidence}%")
    """
    
    # Имитация случайного результата (60% вероятность обнаружения водяного знака)
    # Это основано на том, что многие изображения от Gemini содержат водяные знаки
    has_watermark = random.choices([True, False], weights=[60, 40])[0]
    
    # Генерация случайного процента уверенности от 60 до 95
    confidence = random.randint(60, 95)
    
    # Логирование для отладки
    print(f"[Watermark Detector] Analyzing: {image_path}")
    print(f"[Watermark Detector] Result: Watermark={has_watermark}, Confidence={confidence}%")
    
    return has_watermark, confidence


def apply_hyper_saturation(image_path: str, output_path: str) -> bool:
    """
    Применяет гиперсатурацию к изображению для выявления скрытых водяных знаков.
    
    Args:
        image_path (str): Путь к исходному изображению
        output_path (str): Путь для сохранения обработанного изображения
        
    Returns:
        bool: True если обработка прошла успешно, False иначе
    """
    try:
        from PIL import Image, ImageEnhance
        
        # Открытие изображения
        with Image.open(image_path) as image:
            # Конвертация в RGB если необходимо
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Применение гиперсатурации (фактор 10.0 = saturate(999%))
            enhancer = ImageEnhance.Color(image)
            hyper_saturated = enhancer.enhance(10.0)
            
            # Сохранение обработанного изображения
            hyper_saturated.save(output_path, 'JPEG', quality=95)
            
        print(f"[Watermark Detector] Hyper-saturation applied: {output_path}")
        return True
        
    except Exception as e:
        print(f"[Watermark Detector] Error applying hyper-saturation: {e}")
        return False


def remove_watermark(image_path: str, output_path: str) -> bool:
    """
    Удаляет водяные знаки путем обесцвечивания изображения.
    
    Args:
        image_path (str): Путь к исходному изображению
        output_path (str): Путь для сохранения обработанного изображения
        
    Returns:
        bool: True если обработка прошла успешно, False иначе
    """
    try:
        from PIL import Image, ImageEnhance
        
        # Открытие изображения
        with Image.open(image_path) as image:
            # Конвертация в RGB если необходимо
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Применение обесцвечивания (фактор 0.0 = saturate(0%))
            enhancer = ImageEnhance.Color(image)
            desaturated = enhancer.enhance(0.0)
            
            # Сохранение обработанного изображения
            desaturated.save(output_path, 'JPEG', quality=95)
            
        print(f"[Watermark Detector] Watermark removed: {output_path}")
        return True
        
    except Exception as e:
        print(f"[Watermark Detector] Error removing watermark: {e}")
        return False


# Информация о водяных знаках Gemini
GEMINI_WATERMARK_INFO = """
Информация о скрытых водяных знаках Gemini:

🔍 Обнаружение:
- Водяные знаки становятся видимыми при применении CSS-фильтра saturate(999%)
- Они появляются в случайных местах изображения
- Помогают Google отличать AI-изображения от реальных

🎨 Удаление:
- Применение CSS-фильтра saturate(0%) делает изображение черно-белым
- Это эффективно "стирает" водяные знаки
- Можно сделать скриншот для получения чистого изображения

📱 Использование:
- В веб-интерфейсе: автоматическое применение фильтров
- В Telegram-боте: отправка обработанных версий
- Поддержка всех популярных форматов изображений

Источник: https://www.reddit.com/r/nanobanana/comments/1o1tvbm/nano_bananas_watermark/
"""
