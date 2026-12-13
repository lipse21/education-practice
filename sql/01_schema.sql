-- Физическая модель данных: учёт milestone-сборок и приёмки игры издателем.
-- Выполнять в DBeaver в базе postgres (создаётся отдельная схема).

CREATE SCHEMA IF NOT EXISTS milestone_acceptance;
SET search_path TO milestone_acceptance;

-- Повторный запуск скрипта пересоздаёт таблицы начисто.
DROP TABLE IF EXISTS acceptance CASCADE;
DROP TABLE IF EXISTS build_criterion CASCADE;
DROP TABLE IF EXISTS build CASCADE;
DROP TABLE IF EXISTS criterion CASCADE;
DROP TABLE IF EXISTS milestone CASCADE;
DROP TABLE IF EXISTS project CASCADE;

CREATE TABLE project (
    id            SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    publisher     TEXT NOT NULL,
    contract_date DATE NOT NULL
);
COMMENT ON TABLE project IS 'Проект контрактной разработки игры';

CREATE TABLE milestone (
    id                SERIAL PRIMARY KEY,
    project_id        INT NOT NULL REFERENCES project(id),
    kind              TEXT NOT NULL CHECK (kind IN ('alpha', 'beta', 'gold')),
    name              TEXT NOT NULL,
    due_date          DATE NOT NULL,
    required_progress NUMERIC(5,2) NOT NULL CHECK (required_progress BETWEEN 0 AND 100),
    status            TEXT NOT NULL DEFAULT 'in_progress'
                      CHECK (status IN ('in_progress', 'accepted', 'rework'))
);
COMMENT ON TABLE milestone IS 'Этап milestone-плана (Alpha / Beta / Gold)';

CREATE TABLE criterion (
    id           SERIAL PRIMARY KEY,
    milestone_id INT NOT NULL REFERENCES milestone(id),
    name         TEXT NOT NULL,
    is_critical  BOOLEAN NOT NULL DEFAULT FALSE
);
COMMENT ON TABLE criterion IS 'Критерий приёмки milestone';

CREATE TABLE build (
    id           SERIAL PRIMARY KEY,
    milestone_id INT NOT NULL REFERENCES milestone(id),
    version      TEXT NOT NULL,
    build_date   DATE NOT NULL,
    status       TEXT NOT NULL DEFAULT 'submitted'
                 CHECK (status IN ('submitted', 'accepted', 'rejected'))
);
COMMENT ON TABLE build IS 'Сборка игры, передаваемая издателю';

CREATE TABLE build_criterion (
    build_id     INT NOT NULL REFERENCES build(id),
    criterion_id INT NOT NULL REFERENCES criterion(id),
    is_met       BOOLEAN NOT NULL,
    PRIMARY KEY (build_id, criterion_id)
);
COMMENT ON TABLE build_criterion IS 'Результат проверки критерия в сборке';

CREATE TABLE acceptance (
    id          SERIAL PRIMARY KEY,
    build_id    INT NOT NULL REFERENCES build(id),
    accepted_at TIMESTAMP NOT NULL DEFAULT now(),
    decision    TEXT NOT NULL CHECK (decision IN ('accepted', 'rejected')),
    comment     TEXT
);
COMMENT ON TABLE acceptance IS 'Решение издателя о приёмке сборки';

CREATE INDEX idx_milestone_project ON milestone(project_id);
CREATE INDEX idx_criterion_milestone ON criterion(milestone_id);
CREATE INDEX idx_build_milestone ON build(milestone_id);
CREATE INDEX idx_build_criterion_criterion ON build_criterion(criterion_id);
CREATE INDEX idx_acceptance_build ON acceptance(build_id);