package com.example.olca.coding.core;

/**
 * 답안 본문을 만들어 내는 쪽. 기본 구현은 OLCA의 LLM이고, 검증용으로 주입 구현을 끼울 수 있다.
 */
public interface AnswerProvider {

    String SOURCE_OLCA = "olca";
    String SOURCE_INJECTED = "injected";

    /**
     * 해당 시도의 답안이 어디서 오는지. 증적에 그대로 기록된다.
     */
    String source(int attempt);

    String answer(AnswerRequest request) throws Exception;

    record AnswerRequest(int attempt, String systemPrompt, String userPrompt) {
    }
}
