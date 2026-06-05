# AI Exam Prep

Локальный сайт для подготовки к экзаменам: случайные билеты, проверка ответа через Gemini, история, статистика, админ-панель, импорт JSON, темы и режим экзамена.

## Структура проекта

```text
ai-exam-prep/
  app/
    main.py
    config.py
    database.py
    models.py
    schemas.py
    routers/
      admin.py
      history.py
      tickets.py
    services/
      ai_checker.py
      ticket_store.py
    static/
      css/styles.css
      js/app.js
      js/admin.js
      js/history.js
      index.html
      admin.html
      history.html
  data/
    tickets.json
    tickets.example.json
  .env.example
  requirements.txt
  README.md
```

## Установка

Требуется Python 3.10 или новее.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Установите зависимости:

```bash
pip install -r requirements.txt
```

Создайте конфигурацию:

```bash
copy .env.example .env
```

На macOS/Linux:

```bash
cp .env.example .env
```

## Gemini API

1. Откройте Google AI Studio: `https://aistudio.google.com/app/apikey`.
2. Создайте API key.
3. Вставьте ключ в `.env`:

```env
GEMINI_API_KEY=ваш_ключ
GEMINI_MODEL=gemini-2.5-flash
DATABASE_URL=sqlite:///./exam_prep.db
```

Если `GEMINI_API_KEY` пустой, проект запускается в demo-режиме и проверяет ответы локальным алгоритмом. Если Gemini недоступен, ключ неверный или превышена квота, backend автоматически переключается на demo-проверку, а интерфейс продолжает работать.

Бесплатная квота Gemini ограничена и может меняться. При частых проверках возможны ошибки квоты или временные ограничения скорости; в этом случае приложение сохранит работоспособность через fallback.

## Запуск

```bash
python -m uvicorn app.main:app --reload
```

Откройте сайт:

```text
http://127.0.0.1:8000
```

Страницы:

- Главная: `http://127.0.0.1:8000`
- История: `http://127.0.0.1:8000/history`
- Админ-панель: `http://127.0.0.1:8000/admin`

## Хранение и импорт билетов

Все билеты хранятся в `data/tickets.json`. Пример лежит в `data/tickets.example.json`. Его можно импортировать через админ-панель или API:

```bash
curl -X POST http://127.0.0.1:8000/api/admin/tickets/import \
  -H "Content-Type: application/json" \
  --data-binary @data/tickets.example.json
```

Формат JSON:

```json
[
  {
    "number": 1,
    "topic": "Python",
    "question": "Что такое список в Python?",
    "reference_answer": "Список - изменяемая упорядоченная коллекция элементов."
  }
]
```

## Проверка ответов

Gemini получает вопрос, эталонный ответ и ответ студента. Модель возвращает JSON:

```json
{
  "score": 0,
  "strengths": [],
  "mistakes": [],
  "feedback": ""
}
```

Backend адаптирует этот формат под существующий frontend:

- `score` Gemini 0..10 преобразуется в `score` 0..100.
- `mistakes` отображаются как ошибки.
- `feedback` отображается как рекомендация и итоговый комментарий.
- `strengths` добавляются в итоговый комментарий.

## Примечания

- База SQLite создается автоматически в файле `exam_prep.db` и хранит историю результатов.
- При первом запуске приложение создает `data/tickets.json` из `data/tickets.example.json`, если файл билетов отсутствует.
- Режим обучения показывает эталонный ответ после проверки.
- Режим экзамена скрывает эталонный ответ.
