package com.example.olca.coding.core;

/**
 * 실행이 지금 어느 단계에 있는지 밖으로 알린다. 판정이나 답안에는 영향을 주지 않는다.
 */
@FunctionalInterface
public interface RunProgressListener {

    RunProgressListener NONE = (runId, taskId, phase, attempt, message) -> {
    };

    void onProgress(String runId, String taskId, Phase phase, int attempt, String message);

    enum Phase {
        RUN_STARTED, SEARCHING_EVIDENCE,
        ASKING_MODEL,
        ANSWER_RECEIVED,
        JUDGE_IMAGE,
        JUDGE_PREPARE,
        JUDGE_RUN,
        JUDGE_COMPARE,
        ATTEMPT_RESULT,
        FEEDBACK_SENT,
        RUN_FINISHED
    }
}
