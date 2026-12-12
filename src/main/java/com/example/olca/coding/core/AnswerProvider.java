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

    /**
     * 고치기 전에 이전 답안이 왜 틀렸는지 글로 쓰게 하는 요청. 답안이 아니라 분석 글을 돌려준다.
     * 지원하지 않는 구현은 null을 돌려주고, 그러면 분석 없이 바로 고치게 한다.
     */
    default String analysis(AnswerRequest request) throws Exception {
        return null;
    }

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
