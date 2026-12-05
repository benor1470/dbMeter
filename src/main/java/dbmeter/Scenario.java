package dbmeter;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * One unit of load work: the statements of a SQL file executed in order (in one transaction when there are
 * several), timed as a whole. Scenarios are picked at random in proportion to their weight.
 */
final class Scenario {
    final String name;
    final List<BoundSql> statements;
    final int weight;
    final boolean transaction;
    final boolean rollback;
    final ParamSource params;
    final long thinkTimeMs;
    /** When set, the last result set of every execution is compared with it (scenario.<name>.expect.csv). */
    final Expected expected;
    /** scenario.<name>.expect.column: a params column naming each row's own expected CSV (relative to the params file). */
    final String expectColumn;
    final Map<String, Expected> expectedByFile;

    private Scenario(String name, List<BoundSql> statements, int weight, boolean transaction, boolean rollback,
                     ParamSource params, long thinkTimeMs, Expected expected, String expectColumn,
                     Map<String, Expected> expectedByFile) {
        this.name = name;
        this.statements = statements;
        this.weight = weight;
        this.transaction = transaction;
        this.rollback = rollback;
        this.params = params;
        this.thinkTimeMs = thinkTimeMs;
        this.expected = expected;
        this.expectColumn = expectColumn;
        this.expectedByFile = expectedByFile;
    }

    /** The result this execution must return, or null when the scenario is not verified. */
    Expected expectedFor(Row row) {
        if (expectColumn != null && row != null) {
            return expectedByFile.get(row.get(expectColumn));
        }
        return expected;
    }

    boolean verified() {
        return expected != null || expectColumn != null;
    }

    static List<Scenario> fromConfig(Config c, Set<String> only) throws IOException {
        Set<String> wanted = new LinkedHashSet<>(only);
        if (wanted.isEmpty() && c.get("load.scenarios") != null) {
            for (String n : c.get("load.scenarios").split(",")) {
                if (!n.trim().isEmpty()) {
                    wanted.add(n.trim());
                }
            }
        }
        Set<String> defined = c.groupNames("scenario.");
        for (String n : wanted) {
            if (!defined.contains(n)) {
                throw new ConfigException("unknown scenario '" + n + "' (defined: " + defined + ")");
            }
        }
        List<Scenario> list = new ArrayList<>();
        for (String name : defined) {
            String p = "scenario." + name;
            if (!wanted.isEmpty() && !wanted.contains(name)) {
                continue;
            }
            int weight = c.getInt(p + ".weight", 1);
            if (!c.getBool(p + ".enabled", true) || weight <= 0) {
                continue;
            }
            List<BoundSql> statements = new ArrayList<>();
            for (String s : SqlScript.load(c, p)) {
                statements.add(BoundSql.parse(s));
            }
            boolean rollback = c.getBool(p + ".rollback", false);
            boolean tx = rollback || c.getBool(p + ".transaction", statements.size() > 1);
            ParamSource params = null;
            if (c.getPath(p + ".params.file") != null) {
                params = ParamSource.load(c.getPath(p + ".params.file"), c.get(p + ".params.mode", "sequential"));
            }
            for (BoundSql b : statements) {
                for (String col : b.columns()) {
                    if (params == null) {
                        throw new ConfigException(p + ": placeholder :{" + col + "} needs " + p + ".params.file");
                    }
                    if (!params.hasColumn(col)) {
                        throw new ConfigException(p + ": column '" + col + "' not in " + params.file + " " + params.columns);
                    }
                }
            }
            long think = c.getDuration(p + ".thinkTime", java.time.Duration.ZERO).toMillis();
            Expected expected = null;
            if (c.getPath(p + ".expect.csv") != null) {
                expected = Expected.load(c.getPath(p + ".expect.csv"), c.getBool(p + ".expect.ordered", false));
            }
            String expectColumn = c.get(p + ".expect.column");
            Map<String, Expected> byFile = new java.util.HashMap<>();
            if (expectColumn != null && !expectColumn.isEmpty()) {
                if (params == null || !params.hasColumn(expectColumn)) {
                    throw new ConfigException(p + ".expect.column: '" + expectColumn + "' must be a column of " + p + ".params.file");
                }
                boolean ordered = c.getBool(p + ".expect.ordered", false);
                for (String f : params.distinct(expectColumn)) {
                    byFile.put(f, Expected.load(params.file.getParent().resolve(f).normalize(), ordered));
                }
            } else {
                expectColumn = null;
            }
            list.add(new Scenario(name, statements, weight, tx, rollback, params, think, expected, expectColumn, byFile));
        }
        if (list.isEmpty()) {
            throw new ConfigException("no scenarios to run - define scenario.<name>.file or scenario.<name>.sql");
        }
        return list;
    }
}
