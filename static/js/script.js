/**
 * Gemini Watermark Detector & Remover - Клиентская логика
 *
 * Этот файл содержит всю JavaScript-логику для веб-интерфейса:
 * - Многоязычность (русский/английский)
 * - Валидация файлов на клиенте
 * - Обнаружение водяных знаков Gemini через API
 * - Обесцвечивание изображений на клиенте
 * - Скачивание обработанных изображений
 */

// Глобальные переменные
let currentLanguage = 'ru';
let translations = {};

// Константы
const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB
const ALLOWED_TYPES = [
  'image/jpeg',
  'image/jpg',
  'image/png',
  'image/gif',
  'image/bmp',
  'image/webp',
];

/**
 * Инициализация приложения
 */
document.addEventListener('DOMContentLoaded', function () {
  initializeApp();
});

/**
 * Основная функция инициализации
 */
async function initializeApp() {
  try {
    // Загрузка переводов
    await loadTranslations();

    // Инициализация переключателя языка
    initializeLanguageSwitcher();

    // Инициализация обработчиков файлов
    initializeFileHandlers();

    // Восстановление языка из localStorage
    const savedLanguage = localStorage.getItem('language');
    if (savedLanguage && ['ru', 'en'].includes(savedLanguage)) {
      switchLanguage(savedLanguage);
    }

    console.log('Приложение успешно инициализировано');
  } catch (error) {
    console.error('Ошибка инициализации:', error);
    showError('Ошибка инициализации приложения');
  }
}

/**
 * Загрузка переводов с сервера
 */
async function loadTranslations() {
  try {
    const response = await fetch('/api/languages');
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    translations = await response.json();
    console.log('Переводы загружены:', translations);
  } catch (error) {
    console.error('Ошибка загрузки переводов:', error);
    // Fallback переводы
         translations = {
           ru: {
             title: 'Детектор Водяных Знаков Gemini',
             detector_title: 'Обнаружить водяные знаки',
             desaturator_title: 'Удалить водяные знаки',
             select_file: 'Выберите изображение',
             detect_button: 'Проверить на водяные знаки',
             download_button: 'Скачать',
             loading: 'Анализ...',
             watermark_detected: 'Обнаружены водяные знаки Gemini',
             no_watermark: 'Водяные знаки не обнаружены',
             confidence: 'Уверенность',
             error_file_too_large: 'Файл слишком большой (максимум 10 МБ)',
             error_invalid_format: 'Неподдерживаемый формат файла',
             error_processing: 'Ошибка обработки изображения',
           },
           en: {
             title: 'Gemini Watermark Detector',
             detector_title: 'Detect Watermarks',
             desaturator_title: 'Remove Watermarks',
             select_file: 'Select Image',
             detect_button: 'Check for Watermarks',
             download_button: 'Download',
             loading: 'Analyzing...',
             watermark_detected: 'Gemini watermarks detected',
             no_watermark: 'No watermarks found',
             confidence: 'Confidence',
             error_file_too_large: 'File too large (maximum 10 MB)',
             error_invalid_format: 'Unsupported file format',
             error_processing: 'Error processing image',
           },
         };
  }
}

/**
 * Инициализация переключателя языка
 */
function initializeLanguageSwitcher() {
  const langButtons = document.querySelectorAll('.lang-btn');

  langButtons.forEach(button => {
    button.addEventListener('click', function () {
      const lang = this.dataset.lang;
      switchLanguage(lang);
    });
  });
}

/**
 * Переключение языка интерфейса
 * @param {string} lang - Код языка ('ru' или 'en')
 */
function switchLanguage(lang) {
  if (!['ru', 'en'].includes(lang)) {
    console.warn('Неподдерживаемый язык:', lang);
    return;
  }

  currentLanguage = lang;

  // Сохранение выбора в localStorage
  localStorage.setItem('language', lang);

  // Обновление активной кнопки
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.lang === lang);
  });

  // Обновление текста элементов
  updateTextContent();

  console.log('Язык переключен на:', lang);
}

/**
 * Обновление текстового содержимого элементов
 */
function updateTextContent() {
  const elements = document.querySelectorAll('[data-ru][data-en]');

  elements.forEach(element => {
    const text = element.dataset[currentLanguage];
    if (text) {
      if (element.tagName === 'INPUT' && element.type === 'button') {
        element.value = text;
      } else {
        element.textContent = text;
      }
    }
  });

  // Обновление title страницы
  const titleElement = document.querySelector('title');
  if (titleElement) {
    const titleText = titleElement.dataset[currentLanguage];
    if (titleText) {
      titleElement.textContent = titleText;
    }
  }
}

/**
 * Инициализация обработчиков файлов
 */
function initializeFileHandlers() {
  // Детектор AI
  const detectorInput = document.getElementById('detectorFileInput');
  const detectorUploadArea = document.getElementById('detectorUploadArea');

  if (detectorInput && detectorUploadArea) {
    detectorInput.addEventListener('change', function (e) {
      handleFileSelect(e, 'detector');
    });

    // Drag & Drop для детектора
    setupDragAndDrop(detectorUploadArea, 'detector');

     // Кнопка детекции
     const detectBtn = document.getElementById('detectBtn');
     if (detectBtn) {
       detectBtn.addEventListener('click', detectWatermarks);
     }
  }

  // Обесцвечивание
  const desaturatorInput = document.getElementById('desaturatorFileInput');
  const desaturatorUploadArea = document.getElementById(
    'desaturatorUploadArea'
  );

  if (desaturatorInput && desaturatorUploadArea) {
    desaturatorInput.addEventListener('change', function (e) {
      handleFileSelect(e, 'desaturator');
    });

    // Drag & Drop для обесцвечивания
    setupDragAndDrop(desaturatorUploadArea, 'desaturator');

    // Кнопка скачивания
    const downloadBtn = document.getElementById('downloadBtn');
    if (downloadBtn) {
      downloadBtn.addEventListener('click', downloadImage);
    }
  }
}

/**
 * Настройка Drag & Drop для области загрузки
 * @param {HTMLElement} uploadArea - Область загрузки
 * @param {string} type - Тип ('detector' или 'desaturator')
 */
function setupDragAndDrop(uploadArea, type) {
  uploadArea.addEventListener('dragover', function (e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
  });

  uploadArea.addEventListener('dragleave', function (e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
  });

  uploadArea.addEventListener('drop', function (e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelect({ target: { files: files } }, type);
    }
  });
}

/**
 * Обработка выбора файла
 * @param {Event} event - Событие выбора файла
 * @param {string} type - Тип ('detector' или 'desaturator')
 */
function handleFileSelect(event, type) {
  const file = event.target.files[0];

  if (!file) {
    return;
  }

  // Валидация файла
  const validation = validateFile(file);
  if (!validation.valid) {
    showError(validation.message);
    return;
  }

  // Скрытие ошибок
  hideError();

  // Показ предпросмотра
  showPreview(file, type);
}

/**
 * Валидация файла
 * @param {File} file - Файл для валидации
 * @returns {Object} Результат валидации
 */
function validateFile(file) {
  // Проверка размера
  if (file.size > MAX_FILE_SIZE) {
    return {
      valid: false,
      message:
        translations[currentLanguage]?.error_file_too_large ||
        'Файл слишком большой',
    };
  }

  // Проверка типа
  if (!ALLOWED_TYPES.includes(file.type)) {
    return {
      valid: false,
      message:
        translations[currentLanguage]?.error_invalid_format ||
        'Неподдерживаемый формат',
    };
  }

  return { valid: true };
}

/**
 * Показ предпросмотра изображения
 * @param {File} file - Файл изображения
 * @param {string} type - Тип ('detector' или 'desaturator')
 */
function showPreview(file, type) {
  const reader = new FileReader();

  reader.onload = function (e) {
    const previewId =
      type === 'detector' ? 'detectorPreview' : 'desaturatorPreview';
    const previewAreaId =
      type === 'detector' ? 'detectorPreviewArea' : 'desaturatorPreviewArea';
    const uploadAreaId =
      type === 'detector' ? 'detectorUploadArea' : 'desaturatorUploadArea';

    const preview = document.getElementById(previewId);
    const previewArea = document.getElementById(previewAreaId);
    const uploadArea = document.getElementById(uploadAreaId);

    if (preview && previewArea && uploadArea) {
      preview.src = e.target.result;
      previewArea.style.display = 'block';
      uploadArea.style.display = 'none';

      // Для обесцвечивания сразу показываем кнопку скачивания
      if (type === 'desaturator') {
        const downloadBtn = document.getElementById('downloadBtn');
        if (downloadBtn) {
          downloadBtn.style.display = 'inline-flex';
        }
      }
    }
  };

  reader.readAsDataURL(file);
}

/**
 * Обнаружение водяных знаков Gemini
 */
async function detectWatermarks() {
  const fileInput = document.getElementById('detectorFileInput');
  const file = fileInput.files[0];

  if (!file) {
    showError('Файл не выбран');
    return;
  }

  // Показ лоадера
  showLoading('detector');

  try {
    // Создание FormData
    const formData = new FormData();
    formData.append('file', file);

    // Отправка запроса
    const response = await fetch('/detect-watermark', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(
        errorData.error || `HTTP error! status: ${response.status}`
      );
    }

    const result = await response.json();

    // Скрытие лоадера
    hideLoading('detector');

    // Показ результата
    showDetectionResult(result);
  } catch (error) {
    console.error('Ошибка обнаружения водяных знаков:', error);
    hideLoading('detector');
    showError(
      translations[currentLanguage]?.error_processing || 'Ошибка обработки'
    );
  }
}

/**
 * Показ результата обнаружения водяных знаков
 * @param {Object} result - Результат анализа
 */
function showDetectionResult(result) {
  const resultArea = document.getElementById('detectorResult');
  const resultIcon = document.getElementById('detectorResultIcon');
  const resultTitle = document.getElementById('detectorResultTitle');
  const resultMessage = document.getElementById('detectorResultMessage');
  const confidenceBar = document.getElementById('detectorConfidence');
  const confidenceValue = document.getElementById('detectorConfidenceValue');
  const confidenceFill = document.getElementById('detectorConfidenceFill');

  if (!resultArea || !resultIcon || !resultTitle || !resultMessage) {
    return;
  }

  // Обновление иконки и стилей
  if (result.has_watermark) {
    resultIcon.className = 'result-icon ai-detected';
    resultIcon.innerHTML = '<i class="fas fa-search"></i>';
    resultMessage.textContent =
      translations[currentLanguage]?.watermark_detected || 'Обнаружены водяные знаки Gemini';

    // Добавление класса к изображению для гиперсатурации
    const preview = document.getElementById('detectorPreview');
    if (preview) {
      preview.classList.add('ai-generated');
    }
  } else {
    resultIcon.className = 'result-icon not-ai';
    resultIcon.innerHTML = '<i class="fas fa-check"></i>';
    resultMessage.textContent =
      translations[currentLanguage]?.no_watermark || 'Водяные знаки не обнаружены';

    // Удаление класса гиперсатурации
    const preview = document.getElementById('detectorPreview');
    if (preview) {
      preview.classList.remove('ai-generated');
    }
  }

  // Обновление полосы уверенности
  if (confidenceBar && confidenceValue && confidenceFill) {
    confidenceValue.textContent = result.confidence;
    confidenceFill.style.width = `${result.confidence}%`;
    confidenceBar.style.display = 'block';
  }

  // Показ области результата
  resultArea.style.display = 'block';

  // Плавная прокрутка к результату
  resultArea.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Скачивание обработанного изображения
 */
function downloadImage() {
  const preview = document.getElementById('desaturatorPreview');

  if (!preview) {
    showError('Изображение не найдено');
    return;
  }

  try {
    // Создание canvas для обработки
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');

    // Установка размеров canvas
    canvas.width = preview.naturalWidth;
    canvas.height = preview.naturalHeight;

    // Отрисовка изображения с обесцвечиванием
    ctx.filter = 'saturate(0%) contrast(1.1)';
    ctx.drawImage(preview, 0, 0);

    // Создание ссылки для скачивания
    const link = document.createElement('a');
    link.download = `desaturated_${Date.now()}.png`;
    link.href = canvas.toDataURL('image/png');

    // Программный клик для скачивания
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    console.log('Изображение скачано');
  } catch (error) {
    console.error('Ошибка скачивания:', error);
    showError('Ошибка при скачивании изображения');
  }
}

/**
 * Показ индикатора загрузки
 * @param {string} type - Тип ('detector' или 'desaturator')
 */
function showLoading(type) {
  const loadingId =
    type === 'detector' ? 'detectorLoading' : 'desaturatorLoading';
  const loading = document.getElementById(loadingId);

  if (loading) {
    loading.style.display = 'block';
  }

  // Скрытие результата для детектора
  if (type === 'detector') {
    const resultArea = document.getElementById('detectorResult');
    if (resultArea) {
      resultArea.style.display = 'none';
    }
  }
}

/**
 * Скрытие индикатора загрузки
 * @param {string} type - Тип ('detector' или 'desaturator')
 */
function hideLoading(type) {
  const loadingId =
    type === 'detector' ? 'detectorLoading' : 'desaturatorLoading';
  const loading = document.getElementById(loadingId);

  if (loading) {
    loading.style.display = 'none';
  }
}

/**
 * Показ сообщения об ошибке
 * @param {string} message - Текст ошибки
 */
function showError(message) {
  const errorMessage = document.getElementById('errorMessage');
  const errorText = document.getElementById('errorText');

  if (errorMessage && errorText) {
    errorText.textContent = message;
    errorMessage.style.display = 'flex';

    // Автоматическое скрытие через 5 секунд
    setTimeout(() => {
      hideError();
    }, 5000);
  }
}

/**
 * Скрытие сообщения об ошибке
 */
function hideError() {
  const errorMessage = document.getElementById('errorMessage');

  if (errorMessage) {
    errorMessage.style.display = 'none';
  }
}

/**
 * Сброс формы детектора
 */
function resetDetector() {
  const fileInput = document.getElementById('detectorFileInput');
  const previewArea = document.getElementById('detectorPreviewArea');
  const uploadArea = document.getElementById('detectorUploadArea');
  const resultArea = document.getElementById('detectorResult');
  const loading = document.getElementById('detectorLoading');

  if (fileInput) fileInput.value = '';
  if (previewArea) previewArea.style.display = 'none';
  if (uploadArea) uploadArea.style.display = 'block';
  if (resultArea) resultArea.style.display = 'none';
  if (loading) loading.style.display = 'none';

  hideError();
}

/**
 * Сброс формы обесцвечивания
 */
function resetDesaturator() {
  const fileInput = document.getElementById('desaturatorFileInput');
  const previewArea = document.getElementById('desaturatorPreviewArea');
  const uploadArea = document.getElementById('desaturatorUploadArea');
  const downloadBtn = document.getElementById('downloadBtn');

  if (fileInput) fileInput.value = '';
  if (previewArea) previewArea.style.display = 'none';
  if (uploadArea) uploadArea.style.display = 'block';
  if (downloadBtn) downloadBtn.style.display = 'none';

  hideError();
}

// Экспорт функций для глобального доступа (для отладки)
window.AIImageDetector = {
  switchLanguage,
  resetDetector,
  resetDesaturator,
  showError,
  hideError,
};
