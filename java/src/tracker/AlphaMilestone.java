package tracker;

import java.time.LocalDate;

/** Промежуточная сборка: достаточно половины критериев. */
public class AlphaMilestone extends Milestone {
    public AlphaMilestone(String name, LocalDate dueDate) {
        super(name, dueDate);
    }

    @Override
    public double requiredProgress() {
        return 50;
    }
}