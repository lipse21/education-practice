package tracker;

import java.time.LocalDate;

/** То, что умеет формировать текстовый отчёт. */
public interface Reportable {
    String report(LocalDate today);
}