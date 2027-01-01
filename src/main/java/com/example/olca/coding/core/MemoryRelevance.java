package com.example.olca.coding.core;

import java.util.Locale;
import java.util.regex.Pattern;

/** 검색어가 맞은 항목에 한해, 요구사항에서 그 개념을 쓰는 역할을 확인한다. */
final class MemoryRelevance {
    enum Signal {
        FREQUENCY(2), DISTINCT(2), COMPARE(2), INDEX_PAIR(2), EMPTY_ACCESS(2), DIRECT(2),
        PRESERVE_ORDER(1), KEYWORD(1),
        NOT_FREQUENCY(0), NOT_COMPARISON(0), NOT_INDEX_PAIR(0), NOT_ORDER(0),
        EMPTY_OUTPUT(0), NO_EMPTY_ACCESS(0), NOT_DISTINCT(0);

        final int priority;
        Signal(int priority) { this.priority = priority; }
    }

    private static final Pattern FREQUENCY = Pattern.compile(
            "빈도(?!와 관계없이)|최빈값|과반|값별.{0,10}(?:개수|횟수)|(?:출현|등장|나온|나오는)\\s*횟수(?!만큼)|(?:가장|절반보다)\\s*많이"
            + "|한 번만\\s*(?:나오|나온|등장|출현)|(?:몇|두|세|[0-9]+) 번(?: 이상)? (?:나오|나온|등장|출현)");
    private static final Pattern DISTINCT_VALUES = Pattern.compile(
            "서로 다른 값|고유한 값|유일한 값|(?:처음 등장|첫 등장).{0,12}(?:남|유지)|중복.{0,6}(?:제거|없애)|하나로 센다|한 번만 센다");
    private static final Pattern COMPARISON = Pattern.compile(
            "보다\\s*(?:모두\\s*)?(?:큰|작은|높은|낮은|많이|적게|크|작)|크지 않|작지 않|같거나"
            + "|과반|절반을 넘|정렬.{0,32}(?:넣|삽입)|(?:이상|이하|초과|미만)(?:인|의|만|을|를|\\s+(?:값|원소|항목|정수))");
    private static final Pattern INPUT_GUARANTEE = Pattern.compile(
            "(?:주어진다|보장된다|들어 있다|입력된다|항상 .{0,12}이다)\\s*$");
    private static final Pattern INDEX_PAIR = Pattern.compile(
            "(?:서로 다른|다른|같은|두)\\s*(?:위치|인덱스)|(?:위치|인덱스).{0,12}(?:다르|다른|서로 달)");
    private static final Pattern ORDER = Pattern.compile(
            "순서|처음 등장|첫 등장|중복|떨어져|같은 위치|같은 값.{0,15}위치|두 위치");
    private static final String EMPTY = "빈 (?:목록|배열|문자열|입력)";
    private static final Pattern EMPTY_INPUT = Pattern.compile(
            EMPTY + "(?:이면|이라면|일 때|인 경우|을 처리|을 받|이 들어|에 대해)|입력이 비|길이가 0");
    private static final Pattern HANDLE_EMPTY = Pattern.compile(EMPTY + "(?:을|를)? (?:처리|검사|확인)");
    private static final Pattern EMPTY_RESULT = Pattern.compile(
            EMPTY + "(?:을|를)? (?:반환|출력|돌려)|(?:결과|출력|반환값)(?:는|은|이|가)? " + EMPTY);
    private static final Pattern UNSAFE_ACCESS = Pattern.compile(
            "길이로 나|길이를 (?:제수|나누)|회전|칸 돌|(?:첫|마지막) (?:값|원소)(?:을|를|에)?\\s*(?:읽|꺼내|사용|접근)");

    // 예시 문장 안의 비교는 반환 조건이나 입력 제약을 정의하지 않는다.
    private static final Pattern EXAMPLE = Pattern.compile("예를 들어[^.!?\\n]*");
    private final String text;
    private final boolean needsComparison;

    MemoryRelevance(String requirement) {
        String instructions = EXAMPLE.matcher(requirement.toLowerCase(Locale.ROOT)).replaceAll(" ");
        text = instructions.replaceAll("\\s+", " ").strip();
        needsComparison = Pattern.compile("[.!?\\n]+").splitAsStream(instructions)
                .anyMatch(s -> COMPARISON.matcher(s).find() && !INPUT_GUARANTEE.matcher(s).find());
    }

    Signal classify(String topic) {
        return switch (topic) {
            case "count" -> FREQUENCY.matcher(text).find()
                    ? Signal.FREQUENCY : Signal.NOT_FREQUENCY;
            case "distinct" -> DISTINCT_VALUES.matcher(text).find() || text.contains("집합") || text.matches(".*\\bset\\b.*")
                    ? Signal.DISTINCT : Signal.NOT_DISTINCT;
            case "bounds" -> needsComparison ? Signal.COMPARE : Signal.NOT_COMPARISON;
            case "positions" -> INDEX_PAIR.matcher(text).find() ? Signal.INDEX_PAIR : Signal.NOT_INDEX_PAIR;
            case "order" -> ORDER.matcher(text).find() ? Signal.PRESERVE_ORDER : Signal.NOT_ORDER;
            case "empty" -> emptyRole();
            case "pairs", "rotation" -> Signal.DIRECT;
            default -> Signal.KEYWORD;
        };
    }

    private Signal emptyRole() {
        boolean input = EMPTY_INPUT.matcher(text).find();
        if (!input && EMPTY_RESULT.matcher(text).find()) return Signal.EMPTY_OUTPUT;
        if (UNSAFE_ACCESS.matcher(text).find() || HANDLE_EMPTY.matcher(text).find()) {
            return Signal.EMPTY_ACCESS;
        }
        return Signal.NO_EMPTY_ACCESS;
    }
}
