package com.example.olca.coding.core;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;

/** Opt-in experiments. Read the declaration and public requirement only. */
final class RequestContext {
    enum Mode {
        STANDARD, STRUCTURED, RESELECT, EXPERIENCE, RELATIONS, DECIDE;

        boolean reselects() {
            return this == RESELECT || this == EXPERIENCE || this == RELATIONS || this == DECIDE;
        }
    }
    enum Trigger { FIRST, FORMAT, COMPILE, PUBLIC_FAILURE, UNCHANGED }
    record Trace(Mode mode, Trigger trigger, List<String> ids, List<String> fields, int characters,
                 String digest, long lookupNanos, long preparationNanos) {}
    record Prepared(String prefix, Trace trace) {}

    static List<String> fields(CodingTask task) {
        var fields = new ArrayList<String>();
        var declaration = RequirementAnalyzer.declaration(task.language(), task.signature());
        if (declaration != null) {
            fields.add("입력 " + declaration.input());
            fields.add("반환형 " + declaration.returns());
        }
        var lines = task.requirement().lines().map(String::strip).toList();
        if (lines.contains("- 입력 목록은 변경하지 않는다.")) fields.add("입력 변경 금지");
        if (lines.contains("- 목록은 비어 있지 않다.")) fields.add("빈 입력 없음");
        return List.copyOf(fields);
    }

    static String fieldText(List<String> fields) {
        return fields.isEmpty() ? "" : "[요구사항 확인]\n" + String.join(" · ", fields) + "\n\n";
    }

    static Prepared prepare(Mode mode, CodingTask task, CodingMemory.Selection selection, Trigger prior) {
        long start = System.nanoTime();
        List<String> fields = fields(task);
        var prefix = new StringBuilder(selection.prefix());
        var ids = selection.trace().hits().stream().map(CodingMemory.Hit::id).toList();
        if (mode == Mode.DECIDE && fieldText(fields).length() > 240) fields = List.of();
        prefix.append(fieldText(fields));
        if (prefix.length() > 240) throw new IllegalStateException("구조화한 요청이 240자를 넘었습니다.");
        String text = prefix.toString();
        return new Prepared(text, new Trace(mode, prior, List.copyOf(ids), fields, text.length(),
                digest(text), selection.trace().lookupNanos(), System.nanoTime() - start));
    }

    private static String digest(String text) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(text.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
