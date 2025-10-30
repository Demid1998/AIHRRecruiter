# AI HR Recruiter

Автоматизированная система рекрутинга с AI агентами, Telegram ботом и веб-интерфейсом для HR.

## 🎯 Основные возможности

### Для кандидатов (Telegram бот)
- Прохождение интервью через Telegram
- Загрузка резюме (PDF/DOCX)
- Адаптивные вопросы на основе предыдущих ответов
- Автоматическая обработка с помощью AI

### Для HR (Веб-панель)
- Просмотр списка кандидатов с фильтрами
- Детальные профили с AI оценками
- Просмотр транскриптов интервью
- Приглашение на собеседование с автоматическим созданием событий в Google Calendar
- Отправка email уведомлений

### AI Агенты
- **ResumeParserAgent** - парсинг резюме
- **InterviewAgent** - проведение интервью
- **TechnicalEvaluatorAgent** - оценка hard skills
- **CultureFitAgent** - оценка soft skills
- **ReportGeneratorAgent** - генерация финального отчета
- **SupervisorAgent** - оркестрация всех агентов

## 🚀 Быстрый старт

### 1. Настройка переменных окружения

Добавьте следующие секреты в Replit Secrets:

```bash
OPENAI_API_KEY=your_openai_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
JWT_SECRET_KEY=your_random_secret_key

# Опционально для email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### 2. Получение Telegram Bot Token

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте токен и добавьте в Secrets как `TELEGRAM_BOT_TOKEN`

### 3. Запуск приложения

Приложение запускается автоматически! Просто откройте веб-интерфейс.

### 4. Вход в систему

**Тестовый аккаунт:**
- Email: `hr@company.com`
- Пароль: `password123`

## 📱 Использование Telegram бота

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Выберите вакансию
4. Загрузите резюме (или пропустите)
5. Ответьте на вопросы интервью
6. Дождитесь обработки AI

## 🏗️ Архитектура

### Backend (Python FastAPI)
```
backend/
├── app/
│   ├── agents/          # AI агенты (LangGraph)
│   ├── api/             # REST API endpoints
│   ├── models/          # SQLAlchemy модели
│   ├── services/        # Сервисы (auth, email, calendar)
│   ├── telegram_bot.py  # Telegram бот (aiogram)
│   └── config.py        # Конфигурация
└── main.py              # FastAPI приложение
```

### Frontend (React + TypeScript)
```
client/
└── src/
    ├── pages/           # Страницы (Login, Dashboard, CandidateDetail)
    ├── services/        # API клиент
    └── App.tsx          # Главный компонент
```

### База данных (PostgreSQL)
- `users` - HR пользователи
- `candidates` - кандидаты
- `emails_log` - лог отправленных писем
- `calendar_tokens` - OAuth токены для календаря
- `audit_logs` - аудит действий

## 🔌 API Endpoints

### Авторизация
- `POST /api/auth/login` - вход в систему
- `POST /api/auth/register` - регистрация HR пользователя

### Кандидаты
- `GET /api/candidates` - список кандидатов
- `GET /api/candidates/{id}` - детали кандидата
- `POST /api/candidates/{id}/invite` - пригласить на интервью
- `POST /api/candidates/{id}/reject` - отклонить кандидата
- `PATCH /api/candidates/{id}/status` - обновить статус

## 🔒 Безопасность

- JWT авторизация для API
- Защита от prompt injection
- Валидация всех входных данных
- Санитизация текста резюме
- RBAC (Role-Based Access Control)

## 📧 Email интеграция

Система отправляет автоматические письма:
- Подтверждение получения резюме
- Приглашение на интервью
- Отказ с рекомендациями

## 📅 Google Calendar интеграция

- Автоматическое создание событий
- Google Meet ссылки
- Приглашение кандидатов

## 🛠️ Технологии

**Backend:**
- FastAPI - веб-фреймворк
- SQLAlchemy - ORM
- PostgreSQL - база данных
- aiogram - Telegram бот
- OpenAI GPT-4 - AI модель
- LangGraph - оркестрация агентов

**Frontend:**
- React 18 + TypeScript
- Vite - сборщик
- Tailwind CSS - стили
- React Query - управление состоянием
- React Router - навигация

## 📝 Создание нового HR пользователя

Используйте API endpoint:

```bash
curl -X POST /api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newhr@company.com",
    "password": "yourpassword",
    "name": "New HR Manager",
    "role": "hr"
  }'
```

## 🐛 Отладка

### Проверка логов backend
Логи FastAPI и Telegram бота доступны в консоли Replit.

### Проверка базы данных
Используйте Database панель в Replit для просмотра таблиц.

### Проверка API
Swagger документация доступна по адресу: `/docs`

## 📚 Дополнительные ресурсы

- [FastAPI документация](https://fastapi.tiangolo.com/)
- [aiogram документация](https://docs.aiogram.dev/)
- [OpenAI API](https://platform.openai.com/docs/)
- [LangGraph](https://python.langchain.com/docs/langgraph)

## 🎯 Roadmap

- [ ] Интеграция с Microsoft Outlook Calendar
- [ ] Шифрование PII данных
- [ ] S3/MinIO для хранения резюме
- [ ] Расширенная аналитика и дашборды
- [ ] Webhook для календаря
- [ ] Полный audit logging
- [ ] Docker контейнеризация
- [ ] CI/CD pipeline

## 📄 Лицензия

MIT License

## 👥 Автор

Создано на основе PRD AI-HR Recruiter версия 1.4-extended
