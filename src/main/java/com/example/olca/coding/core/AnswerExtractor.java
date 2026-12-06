package com.example.olca.coding.core;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * 모델 응답에서 메서드 본문만 꺼내고, 허용 범위를 벗어난 내용을 가려낸다.
 */
public final class AnswerExtractor {

    public sealed interface Extraction permits Body, FormatError, Violation {
    }

    /** 반영 가능한 본문. unwrapped는 응답이 메서드 전체를 감싸 보내서 본문만 떼어 냈다는 뜻이다. */
    public record Body(String body, boolean unwrapped) implements Extraction {
    }

    /** 본문을 꺼낼 수 없거나, 고정 선언은 그대로인데 본문 밖 줄을 다르게 보낸 응답. 실행하지 않고 답안 실패로 처리한다. */
    public record FormatError(String reason) implements Extraction {
    }

    /** 고정 선언을 바꾸거나 본문이 메서드 범위를 벗어나는 응답. 규칙 위반으로 중단한다. */
    public record Violation(String reason) implements Extraction {
    }

    private static final String DECLARATION_CHANGED = "고정된 %s 선언을 다른 형태로 바꿔 보냈습니다.";
    static final String OUTSIDE_CHANGED = "본문 구간 밖을 답안 파일과 다르게 보냈습니다.";
    private static final Pattern FENCED_BLOCK = Pattern.compile("```[a-zA-Z0-9_-]*[ \\t]*\\R(.*?)```", Pattern.DOTALL);

    private AnswerExtractor() {
    }

    public static Extraction extract(String response, CodingTask task) {
        if (response == null || response.isBlank()) {
            return new FormatError("응답이 비어 있습니다.");
        }

        List<String> blocks = new ArrayList<>();
        Matcher fenced = FENCED_BLOCK.matcher(response);
        while (fenced.find()) {
            blocks.add(fenced.group(1));
        }
        if (blocks.size() > 1) {
            return new FormatError("코드 블록이 " + blocks.size() + "개입니다. 하나만 보내야 합니다.");
        }
        String code = blocks.isEmpty() ? response : blocks.get(0);
        if (code.contains("```")) {
            return new FormatError("코드 블록이 닫히지 않았습니다.");
        }
        if (code.isBlank()) {
            return new FormatError("코드 블록이 비어 있습니다.");
        }

        boolean echoedTemplate = code.contains(CodingTask.BODY_BEGIN) || code.contains(CodingTask.BODY_END);
        if (echoedTemplate) {
            // 모델이 답안 파일의 전체나 본문 주변 일부를 되돌려 보낸 경우다.
            // 표시 밖에 적은 줄이 템플릿의 같은 자리 줄과 하나도 다르지 않을 때만 본문을 꺼내 쓴다.
            String[] echoed = splitAtMarkers(code);
            String[] template = splitAtMarkers(task.template());
            if (echoed == null) {
                return new Violation("본문 경계 표시를 지우거나 여러 번 썼습니다.");
            }
            if (!endsWithLines(template[0], echoed[0]) || !startsWithLines(template[2], echoed[2])) {
                // 고정 선언까지 바꿨으면 규칙 위반이고, 선언은 그대로인데 그 밖의 줄만 다르면 형식 오류다.
                // 형식 오류는 실행하지 않고, 어긋난 위치를 알려 준 뒤 남은 재시도에서 다시 받는다.
                if (declarationChanged(echoed[0] + "\n" + echoed[2], task)) {
                    return new Violation(DECLARATION_CHANGED.formatted("python".equals(task.language()) ? "함수" : "메서드"));
                }
                return new FormatError(OUTSIDE_CHANGED + outsideDifference("시작 표시 위쪽", template[0], echoed[0])
                        + outsideDifference("끝 표시 아래쪽", template[2], echoed[2]));
            }
            code = echoed[1];
            if (code.isBlank()) {
                return new FormatError("본문 구간이 비어 있습니다.");
            }
        }

        Extraction extraction = switch (task.language()) {
            case "java" -> extractJava(code, task);
            case "python" -> extractPython(code, task);
            default -> throw new IllegalStateException("Unsupported task language: " + task.language());
        };
        if (echoedTemplate && extraction instanceof Body body) {
            return new Body(body.body(), true);
        }
        return extraction;
    }

    /**
     * 경계 표시가 있는 두 줄을 기준으로 [앞부분(시작 표시 줄 포함), 본문, 뒷부분(끝 표시 줄 포함)]으로 나눈다.
     * 표시가 각각 정확히 한 번, 올바른 순서로 있지 않으면 null.
     */
    private static String[] splitAtMarkers(String text) {
        String[] lines = text.split("\\R", -1);
        int begin = -1;
        int end = -1;
        for (int i = 0; i < lines.length; i++) {
            boolean hasBegin = lines[i].contains(CodingTask.BODY_BEGIN);
            boolean hasEnd = lines[i].contains(CodingTask.BODY_END);
            if ((hasBegin && begin >= 0) || (hasEnd && end >= 0) || (hasBegin && hasEnd)) {
                return null;
            }
            if (hasBegin) {
                begin = i;
            }
            if (hasEnd) {
                end = i;
            }
        }
        if (begin < 0 || end < begin) {
            return null;
        }
        return new String[]{
                String.join("\n", List.of(lines).subList(0, begin + 1)),
                String.join("\n", List.of(lines).subList(begin + 1, end)),
                String.join("\n", List.of(lines).subList(end, lines.length))
        };
    }

    /**
     * 줄 앞뒤 공백과 빈 줄의 차이만 무시하고 비교한다. 그 밖의 차이는 변경으로 본다.
     * 되돌려 보낸 줄은 표시 바로 앞(뒤)에서부터 템플릿과 이어져야 한다. 파일 전체일 수도, 표시 줄만일 수도 있다.
     */
    /** 표시 밖에 과제의 이름으로 된 선언이 있는데 고정된 선언과 다르면 참. 선언이 아예 없으면 거짓이다. */
    private static boolean declarationChanged(String outside, CodingTask task) {
        if ("python".equals(task.language())) {
            Pattern exact = exactDeclaration(task.signature(), "\\s*(#.*)?");
            Pattern any = Pattern.compile("\\s*(async\\s+)?def\\s+" + Pattern.quote(task.methodName()) + "\\s*\\(.*");
            return outside.lines().anyMatch(line -> any.matcher(line).matches() && !exact.matcher(line.strip()).matches());
        }
        String withoutExact = exactDeclaration(task.signature(), "\\s*\\{").matcher(outside).replaceAll(" ");
        return anyJavaDeclaration(task.methodName()).matcher(withoutExact).find()
                && missingModifiers(withoutExact, task) == null;
    }

    private static final Pattern MODIFIERS = Pattern.compile(
            "^((?:(?:public|protected|private|static|final|abstract|synchronized|native|strictfp)\\s+)*)(.*)$",
            Pattern.DOTALL);

    /**
     * 선언의 반환형, 이름, 매개변수는 고정 선언과 같고 앞의 지정자(public, static)만 빠졌으면 빠진 지정자를 돌려준다.
     * 지정자를 다른 것으로 바꾸거나 더했으면, 또는 그 밖의 부분이 다르면 null이다.
     */
    private static String missingModifiers(String code, CodingTask task) {
        Matcher fixed = MODIFIERS.matcher(task.signature().strip());
        if (!fixed.matches() || fixed.group(1).isBlank()) {
            return null;
        }
        List<String> required = List.of(fixed.group(1).strip().split("\\s+"));
        Matcher found = Pattern.compile("((?:\\b[a-z]+\\s+)*?)" + exactDeclaration(fixed.group(2), "\\s*\\{").pattern())
                .matcher(code);
        if (!found.find()) {
            return null;
        }
        List<String> sent = found.group(1).isBlank() ? List.of() : List.of(found.group(1).strip().split("\\s+"));
        if (!required.containsAll(sent) || sent.size() >= required.size()) {
            return null;
        }
        // 같은 이름의 선언이 하나 더 있으면 지정자 문제로 보지 않는다.
        String rest = code.substring(0, found.start()) + " " + code.substring(found.end());
        if (anyJavaDeclaration(task.methodName()).matcher(rest).find()) {
            return null;
        }
        return String.join(" ", required.stream().filter(modifier -> !sent.contains(modifier)).toList());
    }

    /** 답안 파일의 같은 쪽에 없는 줄을 모델이 보낸 그대로 몇 줄 보여 준다. 정답이나 풀이는 들어가지 않는다. */
    private static String outsideDifference(String where, String template, String echoed) {
        List<String> expected = significantLines(template);
        List<String> different = significantLines(echoed).stream()
                .filter(line -> !expected.contains(line) && !line.contains(CodingTask.BODY_BEGIN)
                        && !line.contains(CodingTask.BODY_END))
                .limit(3)
                .toList();
        boolean matches = where.startsWith("시작") ? endsWithLines(template, echoed) : startsWithLines(template, echoed);
        if (matches) {
            return "";
        }
        if (different.isEmpty()) {
            return " " + where + ": 줄이 빠졌거나 순서가 다릅니다.";
        }
        return " " + where + "에서 답안 파일과 다른 줄: " + String.join(" / ", different);
    }

    private static boolean endsWithLines(String template, String echoed) {
        List<String> whole = significantLines(template);
        List<String> part = significantLines(echoed);
        return part.size() <= whole.size() && whole.subList(whole.size() - part.size(), whole.size()).equals(part);
    }

    private static boolean startsWithLines(String template, String echoed) {
        List<String> whole = significantLines(template);
        List<String> part = significantLines(echoed);
        return part.size() <= whole.size() && whole.subList(0, part.size()).equals(part);
    }

    private static List<String> significantLines(String text) {
        return text.lines().map(String::strip).filter(line -> !line.isEmpty()).toList();
    }

    private static Extraction extractJava(String code, CodingTask task) {
        boolean unwrapped = false;
        Matcher exact = exactDeclaration(task.signature(), "\\s*\\{").matcher(code);
        if (exact.find()) {
            int open = exact.end() - 1;
            int close = matchingBrace(code, open);
            if (close < 0) {
                return new FormatError("메서드의 닫는 중괄호를 찾지 못했습니다.");
            }
            code = code.substring(open + 1, close);
            unwrapped = true;
        } else if (anyJavaDeclaration(task.methodName()).matcher(code).find()) {
            // 반환형, 이름, 매개변수는 그대로이고 지정자만 빠진 선언은 형식 오류로 돌려 한 번 더 받는다.
            String missing = missingModifiers(code, task);
            if (missing != null) {
                return new FormatError("메서드 선언에서 " + missing + " 지정자가 빠졌습니다.");
            }
            return new Violation(DECLARATION_CHANGED.formatted("메서드"));
        }

        if (minimumDepth(code) < 0) {
            return new Violation("본문이 메서드 범위를 닫고 그 밖의 코드를 추가하려 합니다.");
        }
        return body(code, unwrapped);
    }

    /**
     * 파이썬은 들여쓰기가 범위다. 본문의 공통 들여쓰기를 없앤 뒤 템플릿의 본문 깊이로 다시 넣으므로,
     * 본문의 어떤 줄도 함수 밖 깊이로 나갈 수 없다.
     */
    private static Extraction extractPython(String code, CodingTask task) {
        boolean unwrapped = false;
        String[] lines = code.split("\\R", -1);
        Pattern exact = exactDeclaration(task.signature(), "\\s*(#.*)?");
        Pattern anyDeclaration = Pattern.compile("\\s*(async\\s+)?def\\s+" + Pattern.quote(task.methodName()) + "\\s*\\(.*");

        for (int i = 0; i < lines.length; i++) {
            if (exact.matcher(lines[i].strip()).matches()) {
                int declarationIndent = indentWidth(lines[i]);
                StringBuilder functionBody = new StringBuilder();
                for (int j = i + 1; j < lines.length; j++) {
                    if (!lines[j].isBlank() && indentWidth(lines[j]) <= declarationIndent) {
                        break;
                    }
                    functionBody.append(lines[j]).append('\n');
                }
                code = functionBody.toString();
                unwrapped = true;
                break;
            }
            if (anyDeclaration.matcher(lines[i]).matches()) {
                return new Violation(DECLARATION_CHANGED.formatted("함수"));
            }
        }
        if (code.isBlank()) {
            return new FormatError("함수 본문이 비어 있습니다.");
        }
        return body(code, unwrapped);
    }

    /**
     * 앞뒤 빈 줄과 공통 들여쓰기를 없앤다. 줄 사이의 상대 들여쓰기는 그대로 둔다.
     */
    private static Body body(String code, boolean unwrapped) {
        List<String> lines = new ArrayList<>(List.of(code.split("\\R", -1)));
        while (!lines.isEmpty() && lines.get(0).isBlank()) {
            lines.remove(0);
        }
        while (!lines.isEmpty() && lines.get(lines.size() - 1).isBlank()) {
            lines.remove(lines.size() - 1);
        }
        int common = lines.stream()
                .filter(line -> !line.isBlank())
                .mapToInt(AnswerExtractor::indentWidth)
                .min()
                .orElse(0);
        StringBuilder normalized = new StringBuilder();
        for (String line : lines) {
            normalized.append(line.isBlank() ? "" : line.substring(common).stripTrailing()).append('\n');
        }
        return new Body(normalized.toString().stripTrailing(), unwrapped);
    }

    private static int indentWidth(String line) {
        int width = 0;
        while (width < line.length() && (line.charAt(width) == ' ' || line.charAt(width) == '\t')) {
            width++;
        }
        return width;
    }

    private static Pattern exactDeclaration(String signature, String suffix) {
        StringBuilder regex = new StringBuilder();
        boolean previousWasWord = false;
        Matcher tokens = Pattern.compile("[\\w.]+|[^\\w\\s]").matcher(signature);
        while (tokens.find()) {
            String token = tokens.group();
            boolean word = Character.isLetterOrDigit(token.charAt(0)) || token.charAt(0) == '_';
            if (regex.length() > 0) {
                regex.append(word && previousWasWord ? "\\s+" : "\\s*");
            }
            regex.append(Pattern.quote(token));
            previousWasWord = word;
        }
        return Pattern.compile(regex + suffix);
    }

    private static Pattern anyJavaDeclaration(String methodName) {
        return Pattern.compile("[\\w>\\]]\\s+" + Pattern.quote(methodName) + "\\s*\\([^)]*\\)\\s*(throws[^{;]*)?\\{");
    }

    /**
     * 문자열, 문자, 주석 안의 중괄호를 무시하고 가장 낮아진 중괄호 깊이를 구한다.
     */
    static int minimumDepth(String code) {
        int[] state = scan(code, -1);
        return state[0];
    }

    /**
     * open 위치의 여는 중괄호와 짝이 되는 닫는 중괄호 위치. 없으면 -1.
     */
    static int matchingBrace(String code, int open) {
        return scan(code, open)[1];
    }

    private static int[] scan(String code, int matchFrom) {
        int depth = 0;
        int minDepth = 0;
        int match = -1;
        int start = Math.max(matchFrom, 0);
        int i = start;
        while (i < code.length()) {
            char c = code.charAt(i);
            if (code.startsWith("//", i)) {
                int end = code.indexOf('\n', i);
                i = end < 0 ? code.length() : end;
                continue;
            }
            if (code.startsWith("/*", i)) {
                int end = code.indexOf("*/", i + 2);
                i = end < 0 ? code.length() : end + 2;
                continue;
            }
            if (code.startsWith("\"\"\"", i)) {
                int end = code.indexOf("\"\"\"", i + 3);
                i = end < 0 ? code.length() : end + 3;
                continue;
            }
            if (c == '"' || c == '\'') {
                i = skipQuoted(code, i, c);
                continue;
            }
            if (c == '{') {
                depth++;
            } else if (c == '}') {
                depth--;
                minDepth = Math.min(minDepth, depth);
                if (matchFrom >= 0 && depth == 0) {
                    match = i;
                    break;
                }
            }
            i++;
        }
        return new int[]{minDepth, match};
    }

    private static int skipQuoted(String code, int from, char quote) {
        int i = from + 1;
        while (i < code.length()) {
            char c = code.charAt(i);
            if (c == '\\') {
                i += 2;
                continue;
            }
            if (c == quote || c == '\n') {
                return i + 1;
            }
            i++;
        }
        return code.length();
    }
}
