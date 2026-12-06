package com.example.olca.coding.core;

import tools.jackson.databind.JsonNode;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * 자체 검증에서 고치는 방향을 잡아 주는 판단들. 모두 실행 결과와 답안 본문만 보고 정하며, 모델에 묻지 않는다.
 * 정답이나 풀이는 만들어 내지 않는다. 이미 드러난 사실(어느 사례가 맞고 틀렸는지, 어느 줄에서 예외가 났는지)만 정리한다.
 */
final class SelfCheckGuide {

    private static final Pattern LOCATION = Pattern.compile("\\s*\\[(?:Solution\\.java|solution\\.py):(\\d+)]\\s*$");
    private static final Pattern LIST = Pattern.compile("\\[([^\\[\\]]*)]");
    private static final int MIN_LITERAL_ITEMS = 3;

    private SelfCheckGuide() {
    }

    /** 실행 도우미가 예외 문구 끝에 붙인 위치 표시를 뗀다. 위치를 쓰지 않는 흐름에서는 문구가 전과 같아진다. */
    static String withoutLocation(String error) {
        return error == null ? null : LOCATION.matcher(error).replaceFirst("");
    }

    /** 예외가 난 답안 파일의 줄 내용. 위치 표시가 없거나 읽을 수 없으면 null. */
    static String failingLine(String error, Path answerFile) {
        Matcher matcher = LOCATION.matcher(error == null ? "" : error);
        if (!matcher.find() || answerFile == null) {
            return null;
        }
        try {
            List<String> lines = Files.readAllLines(answerFile, StandardCharsets.UTF_8);
            int index = Integer.parseInt(matcher.group(1)) - 1;
            return index >= 0 && index < lines.size() ? lines.get(index).strip() : null;
        } catch (IOException | NumberFormatException e) {
            return null;
        }
    }

    /** 공개 사례 이름 → 통과 여부. 판정 결과가 없으면(실행되지 못했으면) null. */
    static Map<String, Boolean> publicResults(JsonNode judgeResult) {
        if (judgeResult == null) {
            return null;
        }
        Map<String, Boolean> results = new LinkedHashMap<>();
        for (JsonNode testCase : judgeResult.path("cases")) {
            if ("public".equals(testCase.path("visibility").asString())) {
                results.put(testCase.path("name").asString(), testCase.path("passed").asBoolean());
            }
        }
        return results;
    }

    /** 실행되지 못한 답안은 -1, 실행된 답안은 맞은 공개 사례 수. 클수록 낫다. */
    static int score(Map<String, Boolean> results) {
        return results == null ? -1 : (int) results.values().stream().filter(Boolean::booleanValue).count();
    }

    /** 직전 답안과 비교해 무엇이 달라졌는지. 둘 다 실행된 경우에만 쓴다. */
    static String progress(Map<String, Boolean> before, Map<String, Boolean> after) {
        List<String> gained = new ArrayList<>();
        List<String> lost = new ArrayList<>();
        after.forEach((name, passed) -> {
            boolean was = before.getOrDefault(name, false);
            if (passed && !was) {
                gained.add(name);
            } else if (!passed && was) {
                lost.add(name);
            }
        });
        StringBuilder text = new StringBuilder("직전 답안과 비교: 맞은 공개 사례가 " + score(before) + "개에서 "
                + score(after) + "개가 됐습니다.");
        if (!gained.isEmpty()) {
            text.append(" 새로 맞은 사례: ").append(String.join(", ", gained)).append('.');
        }
        if (!lost.isEmpty()) {
            text.append(" 맞다가 틀리게 된 사례: ").append(String.join(", ", lost))
                    .append(". 이 사례들이 다시 맞도록 하면서 나머지를 고쳐야 합니다.");
        }
        return text.toString();
    }

    /**
     * 본문이 공개 사례의 입력이나 기대값을 값 그대로 적어 넣었으면 그 값을 돌려준다. 없으면 null.
     * 값이 세 개 이상인 목록만 본다. 짧은 목록은 정상적인 코드에도 우연히 나온다.
     */
    static String copiedCaseValues(CodingTask task, String body) {
        String compact = body.replaceAll("\\s+", "");
        for (String literal : publicListLiterals(task)) {
            for (String open : List.of("[", "(", "{")) {
                String close = open.equals("[") ? "]" : open.equals("(") ? ")" : "}";
                if (compact.contains(open + literal + close)) {
                    return "[" + literal.replace(",", ", ") + "]";
                }
            }
        }
        return null;
    }

    private static List<String> publicListLiterals(CodingTask task) {
        List<String> literals = new ArrayList<>();
        try {
            for (String line : Files.readAllLines(task.directory().resolve("cases.tsv"), StandardCharsets.UTF_8)) {
                String[] parts = line.split("\t");
                if (parts.length < 4 || !"public".equals(parts[1])) {
                    continue;
                }
                Matcher lists = LIST.matcher(parts[2] + " " + parts[3]);
                while (lists.find()) {
                    String items = lists.group(1).replaceAll("\\s+", "");
                    if (items.split(",").length >= MIN_LITERAL_ITEMS && !literals.contains(items)) {
                        literals.add(items);
                    }
                }
            }
        } catch (IOException e) {
            // 사례 파일을 읽지 못하면 이 검사는 건너뛴다. 판정은 영향받지 않는다.
        }
        return literals;
    }
}
