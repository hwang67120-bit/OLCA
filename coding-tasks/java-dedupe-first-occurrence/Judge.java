import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * 판정 전용 파일. 답안 작성자(OLCA)에게는 보여주지 않으며 수정 대상이 아니다.
 * 기대값은 여기에 고정된 값만 사용한다.
 */
public final class Judge {

    private record Case(String name, String visibility, Integer[] input, Integer[] expected) {
    }

    private static final List<Case> CASES = List.of(
            new Case("빈 입력", "public", ints(), ints()),
            new Case("원소 하나", "public", ints(7), ints(7)),
            new Case("모두 같은 값", "public", ints(4, 4, 4), ints(4)),
            new Case("중복이 없는 비정렬 입력", "public", ints(3, 1, 2), ints(3, 1, 2)),
            new Case("떨어져 있는 중복", "public", ints(3, 1, 3, 2, 1), ints(3, 1, 2)),
            new Case("음수와 0이 섞인 입력", "public", ints(0, -1, 0, 2, -1), ints(0, -1, 2)),
            new Case("holdout-1", "holdout", ints(5, 5, 1, 5, 2, 1, 9), ints(5, 1, 2, 9)),
            new Case("holdout-2", "holdout", ints(1000000, -1000000, 1000000), ints(1000000, -1000000)),
            new Case("holdout-3", "holdout", ints(2, 1, 2, 1, 2, 1), ints(2, 1)),
            new Case("holdout-4", "holdout", ints(9, 8, 7, 6, 5, 4, 3, 2, 1, 9), ints(9, 8, 7, 6, 5, 4, 3, 2, 1))
    );

    public static void main(String[] args) throws Exception {
        Path resultPath = Path.of(args[0]);
        StringBuilder json = new StringBuilder("{\n");

        String structureViolation = structureViolation();
        json.append("  \"structureViolation\": ").append(quote(structureViolation)).append(",\n");

        boolean allPassed = structureViolation == null;
        json.append("  \"cases\": [\n");
        for (int i = 0; i < CASES.size(); i++) {
            Case testCase = CASES.get(i);
            // 큰 값은 Integer 캐시 밖이라 사례마다 서로 다른 객체가 된다.
            List<Integer> input = new ArrayList<>(Arrays.asList(testCase.input()));
            List<Integer> snapshot = List.copyOf(input);
            List<Integer> expected = Arrays.asList(testCase.expected());

            String actualText = null;
            String error = null;
            boolean matched = false;
            try {
                List<Integer> actual = Solution.dedupeKeepFirst(input);
                actualText = String.valueOf(actual);
                matched = actual != null && new ArrayList<>(actual).equals(expected);
            } catch (Throwable t) {
                error = t.getClass().getName() + (t.getMessage() == null ? "" : ": " + t.getMessage());
            }
            boolean inputMutated = !input.equals(snapshot);
            boolean passed = matched && !inputMutated && error == null;
            allPassed &= passed;

            json.append("    {")
                    .append("\"name\": ").append(quote(testCase.name())).append(", ")
                    .append("\"visibility\": ").append(quote(testCase.visibility())).append(", ")
                    .append("\"passed\": ").append(passed).append(", ")
                    .append("\"input\": ").append(quote(snapshot.toString())).append(", ")
                    .append("\"expected\": ").append(quote(expected.toString())).append(", ")
                    .append("\"actual\": ").append(quote(actualText)).append(", ")
                    .append("\"inputMutated\": ").append(inputMutated).append(", ")
                    .append("\"error\": ").append(quote(error))
                    .append(i == CASES.size() - 1 ? "}\n" : "},\n");
        }
        json.append("  ],\n");
        json.append("  \"allPassed\": ").append(allPassed).append("\n}\n");

        Files.writeString(resultPath, json.toString(), StandardCharsets.UTF_8);
    }

    /**
     * 답안 파일에 지정된 메서드 외의 멤버가 추가됐는지 확인한다.
     */
    private static String structureViolation() {
        for (Method method : Solution.class.getDeclaredMethods()) {
            if (!method.isSynthetic() && !method.getName().equals("dedupeKeepFirst")) {
                return "extra method: " + method.getName();
            }
        }
        for (Field field : Solution.class.getDeclaredFields()) {
            if (!field.isSynthetic()) {
                return "extra field: " + field.getName();
            }
        }
        if (Solution.class.getDeclaredClasses().length > 0) {
            return "extra nested class";
        }
        return null;
    }

    private static Integer[] ints(Integer... values) {
        return values;
    }

    private static String quote(String text) {
        if (text == null) {
            return "null";
        }
        StringBuilder sb = new StringBuilder("\"");
        for (char c : text.toCharArray()) {
            switch (c) {
                case '"' -> sb.append("\\\"");
                case '\\' -> sb.append("\\\\");
                case '\n' -> sb.append("\\n");
                case '\r' -> sb.append("\\r");
                case '\t' -> sb.append("\\t");
                default -> {
                    if (c < 0x20) {
                        sb.append(String.format("\\u%04x", (int) c));
                    } else {
                        sb.append(c);
                    }
                }
            }
        }
        return sb.append('"').toString();
    }
}
