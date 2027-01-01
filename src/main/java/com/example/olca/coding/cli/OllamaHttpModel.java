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
 * Ollama의 /api/chat을 직접 부른다. 명령줄 실행기와 시범 서버가 함께 쓴다.
 * 온도와 응답 길이는 서버 쪽 OllamaAnswerProvider와 같은 값이다.
 */
public class OllamaHttpModel implements AnswerProvider {

    private static final int MAX_ANSWER_TOKENS = 1024;
    /** 시드를 지정하지 않았을 때 쓰는 값. 온도 0에 시드를 고정해도 실행 환경에 따라 답이 달라질 수 있다. */
    public static final int DEFAULT_SEED = 42;
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    private final URI chatUri;
    private final String model;
    private final Duration timeout;
    private final int seed;
    private boolean seedPerAttempt;
    private java.util.function.BiConsumer<Integer, String> liveAnswer;

    void onAnswerChunk(java.util.function.BiConsumer<Integer, String> listener) {
        liveAnswer = listener;
    }

    private final boolean freshModel;
    private final double temperature;
    private final URI psUri;
    private final List<Map<String, Object>> sentRequests = new ArrayList<>();

    public OllamaHttpModel(String baseUrl, String model, Duration timeout) {
        this(baseUrl, model, timeout, DEFAULT_SEED);
    }

    public OllamaHttpModel(String baseUrl, String model, Duration timeout, int seed) {
        this(baseUrl, model, timeout, seed, false);
    }

    /**
     * freshModel이 true면 요청마다 모델을 메모리에서 내렸다가 다시 올린 뒤 보낸다. 같은 요청이라도 직전에 무엇을
     * 보냈는지에 따라 응답이 달라지는 것이 실측에서 확인돼, 조건 사이의 비교에서 그 영향을 없애기 위한 것이다.
     */
    public OllamaHttpModel(String baseUrl, String model, Duration timeout, int seed, boolean freshModel) {
        this(baseUrl, model, timeout, seed, freshModel, 0.0);
    }

    /**
     * temperature가 0이면 시드를 바꿔도 응답이 같다(3차 실측). 같은 과제에서 서로 다른 답안을 모으려면 0보다 크게 준다.
     * 조건을 비교하는 실험은 0으로 둔다.
     */
    public OllamaHttpModel(String baseUrl, String model, Duration timeout, int seed, boolean freshModel,
                           double temperature) {
        if (temperature < 0 || temperature > 2) {
            throw new IllegalArgumentException("temperature는 0 이상 2 이하여야 합니다.");
        }
        this.temperature = temperature;
        this.freshModel = freshModel;
        this.psUri = URI.create(baseUrl.replaceAll("/+$", "") + "/api/ps");
        this.chatUri = URI.create(baseUrl.replaceAll("/+$", "") + "/api/chat");
        this.model = model;
        this.timeout = timeout;
        this.seed = seed;
    }

    /** 실제로 보낸 요청의 용도, 모델, 옵션. 설정한 시드가 요청에 실렸는지 실행 기록으로 남기는 데 쓴다. */
    public List<Map<String, Object>> sentRequests() {
        return java.util.Collections.unmodifiableList(new ArrayList<>(sentRequests));
    }

    @Override
    public String source(int attempt) {
        return SOURCE_OLCA;
    }

    /** 답안 요청의 시드를 시도 번호만큼 올린다(1차는 그대로). 후보 선택 흐름에서 후보마다 다른 답을 받기 위한 것이다. */
    public OllamaHttpModel seedPerAttempt() {
        this.seedPerAttempt = true;
        return this;
    }

    @Override
    public String answer(AnswerRequest request) throws Exception {
        return ask("answer-" + request.attempt(), request.systemPrompt(), request.userPrompt(), MAX_ANSWER_TOKENS,
                seedPerAttempt ? seed + request.attempt() - 1 : seed);
    }

    /** 모델을 내리고, 내려간 것이 확인될 때까지(최대 30초) 기다린다. 다음 요청에서 다시 올라온다. */
    private void unload() throws Exception {
        String body = OBJECT_MAPPER.writeValueAsString(Map.of("model", model, "messages", List.of(), "keep_alive", 0));
        HttpResponse<String> response = client.send(HttpRequest.newBuilder(chatUri).timeout(timeout)
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body, StandardCharsets.UTF_8)).build(),
                HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        if (response.statusCode() != 200) {
            throw new IllegalStateException("모델을 내리지 못했습니다. Ollama 응답 " + response.statusCode() + ": " + response.body());
        }
        long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
        while (System.nanoTime() < deadline) {
            HttpResponse<String> loaded = client.send(HttpRequest.newBuilder(psUri).timeout(Duration.ofSeconds(10)).build(),
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            boolean present = false;
            for (JsonNode entry : OBJECT_MAPPER.readTree(loaded.body()).path("models")) {
                String name = entry.path("name").asString("");
                present |= name.equals(model) || name.equals(model + ":latest");
            }
            if (!present) {
                return;
            }
            Thread.sleep(200);
        }
        throw new IllegalStateException("모델이 30초 안에 내려가지 않았습니다: " + model);
    }

    private String ask(String purpose, String systemPrompt, String userPrompt, int maxTokens, int seed) throws Exception {
        Map<String, Object> options = Map.of("temperature", temperature, "seed", seed, "num_predict", maxTokens);
        // 보내기 전에 적어 두고, 응답이 오면 같은 항목에 응답 쪽 기록을 덧붙인다. 실패한 요청은 response 없이 error만 남는다.
        Map<String, Object> sent = new java.util.LinkedHashMap<>();
        sent.put("purpose", purpose);
        sent.put("model", model);
        sent.put("options", options);
        sent.put("freshModel", freshModel);
        // 컨텍스트 크기는 요청에 지정하지 않는다(서버 기본값). 지정하지 않았다는 사실을 남긴다.
        sent.put("numCtxSpecified", options.containsKey("num_ctx"));
        sent.put("numCtx", options.get("num_ctx"));
        sentRequests.add(sent);
        try {
            return send(sent, options, systemPrompt, userPrompt);
        } catch (Exception e) {
            sent.put("error", String.valueOf(e));
            throw e;
        }
    }

    private String send(Map<String, Object> sent, Map<String, Object> options, String systemPrompt, String userPrompt)
            throws Exception {
        // 시간은 기록만 한다(밀리초). 어디에 시간이 드는지 보려는 것이고 요청과 판정에는 쓰지 않는다.
        long started = System.nanoTime();
        if (freshModel) {
            unload();
        }
        sent.put("unloadMillis", (System.nanoTime() - started) / 1_000_000);
        long requested = System.nanoTime();
        String purpose = (String) sent.get("purpose");
        boolean streaming = liveAnswer != null && purpose.startsWith("answer-");
        String body = OBJECT_MAPPER.writeValueAsString(Map.of(
                "model", model,
                "stream", streaming,
                "options", options,
                "messages", List.of(
                        Map.of("role", "system", "content", systemPrompt),
                        Map.of("role", "user", "content", userPrompt))));
        HttpRequest request = HttpRequest.newBuilder(chatUri)
                .timeout(timeout)
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body, StandardCharsets.UTF_8))
                .build();
        if (streaming) {
            int attempt = Integer.parseInt(purpose.substring("answer-".length()));
            var response = client.send(request, HttpResponse.BodyHandlers.ofInputStream());
            try (var input = response.body();
                 var reader = new java.io.BufferedReader(new java.io.InputStreamReader(input, StandardCharsets.UTF_8))) {
                if (response.statusCode() != 200) {
                    checkStatus(response.statusCode(), new String(input.readAllBytes(), StandardCharsets.UTF_8));
                }
                StringBuilder answer = new StringBuilder();
                for (String line; (line = reader.readLine()) != null;) {
                    if (line.isBlank()) continue;
                    JsonNode part = OBJECT_MAPPER.readTree(line);
                    if (part.has("error")) checkStatus(500, part.path("error").asString());
                    JsonNode delta = part.path("message").path("content");
                    if (delta.isString() && !delta.asString().isEmpty()) {
                        answer.append(delta.asString());
                        liveAnswer.accept(attempt, delta.asString());
                    }
                    if (part.path("done").asBoolean(false)) {
                        sent.put("requestMillis", (System.nanoTime() - requested) / 1_000_000);
                        return recordResponse(sent, part, answer.toString());
                    }
                }
                throw new java.io.IOException("Ollama 응답이 완료 신호 없이 끊겼습니다.");
            }
        }
        var response = client.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        sent.put("requestMillis", (System.nanoTime() - requested) / 1_000_000);
        checkStatus(response.statusCode(), response.body());
        JsonNode reply = OBJECT_MAPPER.readTree(response.body());
        JsonNode content = reply.path("message").path("content");
        if (!content.isString()) {
            throw new IllegalStateException("Ollama 응답에 message.content가 없습니다: " + response.body());
        }
        return recordResponse(sent, reply, content.asString());
    }

    private static void checkStatus(int status, String text) throws AnswerProvider.AnswerAborted {
        if (status == 500 && text.contains("token repeat limit reached")) {
            // 서버가 반복 생성을 감지해 스스로 끊은 것이다. 서버 장애와 구분해 알린다.
            throw new AnswerProvider.AnswerAborted("Ollama 응답 500: " + text);
        }
        if (status != 200) {
            throw new IllegalStateException("Ollama 응답 " + status + ": " + text);
        }
    }

    private static String recordResponse(Map<String, Object> sent, JsonNode reply, String content) {
        // 판정에는 쓰지 않고 기록만 한다. 서버가 주지 않은 값은 null이고, 줬는지 여부를 따로 적는다.
        Map<String, Object> received = new java.util.LinkedHashMap<>();
        received.put("doneReasonProvided", reply.path("done_reason").isString());
        received.put("doneReason", reply.path("done_reason").isString() ? reply.path("done_reason").asString() : null);
        received.put("emptyContent", content.isBlank());
        received.put("evalCount", reply.path("eval_count").isNumber() ? reply.path("eval_count").asInt() : null);
        received.put("promptEvalCount",
                reply.path("prompt_eval_count").isNumber() ? reply.path("prompt_eval_count").asInt() : null);
        received.put("servedModel", reply.path("model").isString() ? reply.path("model").asString() : null);
        // 서버가 알려 준 시간(나노초)을 밀리초로 적는다: 모델 올리기, 프롬프트 읽기, 답 생성, 전체.
        for (String[] field : new String[][] {{"load_duration", "loadMillis"}, {"prompt_eval_duration", "promptEvalMillis"},
                {"eval_duration", "evalMillis"}, {"total_duration", "totalMillis"}}) {
            received.put(field[1], reply.path(field[0]).isNumber() ? reply.path(field[0]).asLong() / 1_000_000 : null);
        }
        sent.put("response", received);
        return content;
    }
}
