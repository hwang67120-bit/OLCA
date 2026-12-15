package com.example.olca.coding;

import com.example.olca.coding.core.AnswerProvider;

import java.util.Map;

/**
 * 지정한 시도에는 미리 준비한 응답을 그대로 돌려주고, 나머지 시도는 원래 제공자에게 넘긴다.
 * 시험에서 실패 전달과 재검증 경로를 모델 없이 확인하기 위한 것이다.
 */
final class InjectedAnswerProvider implements AnswerProvider {

    private final Map<Integer, String> injectedByAttempt;
    private final AnswerProvider fallback;

    InjectedAnswerProvider(Map<Integer, String> injectedByAttempt, AnswerProvider fallback) {
        this.injectedByAttempt = Map.copyOf(injectedByAttempt);
        this.fallback = fallback;
    }

    @Override
    public String source(int attempt) {
        return injectedByAttempt.containsKey(attempt) ? SOURCE_INJECTED : fallback.source(attempt);
    }

    @Override
    public String answer(AnswerRequest request) throws Exception {
        String injected = injectedByAttempt.get(request.attempt());
        return injected != null ? injected : fallback.answer(request);
    }
}
