package dbmeter;

import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** CI only: consume original fetch-all SQL beyond CheckRunner's 100K row cap.
 * Uses the unchanged reviewer's configuration, JDBC loader and JUnit writer.
 * Every original generated row is checked, in any order, without retaining it.
 */
public final class FetchAllCorrectness {
    private static final int[] SIZES = {100, 512, 1000, 10000, 100000, 1000000};

    private static long requiredLong(ResultSet rows, int column) throws SQLException {
        long value = rows.getLong(column);
        if (rows.wasNull()) throw new SQLException("Unexpected NULL in column " + column);
        return value;
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 3) throw new IllegalArgumentException("config junit json");
        Config config = Config.load(Path.of(args[0]), Map.of());
        Db database = Db.fromConfig(config);
        List<CheckRunner.Result> results = new ArrayList<>();
        List<Map<String, Object>> observations = new ArrayList<>();
        for (int size : SIZES) {
            String name = "fetch_all_s" + size;
            String sql = config.require("scenario.s" + size + "_fetch_all.sql");
            CheckRunner.Result result = new CheckRunner.Result(name);
            Map<String, Object> observation = new LinkedHashMap<>();
            observation.put("name", name);
            observation.put("sql", sql);
            observation.put("expected_rows", size);
            long count = 0;
            long start = System.nanoTime();
            try (Connection connection = database.connect();
                 PreparedStatement statement = connection.prepareStatement(sql);
                 ResultSet rows = statement.executeQuery()) {
                if (rows.getMetaData().getColumnCount() != 4)
                    throw new SQLException("Expected four original projected columns");
                BitSet seen = new BitSet(size);
                while (rows.next()) {
                    long id = requiredLong(rows, 1);
                    if (id < 1 || id > size || seen.get((int) id - 1))
                        throw new SQLException("Out-of-range or duplicate id " + id);
                    if (requiredLong(rows, 2) != id % 10
                            || requiredLong(rows, 3) != (id * 7919L) % 1000003L
                            || !("row-" + id).equals(rows.getString(4)))
                        throw new SQLException("Original generated values differ at id " + id);
                    seen.set((int) id - 1);
                    count++;
                }
                if (count != size || seen.cardinality() != size)
                    throw new SQLException("Expected " + size + " rows, received " + count);
            } catch (SQLException error) {
                result.failures.add(error.getMessage() + " [SQLState " + error.getSQLState() + "]");
                observation.put("sqlstate", error.getSQLState());
            }
            result.elapsedMicros = (System.nanoTime() - start) / 1000;
            observation.put("observed_rows", count);
            observation.put("all_values_verified", result.passed());
            observation.put("passed", result.passed());
            observations.add(observation);
            results.add(result);
            System.out.println(name + ": " + (result.passed() ? "PASS" : result.failures));
        }
        CheckRunner.writeJUnit(results, Path.of(args[1]));
        Files.writeString(Path.of(args[2]), Json.write(observations));
        if (results.stream().anyMatch(result -> !result.passed())) System.exit(1);
    }
}
