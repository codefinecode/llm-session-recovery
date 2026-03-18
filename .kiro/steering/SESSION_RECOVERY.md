---
inclusion: always
---

# SESSION RECOVERY - Восстановление после обрывов

**Last Updated**: 2026-03-18  
**Status**: КРИТИЧЕСКИЙ ПРОТОКОЛ  

---

## АВТОМАТИЗАЦИЯ ЧЕРЕЗ HOOKS

**prompt-history-logger.kiro.hook** (runCommand, promptSubmit):
- `dev/prompt_logger.py` читает `USER_PROMPT` env var → пишет в `dev/temp/YYYY_MM_DD__PROMPT_HISTORY.md`

**session-tasks-reminder.kiro.hook** (askAgent, promptSubmit):
- Обновляет `dev/temp/CURRENT_SESSION_TASKS.md`, переносит [x] задачи в SESSION_COMPLETED

**При обрыве**: хуки не сработали → агент читает файлы самостоятельно.

---

## СТРУКТУРА ФАЙЛОВ

```
dev/temp/
├── CURRENT_SESSION_TASKS.md          ← активная сессия (50-150 строк)
├── YYYY_MM_DD__PROMPT_HISTORY.md     ← история промптов (по дате)
├── YYYY_MM_DD__SESSION_COMPLETED.md  ← завершённые задачи (по дате)
└── [артефакты]                       ← дизайны, отчёты, исследования
```

Файлы живут в `dev/temp/` напрямую (без датированных подпапок).  
При смене задачи — перезаписать `CURRENT_SESSION_TASKS.md`. Старые PROMPT_HISTORY и SESSION_COMPLETED остаются как архив.

---

## ПОИСК АКТИВНОЙ СЕССИИ

1. Читать `dev/temp/CURRENT_SESSION_TASKS.md` → проверить Status
2. Если Status != COMPLETED → активная сессия, продолжать
3. Если файл отсутствует или COMPLETED → анализировать промпт:
   - Тривиальный → выполнить без файла
   - Сложный / spec → создать `dev/temp/CURRENT_SESSION_TASKS.md` с Status: PLANNING

---

## СТАТУСНАЯ МАШИНА

**PLANNING** → парсить промпт → PARSED INTENT → Status: IN_PROGRESS → начать работу (без вопросов)

**IN_PROGRESS** → найти первую [ ] задачу → выполнить → [x] → следующая

**BLOCKED** → объяснить причину → задать один вопрос → ждать → IN_PROGRESS  
Причины: PAID_API_POLICY, неоднозначность, критическая ошибка

**COMPLETED** → перенести всё в SESSION_COMPLETED → обновить spec tasks.md → спросить "Что дальше?"

---

## СТРУКТУРА CURRENT_SESSION_TASKS.MD

```markdown
# Session Tasks - YYYY-MM-DD [Brief Goal]

**Status**: PLANNING | IN_PROGRESS | BLOCKED | COMPLETED  
**Spec**: .kiro/specs/[spec-name]/ (if applicable)  

## PARSED INTENT
- Action: [что делать]
- Spec: [какой spec]

## ACTIVE TASKS

- [ ] 1. [Task]
  - [ ] 1.1 [Subtask] — File: `path/to/file.go:line`
  - [x] 1.2 [Completed]

## Quick Context
[2-3 предложения о текущей работе]

---
**Full history**: dev/temp/YYYY_MM_DD__SESSION_COMPLETED.md  
**Prompt history**: dev/temp/YYYY_MM_DD__PROMPT_HISTORY.md
```

---

## CHECKPOINT ПРАВИЛА

**Checkpoint** = fsWrite, fsAppend, strReplace, компиляция, тест

После каждого checkpoint → [x] в CURRENT_SESSION_TASKS.md немедленно.  
Задача завершена полностью → переместить в SESSION_COMPLETED + обновить spec tasks.md.

---

## SIDE TASKS

Промпт про другую работу при IN_PROGRESS → вставить перед основными задачами, не перезаписывать файл.  
Нумерация: `0.1`, `0.2`, `0.3` ... — сколько угодно side tasks, основные (1, 2, 3...) не трогать.

```markdown
- [x] 0.1 Fix config (side task)
- [x] 0.2 Update steering (side task)
- [ ] 1. Write property tests (main task, IN_PROGRESS)
```

---

## ИНТЕГРАЦИЯ СО SPEC TASKS

- **Spec tasks.md** = источник истины (ЧТО делать)
- **CURRENT_SESSION_TASKS** = рабочий инструмент (КАК делать)
- Отмечать [x] в обоих: spec tasks.md первым, потом session

---

## МАНТРЫ

**"ПРОМПТ → ИСТОРИЯ → ПЛАНИРОВАНИЕ → РАБОТА"**  
**"НЕТ ВОПРОСОВ ЕСЛИ ЕСТЬ SPEC TASK"**  
**"СТАТУСНАЯ МАШИНА = ДЕТЕРМИНИЗМ"**  
**"CURRENT = ТОЛЬКО АКТИВНОЕ (50-150 строк)"**  
**"IN_PROGRESS = НЕ ПЕРЕЗАПИСЫВАТЬ, ДОБАВИТЬ SIDE TASK"**  
**"CHECKPOINT = ОБНОВИТЬ [x] НЕМЕДЛЕННО"**
