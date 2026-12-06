package com.example.olca.coding.core;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * 근거 예제가 답안에 허용되지 않은 연산을 보여 주는지 가려낸다.
 *
 * 답안의 허용 연산은 판정 단계의 scripts/coding/AnswerPolicy.java와 answer-policy.py가 정한다. 목록을 따로 두면
 * 어긋나므로 그 두 파일에서 직접 읽는다. 예제는 컴파일할 수 없는 조각이 많아 호출 이름을 글자로 찾아 대조한다.
 * 판정 단계의 검사보다 거칠다. 막힐 연산을 보여 주는 예제를 줄이는 것이 목적이고, 답안 검사를 대신하지 않는다.
 */
public final class EvidencePolicy {

    private static final Pattern QUOTED = Pattern.compile("\"\"\"[\\s\\S]*?\"\"\"|'''[\\s\\S]*?'''|\"(?:\\\\.|[^\"\\\\\\n])*\"|'(?:\\\\.|[^'\\\\\\n])*'");
    private static final Pattern JAVA_COMMENT = Pattern.compile("//[^\\n]*|/\\*[\\s\\S]*?\\*/");
    private static final Pattern PYTHON_COMMENT = Pattern.compile("#[^\\n]*");
    /** 결과를 보여 주려고 붙인 출력은 예제의 내용이 아니므로 따지지 않는다. */
    private static final Pattern JAVA_PRINT = Pattern.compile("System\\s*\\.\\s*(out|err)\\s*\\.\\s*\\w+");
    private static final Pattern METHOD_CALL = Pattern.compile("\\.\\s*([A-Za-z_]\\w*)\\s*\\(");
    private static final Pattern JAVA_NEW = Pattern.compile("\\bnew\\s+(?:[a-z_][\\w]*\\s*\\.\\s*)*([A-Z]\\w*)");
    private static final Pattern JAVA_STATIC_OWNER = Pattern.compile("(?<![\\w.])([A-Z]\\w*)\\s*\\.\\s*[a-z_]\\w*\\s*\\(");
    private static final Pattern PYTHON_CALL = Pattern.compile("(?<![\\w.])([A-Za-z_]\\w*)\\s*\\(");
    private static final Pattern PYTHON_DEFINED = Pattern.compile("\\b(?:def|class)\\s+([A-Za-z_]\\w*)");
    private static final Pattern PYTHON_IMPORT = Pattern.compile("(?m)^\\s*(?:>>>\\s*)?(?:import|from)\\s+([\\w.]+)");
    private static final Set<String> PYTHON_KEYWORDS = Set.of("if", "elif", "else", "while", "for", "in", "not", "and",
            "or", "return", "lambda", "assert", "del", "is", "yield", "with", "as", "print", "def", "class", "except");

    private final Set<String> javaTypes;
    private final Set<String> javaOperations;
    private final Set<String> pythonFunctions;
    private final Set<String> pythonMethods;

    private EvidencePolicy(Set<String> javaTypes, Set<String> javaOperations, Set<String> pythonFunctions,
                           Set<String> pythonMethods) {
        this.javaTypes = javaTypes;
        this.javaOperations = javaOperations;
        this.pythonFunctions = pythonFunctions;
        this.pythonMethods = pythonMethods;
    }

    /** scriptsDirectory는 scripts/coding 폴더다. 목록을 읽지 못하면 걸러내기를 조용히 끄지 않고 실패한다. */
    public static EvidencePolicy load(Path scriptsDirectory) {
        try {
            String java = Files.readString(scriptsDirectory.resolve("AnswerPolicy.java"), StandardCharsets.UTF_8);
            String python = Files.readString(scriptsDirectory.resolve("answer-policy.py"), StandardCharsets.UTF_8);
            Set<String> types = new LinkedHashSet<>();
            for (String type : strings(between(java, "TYPES = Set.of(", ");"))) {
                types.add(type.substring(type.lastIndexOf('/') + 1).replace('$', '.'));
            }
            EvidencePolicy policy = new EvidencePolicy(types,
                    strings(between(java, "OPERATIONS = Set.of(", ");")),
                    words(between(python, "FUNCTIONS = set(", ".split()")),
                    words(between(python, "METHODS = set(", ".split()")));
            if (types.isEmpty() || policy.javaOperations.isEmpty() || policy.pythonFunctions.isEmpty()
                    || policy.pythonMethods.isEmpty()) {
                throw new IllegalStateException("허용 연산 목록이 비어 있습니다: " + scriptsDirectory);
            }
            return policy;
        } catch (IOException e) {
            throw new IllegalStateException("허용 연산 목록을 읽지 못했습니다: " + scriptsDirectory, e);
        }
    }

    /** 예제 코드에 보이는, 답안에 허용되지 않은 연산의 이름들. 비어 있으면 근거로 써도 된다. */
    public List<String> disallowed(String language, String code) {
        Set<String> found = new LinkedHashSet<>();
        String source = code == null ? "" : code;
        if ("python".equals(language) && source.lines().anyMatch(line -> line.startsWith(">>>"))) {
            // 대화형 예제는 입력 줄(>>>, ...)만 코드다. 나머지는 출력이라 따지지 않는다.
            source = String.join("\n", source.lines()
                    .filter(line -> line.startsWith(">>>") || line.startsWith("..."))
                    .map(line -> line.substring(3))
                    .toList());
        }
        String text = QUOTED.matcher(source).replaceAll("\"\"");
        if ("python".equals(language)) {
            text = PYTHON_COMMENT.matcher(text).replaceAll("");
            Matcher imports = PYTHON_IMPORT.matcher(text);
            while (imports.find()) {
                found.add("import " + imports.group(1));
            }
            Set<String> defined = new LinkedHashSet<>();
            Matcher definitions = PYTHON_DEFINED.matcher(text);
            while (definitions.find()) {
                defined.add(definitions.group(1));
            }
            collect(METHOD_CALL.matcher(text), pythonMethods, "", found);
            Matcher calls = PYTHON_CALL.matcher(text);
            while (calls.find()) {
                String name = calls.group(1);
                if (!pythonFunctions.contains(name) && !defined.contains(name) && !PYTHON_KEYWORDS.contains(name)) {
                    found.add(name);
                }
            }
        } else {
            text = JAVA_PRINT.matcher(JAVA_COMMENT.matcher(text).replaceAll("")).replaceAll("print");
            collect(METHOD_CALL.matcher(text), javaOperations, "", found);
            collect(JAVA_NEW.matcher(text), javaTypes, "new ", found);
            collect(JAVA_STATIC_OWNER.matcher(text), javaTypes, "", found);
        }
        return List.copyOf(found);
    }

    private static void collect(Matcher matcher, Set<String> allowed, String prefix, Set<String> found) {
        while (matcher.find()) {
            if (!allowed.contains(matcher.group(1))) {
                found.add(prefix + matcher.group(1));
            }
        }
    }

    private static String between(String text, String start, String end) {
        int from = text.indexOf(start);
        int to = from < 0 ? -1 : text.indexOf(end, from);
        if (to < 0) {
            throw new IllegalStateException("허용 연산 목록의 형식이 바뀌었습니다: " + start);
        }
        return text.substring(from + start.length(), to);
    }

    private static Set<String> strings(String text) {
        Set<String> values = new LinkedHashSet<>();
        Matcher matcher = Pattern.compile("\"([^\"]*)\"").matcher(text);
        while (matcher.find()) {
            values.add(matcher.group(1));
        }
        return values;
    }

    private static Set<String> words(String text) {
        Set<String> values = new LinkedHashSet<>();
        for (String literal : strings(text)) {
            for (String word : literal.strip().split("\\s+")) {
                if (!word.isEmpty()) {
                    values.add(word);
                }
            }
        }
        return values;
    }
}
