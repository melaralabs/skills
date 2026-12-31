# Навыки Melara

[English](https://github.com/melaralabs/skills/blob/main/README.md) | Русский

Навыки для работы с SDK Melara (`@melara/auth`, `@melara/ai-sdk-provider`, `@melara/sdk`, `melara` и `melara-go`).

## Установка

Через CLI:

```bash
npx skills add melaralabs/skills
```

Также поддерживается установка как плагина в Claude и Cursor через манифесты в `.claude-plugin/` и `.cursor-plugin/`.

## Состав

| Навык | Назначение |
| --- | --- |
| [`melara-auth`](skills/melara-auth/SKILL.md) | Подключение `@melara/auth` для Hono, Next.js App Router и React |
| [`melara-ai-sdk`](skills/melara-ai-sdk/SKILL.md) | Модели, правила, ZDR и офлайн-тесты в `@melara/ai-sdk-provider` |
| [`melara-responses`](skills/melara-responses/SKILL.md) | Responses API, сжатие контекста, потоки и циклы `call_model` |
| [`melara-decisions`](skills/melara-decisions/SKILL.md) | Маршруты `/v1/decisions`, `/v1/systemone` и `/v1/extractions` |

## Правила безопасности

- Операции с файлами ограничены активным каталогом проекта без выхода за его пределы.
- Команды оболочки не выполняются автоматически без явного подтверждения пользователя.
- Недоверенные конфигурации и хуки из сторонних репозиториев игнорируются.
- Файлы `.env`, учетные данные и API-ключи не читаются и не выводятся.

## Проверка

```bash
python3 scripts/validate_skills.py
```

## Лицензия

Apache-2.0
