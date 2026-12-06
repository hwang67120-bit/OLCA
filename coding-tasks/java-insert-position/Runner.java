import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * 답안을 입력마다 한 번씩 호출하고 반환값과 호출 후 입력을 그대로 기록한다.
 * 기대값은 이 파일에도, 이 프로그램이 도는 환경에도 없다. 통과 여부는 별도 단계에서 정한다.
 */
public final class Runner {

    public static void main(String[] args) throws Exception {
        List<String> lines = Files.readAllLines(Path.of(args[0]), StandardCharsets.UTF_8);
        try (BufferedWriter out = Files.newBufferedWriter(Path.of(args[1]), StandardCharsets.UTF_8)) {
            for (String line : lines) {
                if (line.isBlank()) {
                    continue;
                }
                String[] parts = line.split("\t", 2);
                String[] arguments = parts[1].split("\\|", 2);
                List<Integer> input = parse(arguments[0]);
                int target = Integer.parseInt(arguments[1].strip());
                String kind;
                String value;
                try {
                    value = String.valueOf(Solution.insertPosition(input, target));
                    kind = "ok";
                } catch (Throwable t) {
                    kind = "error";
                    value = t.getClass().getName() + (t.getMessage() == null ? "" : ": " + t.getMessage());
                    for (StackTraceElement frame : t.getStackTrace()) {
                        if (frame.getClassName().equals("Solution") && frame.getLineNumber() > 0) {
                            value += " [Solution.java:" + frame.getLineNumber() + "]";
                            break;
                        }
                    }
                }
                out.write(parts[0] + "\t" + kind + "\t" + clean(value) + "\t" + clean(integerListText(input) + " | " + target));
                out.newLine();
                out.flush();
            }
        }
    }

    private static String integerListText(List<?> values) {
        List<Integer> snapshot = new ArrayList<>();
        for (Object value : values) {
            if (!(value instanceof Integer number)) {
                throw new IllegalArgumentException("Expected a list of integers");
            }
            snapshot.add(number);
        }
        return snapshot.toString();
    }

    private static List<Integer> parse(String text) {
        List<Integer> values = new ArrayList<>();
        String inner = text.strip().substring(1, text.strip().length() - 1).strip();
        if (!inner.isEmpty()) {
            for (String part : inner.split(",")) {
                // 캐시 범위 밖의 값은 호출마다 서로 다른 Integer 객체가 된다.
                values.add(Integer.valueOf(Integer.parseInt(part.strip())));
            }
        }
        return values;
    }

    private static String clean(String text) {
        return text.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ');
    }
}
