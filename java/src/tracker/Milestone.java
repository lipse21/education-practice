package tracker;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/** Базовый класс этапа milestone-плана. Порог приёмки задают наследники. */
public abstract class Milestone {
    private final String name;
    private final LocalDate dueDate;
    private final List<Criterion> criteria = new ArrayList<>();

    protected Milestone(String name, LocalDate dueDate) {
        this.name = name;
        this.dueDate = dueDate;
    }

    public void addCriterion(Criterion criterion) {
        criteria.add(criterion);
    }

    public List<Criterion> getCriteria() {
        return criteria;
    }

    public String getName() {
        return name;
    }

    public LocalDate getDueDate() {
        return dueDate;
    }

    /** Минимальный процент выполненных критериев для приёмки. */
    public abstract double requiredProgress();
}