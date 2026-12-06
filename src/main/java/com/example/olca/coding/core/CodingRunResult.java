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
        List<Attempt> attempts
) {
    public enum Status {
        PASS_FIRST_TRY("첫 시도 통과"),
        PASS_AFTER_FIX("수정 후 통과"),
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
