-- Демонстрационные данные (те же, что в data/sample_data.json).
SET search_path TO milestone_acceptance;

INSERT INTO project (id, name, publisher, contract_date) VALUES
(1, 'Звёздный курьер', 'Северный ветер', DATE '2026-08-15');

INSERT INTO milestone (id, project_id, kind, name, due_date, required_progress, status) VALUES
(1, 1, 'alpha', 'Alpha', DATE '2026-10-01', 50,  'accepted'),
(2, 1, 'beta',  'Beta',  DATE '2026-11-15', 80,  'accepted'),
(3, 1, 'gold',  'Gold',  DATE '2026-12-10', 100, 'in_progress');

INSERT INTO criterion (id, milestone_id, name, is_critical) VALUES
(11, 1, 'Игровой цикл запускается без ошибок', TRUE),
(12, 1, 'Управление персонажем реализовано', FALSE),
(13, 1, 'Первый уровень проходим', FALSE),
(14, 1, 'Сохранение прогресса работает', FALSE),
(15, 1, 'Базовый UI готов', FALSE),
(21, 2, 'Все уровни доступны', TRUE),
(22, 2, 'Баланс сложности настроен', FALSE),
(23, 2, 'Звук и музыка подключены', FALSE),
(24, 2, 'Локализация RU/EN выполнена', FALSE),
(25, 2, 'Стабильные 30 FPS на целевых устройствах', FALSE),
(26, 2, 'Критические баги закрыты', TRUE),
(31, 3, 'Все критерии Beta выполнены', TRUE),
(32, 3, 'Производительность на целевых платформах подтверждена', TRUE),
(33, 3, 'Локализация проверена носителем языка', FALSE),
(34, 3, 'Страницы магазинов подготовлены', FALSE),
(35, 3, 'Финальный трейлер готов', FALSE),
(36, 3, 'Документация передана издателю', FALSE);

INSERT INTO build (id, milestone_id, version, build_date, status) VALUES
(101, 1, '0.1', DATE '2026-09-28', 'accepted'),
(102, 2, '0.5', DATE '2026-11-10', 'rejected'),
(103, 2, '0.6', DATE '2026-11-20', 'accepted'),
(104, 3, '0.9', DATE '2026-12-08', 'rejected');

INSERT INTO build_criterion (build_id, criterion_id, is_met) VALUES
(101, 11, TRUE), (101, 12, TRUE), (101, 13, TRUE), (101, 14, FALSE), (101, 15, TRUE),
(102, 21, TRUE), (102, 22, TRUE), (102, 23, TRUE), (102, 24, FALSE), (102, 25, FALSE), (102, 26, TRUE),
(103, 21, TRUE), (103, 22, TRUE), (103, 23, TRUE), (103, 24, TRUE), (103, 25, TRUE), (103, 26, TRUE),
(104, 31, TRUE), (104, 32, FALSE), (104, 33, TRUE), (104, 34, TRUE), (104, 35, TRUE), (104, 36, TRUE);

INSERT INTO acceptance (build_id, accepted_at, decision, comment) VALUES
(101, TIMESTAMP '2026-09-30 12:00', 'accepted', 'Критерии Alpha выполнены, сборка принята'),
(102, TIMESTAMP '2026-11-12 15:30', 'rejected', 'Прогресс ниже порога Beta, вернуть на доработку'),
(103, TIMESTAMP '2026-11-21 11:00', 'accepted', 'Замечания устранены, сборка принята'),
(104, TIMESTAMP '2026-12-10 17:45', 'rejected', 'Не подтверждена производительность, сборка отклонена');