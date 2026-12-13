package tracker;

import java.time.LocalDate;

/** Финальная сборка для релиза: все критерии. */
public class GoldMilestone extends Milestone {
    public GoldMilestone(String name, LocalDate dueDate) {
        super(name, dueDate);
    }

    @Override
    public double requiredProgress() {
        return 100;
    }
}