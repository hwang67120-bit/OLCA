package com.example.olca.coding.core;

import java.util.Map;

/**
 * 지정한 시도에는 미리 준비한 응답을 그대로 돌려주고, 나머지 시도는 원래 제공자에게 넘긴다.
 * 실패 전달과 재검증 경로를 답안 품질과 무관하게 시험하기 위한 것이다.
 */
public final class InjectedAnswerProvider implements AnswerProvider {

    private final Map<Integer, String> injectedByAttempt;
    private final AnswerProvider fallback;

    public InjectedAnswerProvider(Map<Integer, String> injectedByAttempt, AnswerProvider fallback) {
        this.injectedByAttempt = Map.copyOf(injectedByAttempt);
        this.fallback = fallback;
    }

    @Override
    public String source(int attempt) {
        return injectedByAttempt.containsKey(attempt) ? SOURCE_INJECTED : fallback.source(attempt);
    }

    @Override
    public String analysis(AnswerRequest request) throws Exception {
        return fallback.analysis(request);
    }

    @Override
    public String answer(AnswerRequest request) throws Exception {
        String injected = injectedByAttempt.get(request.attempt());
        return injected != null ? injected : fallback.answer(request);
    }
}
