package com.example.olca.coding.core;

import java.util.List;
import java.util.Set;

import static com.example.olca.coding.core.RequirementAnalyzer.Fact.*;

/** Deterministic admission of reviewed notes. No task IDs, attempts, cases or solutions as input. */
final class MemoryDecisionEngine {
    private MemoryDecisionEngine() {}

    enum Action { USE, DEFER, EXCLUDE }
    record Ruling(String id, Action action, String reason) {}
    record Review(RequirementAnalyzer.Analysis facts, RequestContext.Trigger trigger, List<Ruling> rulings) {}

    private static final Set<String> REVIEWED = Set.of(
            "java-order/java/order", "java-count/java/count", "java-distinct/java/distinct",
            "java-rotate/java/rotation", "python-order/python/order", "python-count/python/count",
            "python-pairs/python/pairs", "positions/any/positions", "empty-range/any/empty",
            "bounds/any/bounds", "body-only/any/answer-format");

    static Ruling assess(String id, String language, String topic, MemoryRelevance.Signal signal,
                         RequirementAnalyzer.Analysis facts, RequestContext.Trigger trigger) {
        if (!language.equals("any") && !language.equals(facts.language()))
            return new Ruling(id, Action.EXCLUDE, "언어 불일치");
        if (!REVIEWED.contains(id + "/" + language + "/" + topic))
            return new Ruling(id, Action.EXCLUDE, "승인 목록 밖의 기억");
        if (topic.equals("answer-format"))
            return trigger == RequestContext.Trigger.FORMAT
                    ? new Ruling(id, Action.USE, "직전 형식 오류")
                    : new Ruling(id, Action.EXCLUDE, "형식 오류 없음");
        if (trigger == RequestContext.Trigger.FORMAT)
            return new Ruling(id, Action.DEFER, "형식 복구 우선");
        if (trigger == RequestContext.Trigger.COMPILE)
            return new Ruling(id, Action.DEFER, "컴파일 원인을 특정할 근거 없음");
        if (facts.declaration() == null)
            return new Ruling(id, Action.DEFER, "지원하지 않는 선언");
        if (topic.equals("distinct") && (facts.has(KEEP_REPEATS) || facts.has(POSITION_PAIR)))
            return new Ruling(id, Action.EXCLUDE, "중복 또는 위치 정보 손실 위험");
        if (topic.equals("empty") && facts.has(NONEMPTY))
            return new Ruling(id, Action.EXCLUDE, "빈 입력 없음이 명시됨");
        if (signal.priority == 0)
            return new Ruling(id, Action.EXCLUDE, "문맥 불일치 " + signal);
        if (trigger == RequestContext.Trigger.PUBLIC_FAILURE && signal.priority < 2)
            return new Ruling(id, Action.DEFER, "공개 실패 후 직접 단서만 허용");

        var required = switch (topic) {
            case "rotation" -> ROTATION;
            case "empty" -> LENGTH_DIVISOR;
            case "distinct" -> DISTINCT;
            case "count" -> FREQUENCY;
            case "pairs" -> ADJACENT;
            case "bounds" -> BOUNDARY;
            case "positions" -> POSITION_PAIR;
            // Set conversion can discard duplicates and the order of surviving elements.
            // A general description of List does not tell how to preserve a filtered result.
            case "order" -> facts.has(KEEP_REPEATS) ? KEEP_REPEATS : STABLE_FILTER;
            default -> throw new IllegalStateException("확인되지 않은 주제 " + topic);
        };
        if (!facts.has(required))
            return new Ruling(id, Action.DEFER, "직접 근거 부족 " + required);
        if (topic.equals("order") && language.equals("java") && required != KEEP_REPEATS)
            return new Ruling(id, Action.DEFER, "List의 일반 성질만 설명");
        return new Ruling(id, Action.USE, "확인된 요구사항 " + required);
    }
}
