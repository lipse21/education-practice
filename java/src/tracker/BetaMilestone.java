package tracker;

import java.time.LocalDate;

/** Сборка полной готовности: не менее 80% критериев. */
public class BetaMilestone extends Milestone {
    public BetaMilestone(String name, LocalDate dueDate) {
        super(name, dueDate);
    }

    @Override
    public double requiredProgress() {
        return 80;
    }
}