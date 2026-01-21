# 🏰 Seneshal Telegram Bot

Telegram-бот для лидогенерации бутик-отеля Seneshal (свадебные мероприятия).

## 📋 Возможности

- **Приветственная воронка**: Видео + фото + программа лояльности
- **Две ветки пользователей**: Невеста / Организатор
- **Форма заявки**: Сбор данных с валидацией
- **Anti-spam**: Ограничение частоты отправки заявок
- **Два режима работы**: MVP (без БД) и Production (PostgreSQL)
- **Docker**: Полная контейнеризация

## 🏗️ Архитектура

```
seneshal_tg_bot/
├── app/
│   ├── main.py              # Точка входа
│   ├── config.py            # Конфигурация (pydantic-settings)
│   ├── bot.py               # Инициализация бота
│   ├── states.py            # FSM состояния
│   ├── routers/             # Обработчики команд/callback
│   │   ├── start.py         # /start и welcome messages
│   │   ├── role.py          # Выбор роли
│   │   ├── bride.py         # Ветка невесты
│   │   ├── organizer.py     # Ветка организатора
│   │   └── lead_form.py     # Форма заявки
│   ├── services/            # Бизнес-логика
│   │   ├── anti_spam.py     # Anti-spam сервис
│   │   ├── lead_sender.py   # Отправка заявок менеджеру
│   │   └── validators.py    # Валидация ввода
│   ├── storage/             # Хранилище данных
│   │   ├── mvp_storage.py   # In-memory storage
│   │   └── pg_storage.py    # PostgreSQL storage
│   └── content/             # Контент бота
│       └── content.yaml     # Тексты и кнопки
├── assets/                  # Медиа-файлы
├── docker-compose.yml       # Production с PostgreSQL
├── docker-compose.mvp.yml   # MVP без БД
├── Dockerfile
├── requirements.txt
├── init.sql                 # SQL для инициализации БД
└── env.example              # Пример .env файла
```

## ⚡ Быстрый старт

### 1. Клонирование и настройка

```bash
# Клонировать репозиторий
cd seneshal_tg_bot

# Скопировать пример конфигурации
cp env.example .env

# Отредактировать .env файл
nano .env
```

### 2. Обязательные переменные окружения

```env
# Telegram Bot Token (получить у @BotFather)
BOT_TOKEN=your_bot_token_here

# Chat ID менеджера для получения заявок
# (узнать можно через @userinfobot или @getmyid_bot)
MANAGER_CHAT_ID=123456789

# Telegram URL менеджера
MANAGER_TELEGRAM_URL=https://t.me/your_manager

# Ссылка на Google Sheets календарь
CALENDAR_URL=https://docs.google.com/spreadsheets/d/your_id

# Ссылка на файл программы лояльности
LOYALTY_PROGRAM_URL=https://drive.google.com/file/d/your_id
```

### 3. Добавление медиа-файлов

Положите файлы в папку `assets/`:
- `welcome_video.mp4` - Приветственное видео
- `loyalty_photo.jpg` - Фото для программы лояльности

> ⚠️ Если файлы отсутствуют, бот отправит сообщение без медиа.

## 🚀 Запуск

### Локальный запуск (разработка)

```bash
# Установить зависимости
pip install -r requirements.txt

# Запустить бота
python -m app.main
```

### Docker (MVP режим - без БД)

```bash
# Собрать и запустить
docker-compose -f docker-compose.mvp.yml up --build

# В фоне
docker-compose -f docker-compose.mvp.yml up -d --build

# Логи
docker-compose -f docker-compose.mvp.yml logs -f
```

### Docker (Production режим - с PostgreSQL)

```bash
# Установить MODE=prod в .env файле
echo "MODE=prod" >> .env

# Задать пароль PostgreSQL
echo "POSTGRES_PASSWORD=your_secure_password" >> .env

# Собрать и запустить
docker-compose up --build -d

# Логи
docker-compose logs -f bot
```

## ⚙️ Конфигурация

### Все переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `BOT_TOKEN` | Токен Telegram бота | **обязательно** |
| `MANAGER_CHAT_ID` | Chat ID для отправки заявок | **обязательно** |
| `MANAGER_TELEGRAM_URL` | URL менеджера в Telegram | `https://t.me/seneshal_manager` |
| `CALENDAR_URL` | URL Google Sheets календаря | из ТЗ |
| `LOYALTY_PROGRAM_URL` | URL файла программы лояльности | - |
| `PRESENTATION_URL` | URL презентации/условий | - |
| `MODE` | Режим работы: `mvp` или `prod` | `mvp` |
| `POSTGRES_HOST` | Хост PostgreSQL | `postgres` |
| `POSTGRES_PORT` | Порт PostgreSQL | `5432` |
| `POSTGRES_USER` | Пользователь PostgreSQL | `seneshal` |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL | - |
| `POSTGRES_DB` | База данных PostgreSQL | `seneshal_bot` |
| `ANTI_SPAM_INTERVAL_SECONDS` | Интервал между заявками (сек) | `300` |
| `LOG_LEVEL` | Уровень логирования | `INFO` |

### Как узнать MANAGER_CHAT_ID

1. Для личной переписки:
   - Напишите боту @userinfobot или @getmyid_bot
   - Он покажет ваш ID

2. Для группы:
   - Добавьте бота @getmyid_bot в группу
   - Он покажет ID группы (начинается с `-`)

## 📝 Изменение контента

Все тексты и кнопки находятся в файле `app/content/content.yaml`.

### Структура:

```yaml
welcome:
  message_1:
    text: "Текст первого сообщения..."
    media_file: assets/welcome_video.mp4
    buttons:
      - text: "Кнопка"
        url: "https://..."

role_selection:
  question: "Вопрос выбора роли..."
  buttons:
    bride: "👰 Невесты"
    organizer: "🤵 Организатора"
```

### Динамические ссылки

Для кнопок с URL из переменных окружения используйте `url_env`:

```yaml
buttons:
  - text: "📅 Календарь"
    url_env: CALENDAR_URL  # Берётся из .env
```

## ✅ Чеклист проверки работы бота (по ТЗ)

### Общие сообщения (для всех)
1. [ ] Бот отвечает на `/start`
2. [ ] **Сообщение 1**: Видео + текст о Seneshal + кнопки "Ознакомиться с условиями" и "Узнать подробности через менеджера"
3. [ ] **Сообщение 2**: Фото + текст о программе лояльности + кнопка "Программа лояльности для молодожёнов"
4. [ ] **Сообщение 3**: Вопрос "Вы обращаетесь от лица:" + кнопки "Невесты" / "Организатора"

### Ветка НЕВЕСТЫ
5. [ ] Вопрос "Есть ли у Вас свадебный организатор?"
6. [ ] Кнопка "Помощь с выбором" — **ссылка** на менеджера
7. [ ] Кнопка "Есть организатор агентства" — продолжает диалог
8. [ ] **Сообщение 4**: Календарь + кнопки "Календарь свободных дат" и "Узнать подробности через менеджера"
9. [ ] **Сообщение 5**: Приглашение на просмотр + кнопка "Записаться на просмотр"
10. [ ] Форма собирает: имя, телефон, дату свадьбы, комментарий
11. [ ] Валидация телефона (10+ цифр)
12. [ ] Можно пропустить дату и комментарий
13. [ ] Подтверждение + кнопка "Отправить данные менеджеру"
14. [ ] Заявка отправляется в MANAGER_CHAT_ID
15. [ ] Ответ: "Благодарим Вас за заинтересованность. Менеджер свяжется..."

### Ветка ОРГАНИЗАТОРА
16. [ ] Текст: "Благодарим за обращение... представитель сможет узнать все подробности..."
17. [ ] Кнопка "Узнать условия работы с площадкой" — **ссылка** на менеджера
18. [ ] Кнопка "Календарь свободных дат" — **ссылка** на Google Sheets
19. [ ] Кнопка "Записаться на просмотр" — **ссылка** на менеджера (НЕ форма!)

### Общее
20. [ ] Anti-spam: не чаще 1 раза в 5 минут
21. [ ] Кнопка "Назад к выбору роли" работает везде

## 🔧 Разработка

### Запуск тестов

```bash
# Установить dev зависимости
pip install pytest pytest-asyncio

# Запустить тесты
pytest tests/
```

### Структура тестов

```python
# tests/test_validators.py
from app.services.validators import validate_phone

def test_valid_phone():
    valid, result = validate_phone("+79001234567")
    assert valid is True
    assert result == "+79001234567"

def test_invalid_phone_short():
    valid, result = validate_phone("123")
    assert valid is False
```

## 📊 База данных (MODE=prod)

### Таблица leads

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | SERIAL | Первичный ключ |
| user_id | BIGINT | Telegram ID пользователя |
| username | VARCHAR(255) | Username пользователя |
| name | VARCHAR(255) | Имя |
| phone | VARCHAR(50) | Телефон |
| wedding_date | VARCHAR(100) | Дата свадьбы |
| comment | TEXT | Комментарий |
| role | VARCHAR(50) | Роль (Невеста/Организатор) |
| created_at | TIMESTAMP | Время создания |

### Подключение к БД

```bash
# Через docker-compose
docker-compose exec postgres psql -U seneshal -d seneshal_bot

# SQL запросы
SELECT * FROM leads ORDER BY created_at DESC LIMIT 10;
```

## 🐛 Troubleshooting

### Бот не отвечает

1. Проверьте токен: `BOT_TOKEN` в `.env`
2. Проверьте логи: `docker-compose logs -f bot`
3. Убедитесь, что бот запущен: `docker-compose ps`

### Заявки не приходят менеджеру

1. Проверьте `MANAGER_CHAT_ID`
2. Убедитесь, что бот добавлен в группу (если это группа)
3. Проверьте логи на ошибки отправки

### Ошибка подключения к PostgreSQL

1. Убедитесь, что `MODE=prod`
2. Проверьте настройки PostgreSQL в `.env`
3. Дождитесь запуска БД: `docker-compose logs postgres`

## 📄 Лицензия

MIT License

## 👨‍💻 Контакты

Разработано для бутик-отеля Seneshal.

