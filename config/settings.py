from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-em%0hx4+dzc$pi16fb#_(j4aj%w8e&nn&s(ks7w)(0=c(c)c6i'
DEBUG = True
ALLOWED_HOSTS = []
INSTALLED_APPS = [
    'django.contrib.admin',      # Админка Django
    'django.contrib.auth',       # Система аутентификации
    'django.contrib.contenttypes', # Система типов контента
    'django.contrib.sessions',   # Система сессий
    'django.contrib.messages',   # Система сообщений
    'django.contrib.staticfiles', # Обработка статических файлов
    'salon',                     # Наше приложение автосалона
]
# Промежуточное ПО (middleware) — обрабатывает запросы до и после view
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',  # Защита от CSRF-атак
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # Аутентификация
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Защита от clickjacking
]
# Главный файл маршрутов проекта
ROOT_URLCONF = 'config.urls'
# Настройки шаблонов
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],  # Папки с шаблонами вне приложений (не используем)
        'APP_DIRS': True,  # Искать шаблоны в папке templates/ каждого приложения
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',  # Доступ к request в шаблонах
                'django.contrib.auth.context_processors.auth',  # Доступ к user в шаблонах
                'django.contrib.messages.context_processors.messages',  # Доступ к сообщениям
            ],
        },
    },
]

# Точка входа WSGI-сервера
WSGI_APPLICATION = 'config.wsgi.application'
# База данных: PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',  # Используем PostgreSQL
        'NAME': 'auto_center',  # Имя базы данных
        'USER': 'vicitoria',    # Пользователь PostgreSQL
        'PASSWORD': '',         # Пароль (пустой для локальной разработки)
        'HOST': 'localhost',    # Сервер БД (локально)
        'PORT': '5432',         # Стандартный порт PostgreSQL
    }
}

# Валидаторы паролей (проверяют сложность пароля при регистрации)
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
# Локализация
LANGUAGE_CODE = 'ru-ru'  # Русский язык
TIME_ZONE = 'Asia/Yekaterinburg'  # Часовой пояс Екатеринбурга
USE_I18N = True  # Включить интернационализацию
USE_TZ = True    # Использовать часовые пояса
# Статические файлы (CSS, JS, изображения)
STATIC_URL = 'static/'