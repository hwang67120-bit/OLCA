package com.example.olca.coding.core;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import java.util.regex.Pattern;

import static com.example.olca.coding.core.RequirementAnalyzer.Fact.*;

/** Public declaration and requirements only. An absent fact is unknown, not false. */
public final class RequirementAnalyzer {
    private RequirementAnalyzer() {}

    public enum Fact {
        IMMUTABLE, NONEMPTY, FREQUENCY, DISTINCT, POSITION_PAIR, INDEX_RESULT,
        STABLE_FILTER, GROUP_ORDER, KEEP_REPEATS, ADJACENT, BOUNDARY, ROTATION, LENGTH_DIVISOR
    }

    public record Declaration(String input, String returns) {}
    public record Analysis(String language, Declaration declaration, Map<Fact, String> evidence) {
        public boolean has(Fact fact) { return evidence.containsKey(fact); }
    }

    private static final Pattern JAVA = Pattern.compile(
            "public static ([\\w<>\\[\\]]+) \\w+\\(([^()]*)\\)");
    private static final Pattern PYTHON = Pattern.compile(
            "def \\w+\\(([^()]*)\\) -> ([\\w\\[\\]]+):");

    static Declaration declaration(String language, String signature) {
        boolean java = language.equals("java");
        if (!java && !language.equals("python")) return null;
        var m = (java ? JAVA : PYTHON).matcher(signature);
        return m.matches() ? new Declaration(m.group(java ? 2 : 1), m.group(java ? 1 : 2)) : null;
    }

    private static final Pattern SENTENCES = Pattern.compile("[.!?\\n]+");
    private static final Pattern PAIR = Pattern.compile(
            "(?:서로 다른|다른|두)\\s*(?:두 )?(?:위치|인덱스)|같은 (?:위치|인덱스).{0,12}두 번 쓸 수 없");
    private static final Pattern INDEX = Pattern.compile("(?:위치|인덱스)(?:를|을)(?: 작은 것부터 담은 목록을)? 반환");
    private static final Pattern FILTER = Pattern.compile(
            "남은 값의 순서|처음 등장한 순서|입력 순서대로 담|입력 순서를 유지하며.{0,15}남");
    private static final Pattern GROUP = Pattern.compile("끼리.{0,20}순서");
    private static final Pattern REPEATS = Pattern.compile(
            "떨어져 있는 같은 값은 줄이지|나온 횟수만큼|값이 같더라도 위치가 다르면|중복을 (?:유지|보존)");
    private static final Pattern NEIGHBORS = Pattern.compile("이웃한|이웃과|이웃이|인접한|연달아|이어진|두 개씩|연속된");
    private static final Pattern TURN = Pattern.compile("회전(?:시|한|하|을|해|된)|(?:칸|쪽으로)\\s*돌(?:린|리|려)");
    private static final Pattern DIVISOR = Pattern.compile("길이로 나|길이를 제수로");
    private static final Pattern KEEP_DUPLICATES = Pattern.compile(
            "중복(?:을|은)?\\s*(?:제거|삭제)(?:를|는)?\\s*(?:하지 않|하지 말|금지)");
    private static final Pattern IGNORED_FREQUENCY = Pattern.compile(
            "(?:빈도(?:수)?|(?:등장|출현|나온)\\s*횟수)\\s*(?:와|과|에)\\s*(?:무관|상관없|관계없|관계 없)");
    private static final Pattern NEGATIVE = Pattern.compile(
            "(?:회전|정렬)(?:을 |를 |하)?(?:하지 않|지 않|금지)|돌리지 않|돌릴 필요가 없");
    private static final Pattern EXAMPLE_LINE = Pattern.compile("^(?:예시|예제|예\\s*[:：]).*");

    private static void record(Map<Fact,String> facts, Fact fact, Pattern pattern, String sentence) {
        var match = pattern.matcher(sentence);
        if (match.find()) facts.putIfAbsent(fact, match.group());
    }

    public static Analysis analyze(String language, String signature, String requirement) {
        var facts = new EnumMap<Fact,String>(Fact.class);
        for (String line : requirement.lines().map(String::strip).toList()) {
            if (line.equals("- 입력 목록은 변경하지 않는다.")) facts.put(IMMUTABLE, line);
            if (line.equals("- 목록은 비어 있지 않다.")) facts.put(NONEMPTY, line);
            if (EXAMPLE_LINE.matcher(line).matches()) continue;
            for (String sentence : SENTENCES.split(MemoryRelevance.EXAMPLE.matcher(line).replaceAll(""))) {
                if (MemoryRelevance.INPUT_GUARANTEE.matcher(sentence).find()) continue;
                // A prohibition does not establish which multiplicities the result must contain.
                String text = KEEP_DUPLICATES.matcher(sentence).replaceAll(" ");
                text = IGNORED_FREQUENCY.matcher(text).replaceAll(" ");
                text = NEGATIVE.matcher(text).replaceAll(" ");
                record(facts, FREQUENCY, MemoryRelevance.FREQUENCY, text);
                record(facts, DISTINCT, MemoryRelevance.DISTINCT_VALUES, text);
                record(facts, POSITION_PAIR, PAIR, text);
                record(facts, INDEX_RESULT, INDEX, text);
                record(facts, STABLE_FILTER, FILTER, text);
                record(facts, GROUP_ORDER, GROUP, text);
                record(facts, KEEP_REPEATS, REPEATS, text);
                record(facts, ADJACENT, NEIGHBORS, text);
                record(facts, ROTATION, TURN, text);
                record(facts, LENGTH_DIVISOR, DIVISOR, text);
                // Rotation normalization is not a value selection threshold.
                if (!DIVISOR.matcher(text).find()) record(facts, BOUNDARY, MemoryRelevance.COMPARISON, text);
            }
        }
        return new Analysis(language, declaration(language, signature), Collections.unmodifiableMap(facts));
    }
}
