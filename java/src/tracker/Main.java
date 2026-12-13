package tracker;

import java.time.LocalDate;
import java.util.List;
import java.util.Locale;

/** Демонстрационный сценарий: те же данные, что в data/sample_data.json. */
public class Main {
    public static void main(String[] args) {
        Publisher publisher = new Publisher("Северный ветер");
        Project project = new Project("Звёздный курьер", publisher, LocalDate.of(2026, 8, 15));
        LocalDate today = LocalDate.of(2026, 12, 13);

        Milestone alpha = new AlphaMilestone("Alpha", LocalDate.of(2026, 10, 1));
        Criterion a1 = new Criterion("Игровой цикл запускается без ошибок", true);
        Criterion a2 = new Criterion("Управление персонажем реализовано", false);
        Criterion a3 = new Criterion("Первый уровень проходим", false);
        Criterion a4 = new Criterion("Сохранение прогресса работает", false);
        Criterion a5 = new Criterion("Базовый UI готов", false);
        alpha.addCriterion(a1);
        alpha.addCriterion(a2);
        alpha.addCriterion(a3);
        alpha.addCriterion(a4);
        alpha.addCriterion(a5);

        Milestone beta = new BetaMilestone("Beta", LocalDate.of(2026, 11, 15));
        Criterion b1 = new Criterion("Все уровни доступны", true);
        Criterion b2 = new Criterion("Баланс сложности настроен", false);
        Criterion b3 = new Criterion("Звук и музыка подключены", false);
        Criterion b4 = new Criterion("Локализация RU/EN выполнена", false);
        Criterion b5 = new Criterion("Стабильные 30 FPS на целевых устройствах", false);
        Criterion b6 = new Criterion("Критические баги закрыты", true);
        beta.addCriterion(b1);
        beta.addCriterion(b2);
        beta.addCriterion(b3);
        beta.addCriterion(b4);
        beta.addCriterion(b5);
        beta.addCriterion(b6);

        Milestone gold = new GoldMilestone("Gold", LocalDate.of(2026, 12, 10));
        Criterion g1 = new Criterion("Все критерии Beta выполнены", true);
        Criterion g2 = new Criterion("Производительность на целевых платформах подтверждена", true);
        Criterion g3 = new Criterion("Локализация проверена носителем языка", false);
        Criterion g4 = new Criterion("Страницы магазинов подготовлены", false);
        Criterion g5 = new Criterion("Финальный трейлер готов", false);
        Criterion g6 = new Criterion("Документация передана издателю", false);
        gold.addCriterion(g1);
        gold.addCriterion(g2);
        gold.addCriterion(g3);
        gold.addCriterion(g4);
        gold.addCriterion(g5);
        gold.addCriterion(g6);

        project.addMilestone(alpha);
        project.addMilestone(beta);
        project.addMilestone(gold);

        Build v01 = new Build("0.1", LocalDate.of(2026, 9, 28), alpha);
        v01.setResult(a1, true);
        v01.setResult(a2, true);
        v01.setResult(a3, true);
        v01.setResult(a4, false);
        v01.setResult(a5, true);

        Build v05 = new Build("0.5", LocalDate.of(2026, 11, 10), beta);
        v05.setResult(b1, true);
        v05.setResult(b2, true);
        v05.setResult(b3, true);
        v05.setResult(b4, false);
        v05.setResult(b5, false);
        v05.setResult(b6, true);

        Build v06 = new Build("0.6", LocalDate.of(2026, 11, 20), beta);
        v06.setResult(b1, true);
        v06.setResult(b2, true);
        v06.setResult(b3, true);
        v06.setResult(b4, true);
        v06.setResult(b5, true);
        v06.setResult(b6, true);

        Build v09 = new Build("0.9", LocalDate.of(2026, 12, 8), gold);
        v09.setResult(g1, true);
        v09.setResult(g2, false);
        v09.setResult(g3, true);
        v09.setResult(g4, true);
        v09.setResult(g5, true);
        v09.setResult(g6, true);

        project.addBuild(v01);
        project.addBuild(v05);
        project.addBuild(v06);
        project.addBuild(v09);

        System.out.println("=== Прогресс milestone по последним сборкам ===");
        for (Milestone m : project.getMilestones()) {
            System.out.println(String.format(Locale.US, "%s: %.1f%% (порог %.0f%%)",
                    m.getName(), project.progress(m), m.requiredProgress()));
        }

        System.out.println();
        System.out.println("=== Решения о приёмке сборок ===");
        for (Build b : project.getBuilds()) {
            AcceptanceResult r = publisher.accept(b);
            System.out.println("Сборка " + b.getVersion() + " ("
                    + b.getMilestone().getName() + "): " + r.decision());
            for (String reason : r.getReasons()) {
                System.out.println("  причина: " + reason);
            }
        }

        System.out.println();
        System.out.println("=== Просроченные milestone на " + today + " ===");
        List<String> overdue = project.overdue(today);
        System.out.println(overdue.isEmpty() ? "нет" : String.join(", ", overdue));

        System.out.println();
        System.out.println("=== Отчёт для издателя ===");
        System.out.println(project.report(today));
    }
}