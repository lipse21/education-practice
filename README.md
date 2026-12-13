# Система учёта milestone-сборок и приёмки игры издателем

Учебный проект по учебной практике (РТУ МИРЭА, ИКБО-22-24, 2026).
Тема: «Разработка игр по заказу внешнего издателя».

Система автоматизирует часть бизнес-процесса контрактной разработки игры:
учёт проектов, milestone-планов (Alpha / Beta / Gold), сборок, критериев
приёмки и решений издателя.

## Состав

- `data/sample_data.json` — демонстрационные данные (проект, milestone, сборки, критерии).
- `python/` — процедурная реализация на Python (аналитический этап).
- `python/tests/` — тесты (unittest).
- `java/` — объектно-ориентированная реализация на Java (организационный этап).
- `sql/` — физическая модель данных PostgreSQL: схема, данные, запросы (проектный этап).
- `docs/` — диаграммы и материалы отчёта.

## Запуск

Python (3.10+):

```
python python/main.py
python -m unittest discover -s python/tests -v
```

Java (8+):

```
javac -encoding UTF-8 -d java/out java/src/tracker/*.java
java -cp java/out tracker.Main
```

SQL: выполнять скрипты в DBeaver / pgAdmin по порядку:
`sql/01_schema.sql`, `sql/02_data.sql`, `sql/03_queries.sql`.