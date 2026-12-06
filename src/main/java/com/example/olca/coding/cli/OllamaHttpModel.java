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
import java.util.List;
import java.util.Map;

/**
 * Ollama의 /api/chat을 직접 부른다. 서버(스프링) 없이 명령줄에서 실험을 돌릴 때 쓴다.
 * 온도와 응답 길이는 서버 쪽 OllamaAnswerProvider와 같은 값이다.
 */
public class OllamaHttpModel implements AnswerProvider {

    private static final int MAX_ANSWER_TOKENS = 1024;
    private static final int MAX_KEYWORD_TOKENS = 96;
    /** 온도 0에 더해 시드도 고정한다. 그래도 실행 환경에 따라 같은 조건의 답이 달라질 수 있다. */
    static final int SEED = 42;
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    private final URI chatUri;
    private final String model;
    private final Duration timeout;

    public OllamaHttpModel(String baseUrl, String model, Duration timeout) {
        this.chatUri = URI.create(baseUrl.replaceAll("/+$", "") + "/api/chat");
        this.model = model;
        this.timeout = timeout;
    }

    @Override
    public String source(int attempt) {
        return SOURCE_OLCA;
    }

    @Override
    public String answer(AnswerRequest request) throws Exception {
        return ask(request.systemPrompt(), request.userPrompt(), MAX_ANSWER_TOKENS);
    }

    public String keywords(String systemPrompt, String userPrompt) throws Exception {
        return ask(systemPrompt, userPrompt, MAX_KEYWORD_TOKENS);
    }

    private String ask(String systemPrompt, String userPrompt, int maxTokens) throws Exception {
        String body = OBJECT_MAPPER.writeValueAsString(Map.of(
                "model", model,
                "stream", false,
                "options", Map.of("temperature", 0.0, "seed", SEED, "num_predict", maxTokens),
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
