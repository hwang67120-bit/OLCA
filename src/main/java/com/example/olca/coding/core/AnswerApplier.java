package com.example.olca.coding.core;

/**
 * 템플릿의 본문 구간에만 답안을 끼워 넣는다. 구간 밖은 템플릿 그대로다.
 */
public final class AnswerApplier {

    private AnswerApplier() {
    }

    public static String apply(CodingTask task, String body) {
        String template = task.template();
        int beginLineEnd = template.indexOf('\n', template.indexOf(CodingTask.BODY_BEGIN)) + 1;
        int endMarker = template.indexOf(CodingTask.BODY_END);
        int endLineStart = template.lastIndexOf('\n', endMarker) + 1;
        if (beginLineEnd <= 0 || endLineStart < beginLineEnd) {
            throw new IllegalStateException("Template body markers are malformed: " + task.id());
        }

        String indent = template.substring(endLineStart, endMarker).replaceAll("\\S.*", "");
        StringBuilder indented = new StringBuilder();
        for (String line : body.strip().split("\\R", -1)) {
            indented.append(line.isBlank() ? "" : indent + line).append('\n');
        }

        return template.substring(0, beginLineEnd) + indented + template.substring(endLineStart);
    }
}
