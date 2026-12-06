package com.example.olca.coding.cli;

import com.example.olca.coding.core.AnswerProvider;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Ollama의 /api/chat을 직접 부른다. 서버(스프링) 없이 명령줄에서 실험을 돌릴 때 쓴다.
 * 온도와 응답 길이는 서버 쪽 OllamaAnswerProvider와 같은 값이다.
 */
public class OllamaHttpModel implements AnswerProvider {

    private static final int MAX_ANSWER_TOKENS = 1024;
    private static final int MAX_KEYWORD_TOKENS = 96;
    private static final int MAX_ANALYSIS_TOKENS = 400;
    /** 시드를 지정하지 않았을 때 쓰는 값. 온도 0에 시드를 고정해도 실행 환경에 따라 답이 달라질 수 있다. */
    public static final int DEFAULT_SEED = 42;
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    private final URI chatUri;
    private final String model;
    private final Duration timeout;
    private final int seed;
    private final List<Map<String, Object>> sentRequests = new ArrayList<>();

    public OllamaHttpModel(String baseUrl, String model, Duration timeout) {
        this(baseUrl, model, timeout, DEFAULT_SEED);
    }

    public OllamaHttpModel(String baseUrl, String model, Duration timeout, int seed) {
        this.chatUri = URI.create(baseUrl.replaceAll("/+$", "") + "/api/chat");
        this.model = model;
        this.timeout = timeout;
        this.seed = seed;
    }

    /** 실제로 보낸 요청의 용도, 모델, 옵션. 설정한 시드가 요청에 실렸는지 실행 기록으로 남기는 데 쓴다. */
    public List<Map<String, Object>> sentRequests() {
        return List.copyOf(sentRequests);
    }

    @Override
    public String source(int attempt) {
        return SOURCE_OLCA;
    }

    @Override
    public String answer(AnswerRequest request) throws Exception {
        return ask("answer-" + request.attempt(), request.systemPrompt(), request.userPrompt(), MAX_ANSWER_TOKENS);
    }

    @Override
    public String analysis(AnswerRequest request) throws Exception {
        return ask("analysis-" + request.attempt(), request.systemPrompt(), request.userPrompt(), MAX_ANALYSIS_TOKENS);
    }

    public String keywords(String systemPrompt, String userPrompt) throws Exception {
        return ask("keywords", systemPrompt, userPrompt, MAX_KEYWORD_TOKENS);
    }

    private String ask(String purpose, String systemPrompt, String userPrompt, int maxTokens) throws Exception {
        Map<String, Object> options = Map.of("temperature", 0.0, "seed", seed, "num_predict", maxTokens);
        sentRequests.add(Map.of("purpose", purpose, "model", model, "options", options));
        String body = OBJECT_MAPPER.writeValueAsString(Map.of(
                "model", model,
                "stream", false,
                "options", options,
                "messages", List.of(
                        Map.of("role", "system", "content", systemPrompt),
                        Map.of("role", "user", "content", userPrompt))));
        HttpResponse<String> response = client.send(HttpRequest.newBuilder(chatUri)
                .timeout(timeout)
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body, StandardCharsets.UTF_8))
                .build(), HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        if (response.statusCode() != 200) {
            throw new IllegalStateException("Ollama 응답 " + response.statusCode() + ": " + response.body());
        }
        JsonNode content = OBJECT_MAPPER.readTree(response.body()).path("message").path("content");
        if (!content.isString()) {
            throw new IllegalStateException("Ollama 응답에 message.content가 없습니다: " + response.body());
        }
        return content.asString();
    }
}
