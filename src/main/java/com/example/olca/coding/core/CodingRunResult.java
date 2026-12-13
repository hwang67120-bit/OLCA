package com.example.olca.coding.core;

import java.util.List;

/**
 * 실행 한 번의 최종 기록. result.json으로 그대로 저장된다.
 */
public record CodingRunResult(
        String runId,
        String taskId,
        Status status,
        String statusLabel,
        boolean repairVerified,
        boolean containsInjectedAnswer,
        String runtime,
        String runDirectory,
        String startedAt,
        String finishedAt,
        String detail,
        String feedbackFile,
        String answerDiffFile,
        int evidenceCount,
        String evidenceFile,
        /** 0이면 기존 흐름(판정 후 재시도 1회). 1 이상이면 자체 검증 흐름이고 값은 스스로 고칠 수 있는 최대 횟수다. */
        int selfCheckFixLimit,
        /** 자체 검증의 방식(basic, guided, diagnose). 기존 흐름이면 null. */
        String selfCheckMode,
        /**
         * 실제로 실행된 방식. 요청한 방식(selfCheckMode)과 다를 수 있다. diagnose를 요청했지만 원인 분석 호출이 모두
         * 실패했거나 빈 글이면 guided, 일부만 전달됐으면 diagnose-partial이다. 기존 흐름이면 null.
         */
        String effectiveSelfCheckMode,
        /** 원인 분석 호출마다 한 줄. 분석을 요청하지 않는 방식이면 빈 목록. */
        List<AnalysisCall> analysisCalls,
        /** 코드 앞에 풀이를 말로 먼저 쓰게 한 실행이면 true. 요청의 글만 다르다. */
        boolean reasoningFirst,
        /** 공개 사례의 입력과 기대값을 첫 요청부터 넣은 실행이면 true. 요청의 글만 다르다. */
        boolean publicExamplesShown,
        List<Attempt> attempts
) {
    /** failure는 전달됐으면 null, 아니면 사유(예외 문자열 또는 "빈 응답"). */
    public record AnalysisCall(int attempt, boolean delivered, String failure) {
    }

    public enum Status {
        PASS_FIRST_TRY("첫 시도 통과"),
        PASS_AFTER_FIX("수정 후 통과"),
        /** 후보 선택 흐름에서 2번째 이후 후보가 공개 사례를 통과해 뽑혔고, 비공개 사례까지 통과했다. 고친 답이 아니다. */
        PASS_SELECTED("후보 선택 후 통과"),
        FAIL_AFTER_RETRY("재시도 후 실패"),
        ENV_UNVERIFIABLE("환경 문제로 검증 불가"),
        RULE_VIOLATION("규칙 위반");

        private final String label;

        Status(String label) {
            this.label = label;
        }

        public String label() {
            return label;
        }
    }

    public record Attempt(
            int attempt,
            String answerSource,
            String outcome,
            String detail,
            boolean unwrappedFromDeclaration,
            int publicFailed,
            int holdoutFailed,
            boolean hardcodingSuspected,
            boolean repeatedPreviousAnswer,
            String imageId,
            String toolchainVersion,
            String command,
            String directory
    ) {
    }
}
