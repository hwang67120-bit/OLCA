package com.example.olca.coding.web;

import java.util.Map;

/**
 * injectedAnswers는 검증용이다. 키는 시도 번호(1 또는 2), 값은 모델 응답 대신 쓸 텍스트다.
 */
public record CodingRunRequest(
        String taskId,
        Map<Integer, String> injectedAnswers
) {
}
