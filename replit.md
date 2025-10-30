# AI HR Recruiter - Replit Project

## Обзор проекта

AI HR Recruiter - это автоматизированная система для рекрутинга, которая использует AI агенты для оценки кандидатов, Telegram бот для проведения интервью и веб-интерфейс для HR специалистов.

## Текущее состояние (30 октября 2025)

### Реализовано в MVP:
- ✅ FastAPI backend с PostgreSQL базой данных
- ✅ Все таблицы БД: users, candidates, emails_log, calendar_tokens, audit_logs
- ✅ REST API endpoints для управления кандидатами
- ✅ JWT авторизация и RBAC
- ✅ Telegram бот с aiogram для интервью кандидатов
- ✅ 6 AI агентов: SupervisorAgent, ResumeParserAgent, InterviewAgent, TechnicalEvaluatorAgent, CultureFitAgent, ReportGeneratorAgent
- ✅ LangGraph оркестратор для координации агентов
- ✅ Интеграция с OpenAI GPT-4
- ✅ Email сервис с шаблонами
- ✅ Google Calendar интеграция
- ✅ React Admin UI с полным функционалом
- ✅ Базовая защита от prompt-injection

### Архитектурные решения:
- Используется SQLAlchemy ORM вместо сырых SQL запросов
- Pydantic для валидации данных
- Aiogram 3.x для Telegram бота с FSM (Finite State Machine)
- React Query для управления состоянием на фронтенде
- Tailwind CSS для стилизации
- Vite в качестве сборщика фронтенда

### Важные файлы:
- `backend/main.py` - FastAPI приложение
- `backend/app/telegram_bot.py` - Telegram бот
- `backend/app/agents/orchestrator.py` - главный оркестратор AI агентов
- `client/src/pages/DashboardPage.tsx` - главная страница HR панели
- `start.sh` - скрипт запуска (backend + frontend)

## Настройка окружения

### Обязательные секреты (Replit Secrets):
1. `OPENAI_API_KEY` - API ключ OpenAI для AI агентов
2. `TELEGRAM_BOT_TOKEN` - токен Telegram бота
3. `DATABASE_URL` - создается автоматически
4. `JWT_SECRET_KEY` - секрет для JWT токенов

### Опциональные секреты:
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` - для email
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` - для Google Calendar

## Пользовательские предпочтения

Не указаны специфические предпочтения.

## Следующие шаги для расширения:

1. Добавить Microsoft Outlook Calendar интеграцию
2. Реализовать полное шифрование PII данных
3. Добавить S3/MinIO для хранения файлов резюме
4. Расширенная защита от prompt-injection с мониторингом
5. Docker контейнеризация
6. CI/CD pipeline
7. Расширенная аналитика для HR
8. Webhook для синхронизации календаря
9. Полный audit logging всех действий
10. Тестовое покрытие (unit, integration, e2e)

## Структура проекта

```
.
├── backend/               # Python FastAPI backend
│   ├── app/
│   │   ├── agents/       # AI агенты
│   │   ├── api/          # REST API
│   │   ├── models/       # SQLAlchemy модели
│   │   ├── services/     # Сервисы
│   │   └── telegram_bot.py
│   ├── main.py
│   ├── init_db.py
│   └── requirements.txt
├── client/               # React frontend
│   └── src/
│       ├── pages/
│       └── services/
├── package.json
├── vite.config.ts
└── start.sh             # Скрипт запуска
```

## Деплой на Replit

Проект настроен для автоматического запуска на Replit:
1. Workflow запускает `start.sh`
2. Backend стартует на порту 8000
3. Frontend стартует на порту 5000 (проксирует API на 8000)
4. Telegram бот запускается автоматически с backend

## Тестовый аккаунт

- Email: hr@company.com
- Пароль: password123

Создан через `backend/init_db.py`
