package com.example.olca.coding.core;

import com.example.olca.coding.core.EvidenceFinder.Evidence;
import com.example.olca.coding.core.JudgeRunner.JudgeOutcome;
import tools.jackson.databind.JsonNode;

import java.util.Arrays;
import java.util.List;

/**
 * 답안 요청 프롬프트와, 실패 결과를 다음 시도에 넘기는 피드백 문장을 만든다.
 * 판정기의 기대값 표는 첫 프롬프트에 넣지 않는다.
 */
public final class PromptFactory {

    private PromptFactory() {
    }

    public static String systemPrompt(CodingTask task) {
        return systemPrompt(task, false);
    }

    /**
     * reasonFirst이면 코드 앞에 풀이를 말로 먼저 쓰게 한다. 달라지는 것은 규칙 2뿐이다.
     * 풀이의 내용은 알려 주지 않는다. 무엇을 적을지(처리 순서, 경계 입력)만 일반적인 말로 정한다.
     */
    public static String systemPrompt(CodingTask task, boolean reasonFirst) {
        String languageRule = switch (task.language()) {
            case "python" -> "본문의 들여쓰기는 본문 첫 줄을 기준으로 맞춥니다. 함수 선언(def) 줄과 함수 밖의 코드는 쓰지 않습니다.";
            default -> "메서드 선언, 클래스 선언, import, package는 쓰지 않습니다.";
        };
        return """
                당신은 주어진 함수(메서드) 하나의 본문만 작성하는 코딩 보조입니다.

                규칙:
                1. 본문에 들어갈 코드만 작성합니다. %s
                2. %s
                3. 이름과 입력, 반환 형식은 고정이며 바꿀 수 없습니다.
                4. 특정 입력만 알아보고 정해진 답을 돌려주는 코드는 허용되지 않습니다. 모든 입력에 대해 요구사항대로 동작해야 합니다.
                5. 테스트, 다른 파일, 빌드 설정은 수정 대상이 아닙니다.
                6. 기본 자료구조와 반복문을 사용하세요. 파일, 프로세스, 리플렉션, 동적 실행은 허용되지 않습니다.
                """.formatted(languageRule, reasonFirst ? REASON_FIRST_RULE.formatted(task.language())
                        : "답은 ```%s 코드 블록 하나에만 담고, 그 밖의 설명은 쓰지 않습니다.".formatted(task.language()));
    }

    static final String REASON_FIRST_RULE = "코드를 쓰기 전에 풀이를 말로 먼저 씁니다. 입력을 어떤 순서로 처리해 결과를 만드는지, "
            + "빈 입력이나 값이 하나뿐인 입력에서는 어떻게 되는지를 다섯 줄 안쪽으로 적습니다. 이 설명에는 코드를 쓰지 않습니다. "
            + "그다음 답을 ```%s 코드 블록 하나에 담습니다. 코드 블록은 응답 전체에서 하나뿐이어야 합니다.";

    public static String firstPrompt(CodingTask task, List<Evidence> evidence) {
        return firstPrompt(task, evidence, false);
    }

    public static String firstPrompt(CodingTask task, List<Evidence> evidence, boolean reasonFirst) {
        return firstPrompt(task, evidence, reasonFirst, List.of());
    }

    /** examples가 비어 있지 않으면 과제 설명 바로 뒤에 공개 사례의 입력과 기대값을 넣는다. 달라지는 것은 그 구간뿐이다. */
    public static String firstPrompt(CodingTask task, List<Evidence> evidence, boolean reasonFirst,
                                     List<Example> examples) {
        // 근거는 과제 앞에 둔다. 근거가 있든 없든 프롬프트가 같은 답안 파일과 같은 마지막 지시로 끝나야
        // 두 조건의 차이가 근거의 내용에서만 나온다.
        return evidenceSection(evidence) + firstPrompt(task, reasonFirst, examples);
    }

    /** 공개 사례 하나. 실패했을 때 피드백으로 알려 주는 것과 같은 정보(이름, 입력, 기대값)다. */
    public record Example(String name, String input, String expected) {
    }

    /**
     * 과제의 공개 사례를 읽는다. 비공개 사례는 읽어도 돌려주지 않는다. 판정 도구(judge-tool.py)와 같은 형식으로 읽는다:
     * 탭으로 나눈 이름, 공개 여부, 입력, 기대값.
     */
    public static List<Example> publicExamples(CodingTask task) throws java.io.IOException {
        List<Example> examples = new java.util.ArrayList<>();
        for (String line : java.nio.file.Files.readAllLines(task.directory().resolve("cases.tsv"),
                java.nio.charset.StandardCharsets.UTF_8)) {
            if (line.isBlank()) {
                continue;
            }
            String[] parts = line.split("\t", -1);
            if (parts.length != 4) {
                throw new IllegalStateException("사례 파일의 줄 형식이 다릅니다: " + task.id());
            }
            if ("public".equals(parts[1])) {
                examples.add(new Example(parts[0], parts[2], parts[3]));
            }
        }
        if (examples.isEmpty()) {
            throw new IllegalStateException("공개 사례가 없는 과제입니다: " + task.id());
        }
        return List.copyOf(examples);
    }

    /** 예시 구간. 없으면 빈 문자열이라 프롬프트가 종전과 한 글자도 다르지 않다. */
    static String examplesSection(List<Example> examples) {
        if (examples.isEmpty()) {
            return "";
        }
        StringBuilder section = new StringBuilder("""
                [예시]
                아래 입력에는 아래 기대값이 나와야 합니다. 예시는 확인하는 입력의 일부입니다. 여기에 없는 입력으로도 확인하므로,
                예시의 입력을 알아보고 값을 돌려주는 코드가 아니라 요구사항 전체를 만족하는 코드를 써야 합니다.
                """);
        if (examples.stream().anyMatch(example -> example.input().contains(" | "))) {
            section.append("입력에 값이 여러 개면 \" | \"로 나눠 적었습니다. 순서는 고정된 선언의 매개변수 순서와 같습니다.\n");
        }
        for (Example example : examples) {
            section.append("- ").append(example.name()).append('\n')
                    .append("  입력: ").append(example.input()).append('\n')
                    .append("  기대값: ").append(example.expected()).append('\n');
        }
        return section.append('\n').toString();
    }

    /** 공식 문서에서 찾은 근거. 없으면 빈 문자열이라 프롬프트가 근거 없이 그대로 나간다. */
    static String evidenceSection(List<Evidence> evidence) {
        if (evidence.isEmpty()) {
            return "";
        }
        StringBuilder section = new StringBuilder("""
                [참고 근거]
                아래는 공식 문서에서 찾은 예제입니다. 과제의 답이 아니라 참고 자료이며, 과제와 맞지 않는 것은 무시하세요.
                그대로 옮기지 말고, 고정된 선언과 요구사항에 맞는 본문을 직접 작성하세요.
                """);
        int number = 1;
        for (Evidence item : evidence) {
            section.append("\n(").append(number++).append(") 출처: ").append(item.sourceUrl())
                    .append(" — ").append(item.heading())
                    .append("executed".equals(item.verified()) ? " (실행 확인됨)" : " (문법만 확인됨)").append('\n');
            if (!item.context().isBlank()) {
                section.append("설명: ").append(item.context()).append('\n');
            }
            section.append(item.code().strip()).append('\n');
        }
        return section.append('\n').toString();
    }

    public static String firstPrompt(CodingTask task) {
        return firstPrompt(task, false);
    }

    /** reasonFirst이면 마지막 확인 문장만 달라진다(말로 먼저 쓴 뒤 코드 블록 하나). */
    public static String firstPrompt(CodingTask task, boolean reasonFirst) {
        return firstPrompt(task, reasonFirst, List.of());
    }

    public static String firstPrompt(CodingTask task, boolean reasonFirst, List<Example> examples) {
        return """
                [과제]
                %s

                %s[고정된 선언]
                %s

                [답안 파일]
                아래 파일에서 %s 줄과 %s 줄 사이에 들어갈 코드만 작성하세요.
                파일 전체나 선언을 다시 쓰지 말고, 두 표시 줄도 답에 넣지 마세요.

                %s

                다시 확인: %s import, 클래스, 선언, 표시 줄은 쓰지 않습니다.
                """.formatted(task.requirement(), examplesSection(examples), task.signature(),
                CodingTask.BODY_BEGIN, CodingTask.BODY_END, task.template(),
                reasonFirst ? "풀이를 말로 먼저 쓴 뒤, 두 표시 줄 사이에 들어갈 코드만 담은 코드 블록 하나를 씁니다."
                        : "답은 두 표시 줄 사이에 들어갈 코드만 담은 코드 블록 하나입니다.");
    }

    public static String retryPrompt(CodingTask task, List<Evidence> evidence, String previousAnswer,
                                     String feedback) {
        return retryPrompt(task, evidence, previousAnswer, feedback, false);
    }

    public static String retryPrompt(CodingTask task, List<Evidence> evidence, String previousAnswer,
                                     String feedback, boolean reasonFirst) {
        return retryPrompt(task, evidence, previousAnswer, feedback, reasonFirst, List.of());
    }

    public static String retryPrompt(CodingTask task, List<Evidence> evidence, String previousAnswer,
                                     String feedback, boolean reasonFirst, List<Example> examples) {
        return firstPrompt(task, evidence, reasonFirst, examples) + """

                [이전 답안]
                %s

                [이전 답안의 실행 결과]
                %s

                위 결과를 보고 본문을 고쳐서, 고친 본문 전체를 코드 블록 하나로 다시 보내세요.
                이전 답안과 같은 코드를 다시 보내면 같은 결과가 나옵니다. 실패한 사례의 기대값이 나오도록 동작을 바꿔야 합니다.
                """.formatted(previousAnswer.strip(), feedback.strip());
    }

    /** 자체 검증에서 고칠 때 쓰는 요청. 공식 판정 전에 직접 실행해 본 결과만 담는다. */
    public static String selfCheckPrompt(CodingTask task, List<Evidence> evidence, String previousAnswer,
                                         String feedback) {
        return firstPrompt(task, evidence) + """

                [이전 답안]
                %s

                [제출 전에 이전 답안을 직접 실행해 본 결과]
                %s

                이 답안은 아직 제출되지 않았습니다. 위 실행 결과가 보여 주는 문제를 고쳐서, 고친 본문 전체를 코드 블록 하나로 다시 보내세요.
                이전 답안과 같은 코드를 다시 보내면 같은 결과가 나옵니다. 실패한 사례의 기대값이 나오도록 동작을 바꿔야 합니다.
                """.formatted(previousAnswer.strip(), feedback.strip());
    }

    /** 자체 검증에서 이전과 같은 본문을 다시 받았을 때 덧붙이는 글. 풀이는 알려 주지 않는다. */
    public static final String REPEATED_BODY_NOTICE = """
            [같은 본문]
            방금 보낸 본문은 그 전 답안과 글자까지 같아서 실행 결과도 같습니다.
            같은 코드를 또 보내지 마세요. 위에서 실패한 사례가 왜 그런 결과를 내는지 코드에서 찾아, 동작이 달라지도록 고쳐야 합니다.""";

    public static final String ANALYSIS_SYSTEM_PROMPT =
            "당신은 코드가 입력을 처리하는 과정을 한 단계씩 따라가며 틀린 원인을 찾는 검토자입니다. 코드를 고치지 않고 원인만 씁니다.";

    /** 고치기 전에 원인을 먼저 쓰게 하는 요청. 어떻게 고칠지는 묻지 않는다. */
    public static String analysisPrompt(CodingTask task, String previousAnswer, String feedback) {
        return """
                [요구사항]
                %s

                [고정된 선언]
                %s

                [이전 답안의 본문]
                %s

                [이전 답안을 직접 실행해 본 결과]
                %s

                코드를 고치지 마세요. 코드 블록도 쓰지 마세요.
                실패한 사례 중 입력이 가장 짧은 것 하나를 골라, 이전 답안이 그 입력을 처리하는 과정을 한 단계씩 따라가세요.
                그런 다음 (1) 어느 줄이나 조건에서 결과가 기대값과 달라지는지, (2) 그 부분이 요구사항의 어느 문장과 어긋나는지를 다섯 문장 이내로 쓰세요.
                """.formatted(task.requirement(), task.signature(), previousAnswer.strip(), feedback.strip());
    }

    /** 자체 검증의 실행 결과에 예외가 난 줄까지 붙인 것. answerFile은 실행한 답안 파일이다. */
    public static String selfCheckFeedback(JudgeOutcome outcome, java.nio.file.Path answerFile) {
        if (outcome.kind() == JudgeRunner.Kind.TESTS_FAILED || outcome.kind() == JudgeRunner.Kind.PASSED) {
            return failedCases(outcome.result(), false, answerFile);
        }
        return selfCheckFeedback(outcome);
    }

    /** 자체 검증의 실행 결과. 공개 사례만 담고, 비공개 사례에 대해서는 개수조차 알리지 않는다. */
    public static String selfCheckFeedback(JudgeOutcome outcome) {
        if (outcome.kind() == JudgeRunner.Kind.RULE_VIOLATION) {
            return "허용되지 않은 연산을 써서 실행하지 않았습니다: " + outcome.detail().strip()
                    + "\n이 연산을 쓰지 말고, 허용된 목록·집합·사전 연산과 반복문으로 같은 동작을 구현하세요.";
        }
        if (outcome.kind() == JudgeRunner.Kind.TESTS_FAILED || outcome.kind() == JudgeRunner.Kind.PASSED) {
            return failedCases(outcome.result(), false, null);
        }
        return judgeFeedback(outcome);
    }

    public static String formatErrorFeedback(String reason) {
        return "응답에서 메서드 본문을 꺼낼 수 없었습니다: " + reason
                + "\n이 응답은 실행하지 않았습니다. 고정 선언을 유지하고 본문만 다시 보내세요."
                + "\n본문만 코드 블록 하나에 담아 보내야 합니다.";
    }

    public static String judgeFeedback(JudgeOutcome outcome) {
        return switch (outcome.kind()) {
            case COMPILE_ERROR -> "컴파일(문법) 오류가 발생했습니다.\n" + outcome.detail();
            case TIMEOUT -> "테스트가 제한 시간 안에 끝나지 않았습니다. 무한 반복이나 지나치게 느린 처리가 없는지 확인하세요.";
            case CRASHED -> outcome.detail();
            case TESTS_FAILED -> failedCases(outcome.result(), true, null);
            default -> outcome.detail();
        };
    }

    private static String failedCases(JsonNode result, boolean mentionHidden, java.nio.file.Path answerFile) {
        StringBuilder feedback = new StringBuilder("실행은 됐지만 일부 사례가 실패했습니다.\n");
        int hiddenFailures = 0;
        for (JsonNode testCase : result.path("cases")) {
            if (testCase.path("passed").asBoolean()) {
                continue;
            }
            if (!"public".equals(testCase.path("visibility").asString())) {
                hiddenFailures++;
                continue;
            }
            feedback.append("- ").append(testCase.path("name").asString()).append('\n')
                    .append("  입력: ").append(testCase.path("input").asString()).append('\n')
                    .append("  기대값: ").append(testCase.path("expected").asString()).append('\n');
            if (testCase.path("error").isNull()) {
                String actual = testCase.path("actual").isNull() ? "null" : testCase.path("actual").asString();
                feedback.append("  실제값: ").append(actual).append('\n');
                String difference = listDifference(testCase.path("expected").asString(), actual);
                if (difference != null) {
                    feedback.append("  차이: ").append(difference).append('\n');
                }
            } else {
                String error = testCase.path("error").asString();
                feedback.append("  실행 중 예외: ").append(SelfCheckGuide.withoutLocation(error)).append('\n');
                String failingLine = SelfCheckGuide.failingLine(error, answerFile);
                if (failingLine != null) {
                    feedback.append("  예외가 난 줄: ").append(failingLine).append('\n');
                }
            }
            if (testCase.path("inputMutated").asBoolean()) {
                feedback.append("  입력 목록이 호출 후에 바뀌었습니다. 입력은 변경하면 안 됩니다.\n");
            }
        }
        if (hiddenFailures > 0 && mentionHidden) {
            feedback.append("- 공개되지 않은 추가 확인 사례 ").append(hiddenFailures)
                    .append("개가 실패했습니다. 세부 내용은 제공하지 않습니다. 특정 입력이 아니라 요구사항 전체를 만족해야 합니다.\n");
        }
        return feedback.toString();
    }

    /** 기대값과 실제값이 둘 다 목록일 때, 어떤 종류로 틀렸는지만 알려 준다. 답은 알려 주지 않는다. */
    static String listDifference(String expected, String actual) {
        List<String> expectedItems = listItems(expected);
        List<String> actualItems = listItems(actual);
        if (expectedItems == null || actualItems == null || expectedItems.equals(actualItems)) {
            return null;
        }
        if (expectedItems.stream().sorted().toList().equals(actualItems.stream().sorted().toList())) {
            return "들어 있는 값은 같고 순서만 다릅니다.";
        }
        if (expectedItems.stream().distinct().sorted().toList()
                .equals(actualItems.stream().distinct().sorted().toList())) {
            return "값의 종류는 같지만 개수가 다릅니다. (기대 " + expectedItems.size() + "개, 실제 "
                    + actualItems.size() + "개)";
        }
        // 기대값과 실제값에 이미 드러나 있는 차이를 짚어 줄 뿐, 새로 알려 주는 값은 없다.
        List<String> extra = actualItems.stream().distinct().filter(item -> !expectedItems.contains(item)).toList();
        List<String> missing = expectedItems.stream().distinct().filter(item -> !actualItems.contains(item)).toList();
        if (!extra.isEmpty() && missing.isEmpty()) {
            return "기대값에 없어야 할 값이 실제값에 들어 있습니다: " + extra;
        }
        if (extra.isEmpty() && !missing.isEmpty()) {
            return "기대값에 있는 값이 실제값에 빠져 있습니다: " + missing;
        }
        return null;
    }

    private static List<String> listItems(String text) {
        String trimmed = text == null ? "" : text.strip();
        if (!trimmed.startsWith("[") || !trimmed.endsWith("]")) {
            return null;
        }
        String inner = trimmed.substring(1, trimmed.length() - 1).strip();
        return inner.isEmpty() ? List.of() : Arrays.stream(inner.split(",")).map(String::strip).toList();
    }
}
