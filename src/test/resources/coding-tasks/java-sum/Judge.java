import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/** 실행 흐름 테스트 전용 판정기. 실제 과제와 무관하다. */
public final class Judge {

    private record Case(String name, String visibility, List<Integer> input, int expected) {
    }

    private static final List<Case> CASES = List.of(
            new Case("빈 입력", "public", List.of(), 0),
            new Case("양수", "public", List.of(1, 2, 3), 6),
            new Case("holdout-1", "holdout", List.of(-5, 5, 10), 10)
    );

    public static void main(String[] args) throws Exception {
        String violation = null;
        for (Method method : Solution.class.getDeclaredMethods()) {
            if (!method.isSynthetic() && !method.getName().equals("sum")) {
                violation = "extra method: " + method.getName();
            }
        }

        StringBuilder json = new StringBuilder("{\"structureViolation\": ")
                .append(violation == null ? "null" : "\"" + violation + "\"").append(", \"cases\": [");
        boolean allPassed = violation == null;
        for (int i = 0; i < CASES.size(); i++) {
            Case testCase = CASES.get(i);
            List<Integer> input = new ArrayList<>(testCase.input());
            String actual = null;
            String error = null;
            try {
                actual = String.valueOf(Solution.sum(input));
            } catch (Throwable t) {
                error = t.getClass().getName();
            }
            boolean mutated = !input.equals(testCase.input());
            boolean passed = error == null && !mutated && String.valueOf(testCase.expected()).equals(actual);
            allPassed &= passed;
            json.append(i == 0 ? "" : ", ")
                    .append("{\"name\": \"").append(testCase.name())
                    .append("\", \"visibility\": \"").append(testCase.visibility())
                    .append("\", \"passed\": ").append(passed)
                    .append(", \"input\": \"").append(testCase.input())
                    .append("\", \"expected\": \"").append(testCase.expected())
                    .append("\", \"actual\": ").append(actual == null ? "null" : "\"" + actual + "\"")
                    .append(", \"inputMutated\": ").append(mutated)
                    .append(", \"error\": ").append(error == null ? "null" : "\"" + error + "\"")
                    .append("}");
        }
        json.append("], \"allPassed\": ").append(allPassed).append("}\n");
        Files.writeString(Path.of(args[0]), json.toString());
    }
}
