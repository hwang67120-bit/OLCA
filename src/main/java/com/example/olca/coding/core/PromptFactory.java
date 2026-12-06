package com.example.olca.coding.core;

import com.example.olca.coding.core.JudgeRunner.JudgeOutcome;
import tools.jackson.databind.JsonNode;

/**
 * 답안 요청 프롬프트와, 실패 결과를 다음 시도에 넘기는 피드백 문장을 만든다.
 * 판정기의 기대값 표는 첫 프롬프트에 넣지 않는다.
 */
public final class PromptFactory {

    private PromptFactory() {
    }

    public static String systemPrompt(CodingTask task) {
        String languageRule = switch (task.language()) {
            case "python" -> "본문의 들여쓰기는 본문 첫 줄을 기준으로 맞춥니다. 함수 선언(def) 줄과 함수 밖의 코드는 쓰지 않습니다.";
            default -> "메서드 선언, 클래스 선언, import, package는 쓰지 않습니다.";
        };
        return """
                당신은 주어진 함수(메서드) 하나의 본문만 작성하는 코딩 보조입니다.

                규칙:
                1. 본문에 들어갈 코드만 작성합니다. %s
                2. 답은 ```%s 코드 블록 하나에만 담고, 그 밖의 설명은 쓰지 않습니다.
                3. 이름과 입력, 반환 형식은 고정이며 바꿀 수 없습니다.
                4. 특정 입력만 알아보고 정해진 답을 돌려주는 코드는 허용되지 않습니다. 모든 입력에 대해 요구사항대로 동작해야 합니다.
                5. 테스트, 다른 파일, 빌드 설정은 수정 대상이 아닙니다.
                6. 기본 자료구조와 반복문을 사용하세요. 파일, 프로세스, 리플렉션, 동적 실행은 허용되지 않습니다.
                """.formatted(languageRule, task.language());
    }

    public static String firstPrompt(CodingTask task) {
        return """
                [과제]
                %s

                [고정된 선언]
                %s

                [답안 파일]
                아래 파일에서 %s 줄과 %s 줄 사이에 들어갈 코드만 작성하세요.
                파일 전체나 선언을 다시 쓰지 말고, 두 표시 줄도 답에 넣지 마세요.

                %s
                """.formatted(task.requirement(), task.signature(),
                CodingTask.BODY_BEGIN, CodingTask.BODY_END, task.template());
    }

    public static String retryPrompt(CodingTask task, String previousAnswer, String feedback) {
        return firstPrompt(task) + """

                [이전 답안]
                %s

                [이전 답안의 실행 결과]
                %s

                위 결과를 보고 본문을 고쳐서, 고친 본문 전체를 코드 블록 하나로 다시 보내세요.
                """.formatted(previousAnswer.strip(), feedback.strip());
    }

    public static String formatErrorFeedback(String reason) {
        return "응답에서 메서드 본문을 꺼낼 수 없었습니다: " + reason
                + "\n본문만 코드 블록 하나에 담아 보내야 합니다.";
    }

    public static String judgeFeedback(JudgeOutcome outcome) {
        return switch (outcome.kind()) {
            case COMPILE_ERROR -> "컴파일(문법) 오류가 발생했습니다.\n" + outcome.detail();
            case TIMEOUT -> "테스트가 제한 시간 안에 끝나지 않았습니다. 무한 반복이나 지나치게 느린 처리가 없는지 확인하세요.";
            case CRASHED -> outcome.detail();
            case TESTS_FAILED -> failedCases(outcome.result());
            default -> outcome.detail();
        };
    }

    private static String failedCases(JsonNode result) {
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
                feedback.append("  실제값: ")
                        .append(testCase.path("actual").isNull() ? "null" : testCase.path("actual").asString())
                        .append('\n');
            } else {
                feedback.append("  실행 중 예외: ").append(testCase.path("error").asString()).append('\n');
            }
            if (testCase.path("inputMutated").asBoolean()) {
                feedback.append("  입력 목록이 호출 후에 바뀌었습니다. 입력은 변경하면 안 됩니다.\n");
            }
        }
        if (hiddenFailures > 0) {
            feedback.append("- 공개되지 않은 추가 확인 사례 ").append(hiddenFailures)
                    .append("개가 실패했습니다. 세부 내용은 제공하지 않습니다. 특정 입력이 아니라 요구사항 전체를 만족해야 합니다.\n");
        }
        return feedback.toString();
    }
}
