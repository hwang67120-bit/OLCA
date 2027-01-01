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
        String selfCheckMode,
        boolean memoryEnabled,
        int evidenceCount,
        String runDirectory,
        String startedAt,
        String finishedAt,
        String detail,
        String feedbackFile,
        String answerDiffFile,
        List<Attempt> attempts
) {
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
