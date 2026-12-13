-- Аналитические запросы. Расчётная дата отчёта: 2026-12-13.
SET search_path TO milestone_acceptance;

-- Запрос 1. Прогресс milestone по последней сборке.
SELECT m.name AS milestone,
       count(*) FILTER (WHERE bc.is_met) AS met,
       count(*) AS total,
       round(100.0 * count(*) FILTER (WHERE bc.is_met) / count(*), 1) AS progress_pct,
       m.required_progress AS threshold_pct
FROM milestone m
JOIN build b ON b.milestone_id = m.id
JOIN build_criterion bc ON bc.build_id = b.id
WHERE b.build_date = (SELECT max(b2.build_date) FROM build b2 WHERE b2.milestone_id = m.id)
GROUP BY m.id, m.name, m.required_progress
ORDER BY m.id;

-- Запрос 2. Сборки, готовые к приёмке: порог достигнут и обязательные критерии выполнены.
SELECT b.version,
       m.name AS milestone,
       round(100.0 * count(*) FILTER (WHERE bc.is_met) / count(*), 1) AS progress_pct
FROM build b
JOIN milestone m ON m.id = b.milestone_id
JOIN build_criterion bc ON bc.build_id = b.id
JOIN criterion c ON c.id = bc.criterion_id
GROUP BY b.id, b.version, m.name, m.required_progress
HAVING round(100.0 * count(*) FILTER (WHERE bc.is_met) / count(*), 1) >= m.required_progress
   AND bool_and(bc.is_met OR NOT c.is_critical)
ORDER BY b.id;

-- Запрос 3. Просроченные milestone на расчётную дату.
SELECT m.name, m.due_date, m.status
FROM milestone m
WHERE m.due_date < DATE '2026-12-13'
  AND m.status <> 'accepted'
ORDER BY m.due_date;

-- Запрос 4. Журнал решений издателя о приёмке.
SELECT b.version,
       m.name AS milestone,
       a.decision,
       a.accepted_at::date AS decision_date,
       a.comment
FROM acceptance a
JOIN build b ON b.id = a.build_id
JOIN milestone m ON m.id = b.milestone_id
ORDER BY a.accepted_at;