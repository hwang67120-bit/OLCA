package com.example.olca.coding.core;

/**
 * 답안 본문을 만들어 내는 쪽. 기본 구현은 Ollama 모델이고, 시험에서는 준비한 응답을 돌려주는 구현을 끼운다.
 */
public interface AnswerProvider {

    String SOURCE_OLCA = "olca";
    String SOURCE_INJECTED = "injected";

    /**
     * 해당 시도의 답안이 어디서 오는지. 증적에 그대로 기록된다.
     */
    String source(int attempt);

    String answer(AnswerRequest request) throws Exception;

    /**
     * 모델 서버가 받은 요청의 생성을 스스로 중단했다(같은 토큰을 끝없이 반복하는 경우 등). 서버에 닿지 못한 것과 다르다:
     * 같은 요청을 다시 보내도 같은 결과이고, 모델이 답을 내지 못한 것이다.
     */
    class AnswerAborted extends Exception {
        public AnswerAborted(String message) {
            super(message);
        }
    }

    record AnswerRequest(int attempt, String systemPrompt, String userPrompt) {
    }
}
