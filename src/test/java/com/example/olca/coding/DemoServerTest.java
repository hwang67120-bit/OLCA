package com.example.olca.coding;

import com.example.olca.coding.demo.DemoServer;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

/** 시범 화면 서버. 모델은 가짜 Ollama, 판정은 local, 과제는 시험 전용 과제를 쓴다. */
class DemoServerTest {

    private static final Path PROJECT_ROOT = Path.of("").toAbsolutePath();
    private static final Path TEST_TASKS = PROJECT_ROOT.resolve("src/test/resources/coding-tasks");
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();
    private static final String CORRECT = "```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```";
    private static final String WRONG = "```java\nreturn input.size();\n```";

    @TempDir
    Path runsRoot;

    private HttpServer ollama;
    private HttpServer demo;
    private final List<JsonNode> requests = new ArrayList<>();
    private final List<String> replies = new ArrayList<>();
    private final HttpClient client = HttpClient.newHttpClient();

    @BeforeEach
    void start() throws Exception {
        ollama = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        ollama.createContext("/api/chat", exchange -> {
            String reply;
            synchronized (requests) {
                JsonNode request = OBJECT_MAPPER.readTree(exchange.getRequestBody().readAllBytes());
                requests.add(request);
                reply = request.path("messages").isEmpty() ? "" : replies.isEmpty() ? CORRECT : replies.remove(0);
            }
            respond(exchange, Map.of("message", Map.of("role", "assistant", "content", reply)));
        });
        ollama.createContext("/api/ps", exchange -> respond(exchange, Map.of("models", List.of())));
        ollama.start();

        demo = startDemo(TEST_TASKS);
    }

    private HttpServer startDemo(Path tasks) throws Exception {
        Map<String, String> options = new LinkedHashMap<>();
        options.put("--root", PROJECT_ROOT.toString());
        options.put("--tasks-dir", tasks.toString());
        options.put("--runs-dir", runsRoot.toString());
        options.put("--runtime", "local");
        options.put("--models", "test-model");
        options.put("--ollama-url", "http://127.0.0.1:" + ollama.getAddress().getPort());
        options.put("--port", "0");
        return DemoServer.start(options);
    }

    @AfterEach
    void stop() {
        demo.stop(0);
        ollama.stop(0);
    }

    @Test
    void servesThePageTasksAndPublicCasesOnly() throws Exception {
        HttpResponse<String> page = get("/");
        assertThat(page.statusCode()).isEqualTo(200);
        assertThat(page.body()).contains("OLCA 코드 실행기");

        JsonNode config = OBJECT_MAPPER.readTree(get("/api/config").body());
        assertThat(config.path("models").get(0).asString()).isEqualTo("test-model");
        assertThat(config.path("flows").size()).isEqualTo(2);

        String tasks = get("/api/tasks").body();
        JsonNode sum = null;
        for (JsonNode task : OBJECT_MAPPER.readTree(tasks)) {
            if (task.path("id").asString().equals("java-sum")) {
                sum = task;
            }
        }
        assertThat(sum).isNotNull();
        assertThat(sum.path("examples").size()).isEqualTo(2);
        // 비공개 사례는 이름도 입력도 내보내지 않는다.
        for (String line : Files.readAllLines(TEST_TASKS.resolve("java-sum").resolve("cases.tsv"))) {
            String[] parts = line.split("\t", -1);
            if (parts.length == 4 && !"public".equals(parts[1])) {
                assertThat(tasks).doesNotContain(parts[0]).doesNotContain(parts[2]);
            }
        }
    }

    @Test
    void runsOneTaskAndShowsEachAnswerWithHiddenCasesAsCountsOnly() throws Exception {
        replies.add(WRONG);
        replies.add(CORRECT);
        HttpResponse<String> started = post("/api/runs", Map.of("taskId", "java-sum", "model", "test-model", "flow", "select3"));
        assertThat(started.statusCode()).isEqualTo(202);

        JsonNode progress = waitUntilIdle();
        assertThat(progress.path("lastError").isNull()).isTrue();
        String runId = progress.path("current").path("runId").asString();
        List<String> phases = new ArrayList<>();
        progress.path("events").forEach(event -> phases.add(event.path("phase").asString()));
        assertThat(phases).contains("RUN_STARTED", "ASKING_MODEL", "ATTEMPT_RESULT", "RUN_FINISHED");

        String body = get("/api/runs/" + runId).body();
        JsonNode detail = OBJECT_MAPPER.readTree(body);
        assertThat(detail.path("finished").asBoolean()).isTrue();
        assertThat(detail.path("status").asString()).isEqualTo("PASS_SELECTED");
        assertThat(detail.path("memoryEnabled").asBoolean(true)).isFalse();
        assertThat(detail.path("evidenceCount").asInt(-1)).isZero();
        assertThat(runsRoot.resolve(runId).resolve("memory.json")).doesNotExist();
        assertThat(detail.path("attempts").size()).isEqualTo(2);
        JsonNode first = detail.path("attempts").get(0);
        assertThat(first.path("outcome").asString()).isEqualTo("TESTS_FAILED");
        assertThat(first.path("body").asString()).contains("input.size()");
        assertThat(first.path("cases").path("public").size()).isEqualTo(2);
        JsonNode second = detail.path("attempts").get(1);
        assertThat(second.path("outcome").asString()).isEqualTo("PASSED");
        assertThat(second.path("cases").path("hiddenTotal").asInt()).isPositive();
        assertThat(second.path("cases").path("hiddenPassed").asInt()).isEqualTo(second.path("cases").path("hiddenTotal").asInt());
        for (String line : Files.readAllLines(TEST_TASKS.resolve("java-sum").resolve("cases.tsv"))) {
            String[] parts = line.split("\t", -1);
            if (parts.length == 4 && !"public".equals(parts[1])) {
                assertThat(body).doesNotContain(parts[0]).doesNotContain(parts[2]);
            }
        }
        // 측정과 같은 요청: 후보마다 시드가 하나씩 오르고, 온도는 흐름이 정한 값이다.
        List<JsonNode> answers;
        synchronized (requests) {
            answers = requests.stream().filter(request -> !request.path("messages").isEmpty()).toList();
        }
        assertThat(answers).hasSize(2);
        assertThat(answers.get(0).path("options").path("seed").asInt()).isEqualTo(201);
        assertThat(answers.get(1).path("options").path("seed").asInt()).isEqualTo(202);
        assertThat(answers.get(0).path("options").path("temperature").asDouble()).isEqualTo(0.8);
        assertThat(answers.get(0).path("messages").toString()).doesNotContain("[예시]");
        assertThat(Files.isRegularFile(runsRoot.resolve(runId).resolve("model-requests.json"))).isTrue();

        // 공개 사례는 화면에만 보여 주고 모델 요청에는 넣지 않는다.
        synchronized (requests) {
            assertThat(requests).allSatisfy(request ->
                    assertThat(request.path("messages").toString()).doesNotContain("[예시]"));
        }
    }

    @Test
    void memoryOptionUsesTheSameTraceAsTheCli() throws Exception {
        checkMemoryRequest("빈 목록을 처리한다.", 1);
    }

    @Test
    void enabledMemoryMayReturnNoHits() throws Exception {
        checkMemoryRequest("정수를 합산한다.", 0);
    }

    private void checkMemoryRequest(String requirement, int expectedHits) throws Exception {
        // 검색어가 분명한 임시 과제만 사용한다. 실제 과제와 시험 원본은 그대로 둔다.
        Path tasks = Files.createDirectory(runsRoot.resolve("tasks"));
        Path task = Files.createDirectory(tasks.resolve("java-sum"));
        for (String file : List.of("task.properties", "Solution.java", "Runner.java", "cases.tsv")) {
            Files.copy(TEST_TASKS.resolve("java-sum").resolve(file), task.resolve(file));
        }
        Files.writeString(task.resolve("task.md"), requirement);
        demo.stop(0);
        demo = startDemo(tasks);
        assertThat(OBJECT_MAPPER.readTree(get("/api/config").body()).path("memoryAvailable").asBoolean()).isTrue();
        assertThat(post("/api/runs", Map.of("taskId", "java-sum", "model", "test-model",
                "flow", "select3", "memory", true)).statusCode()).isEqualTo(202);
        JsonNode progress = waitUntilIdle();
        assertThat(progress.path("lastError").isNull()).isTrue();
        String runId = progress.path("current").path("runId").asString();
        Path dir = runsRoot.resolve(runId);
        JsonNode trace = OBJECT_MAPPER.readTree(Files.readString(dir.resolve("memory.json")));
        JsonNode result = OBJECT_MAPPER.readTree(Files.readString(dir.resolve("result.json")));
        int hits = trace.path("hits").size();
        assertThat(hits).isEqualTo(expectedHits);
        assertThat(result.path("selfCheckMode").asString()).isEqualTo("select3");
        assertThat(result.path("memoryEnabled").asBoolean()).isTrue();
        assertThat(result.path("evidenceCount").asInt()).isEqualTo(hits);
        assertThat(progress.path("current").path("evidenceCount").asInt()).isEqualTo(hits);
        JsonNode detail = OBJECT_MAPPER.readTree(get("/api/runs/" + runId).body());
        assertThat(detail.path("evidenceCount").asInt()).isEqualTo(hits);
        assertThat(detail.path("memoryEnabled").asBoolean()).isTrue();
        synchronized (requests) {
            assertThat(requests.stream().filter(r -> !r.path("messages").isEmpty()).toList())
                    .singleElement().satisfies(r -> assertThat(r.path("messages").toString().contains("[참고 사항"))
                            .isEqualTo(expectedHits > 0));
        }
    }

    @Test
    void refusesWhatThePageDidNotOffer() throws Exception {
        assertThat(post("/api/runs", Map.of("taskId", "java-sum", "model", "test-model",
                "flow", "select3", "memory", "true")).statusCode()).isEqualTo(400);
        assertThat(post("/api/runs", Map.of("taskId", "../etc", "model", "test-model", "flow", "select3")).statusCode()).isEqualTo(400);
        assertThat(post("/api/runs", Map.of("taskId", "java-sum", "model", "test-model", "flow", "ex-select3")).statusCode()).isEqualTo(400);
        assertThat(post("/api/runs", Map.of("taskId", "java-sum", "model", "other-model", "flow", "select3")).statusCode()).isEqualTo(400);
        assertThat(post("/api/runs", Map.of("taskId", "java-sum", "model", "test-model", "flow", "guided")).statusCode()).isEqualTo(400);
        assertThat(get("/api/runs/..%2F..%2Fetc").statusCode()).isEqualTo(400);
        assertThat(get("/api/runs/20260101T000000Z-java-sum-abcdef").statusCode()).isEqualTo(404);
        assertThat(get("/nothing").statusCode()).isEqualTo(404);
        synchronized (requests) {
            assertThat(requests).isEmpty();
        }
    }

    private JsonNode waitUntilIdle() throws Exception {
        long deadline = System.nanoTime() + 120_000_000_000L;
        while (System.nanoTime() < deadline) {
            JsonNode progress = OBJECT_MAPPER.readTree(get("/api/progress?since=0").body());
            if (!progress.path("busy").asBoolean()) {
                return progress;
            }
            Thread.sleep(200);
        }
        throw new AssertionError("실행이 끝나지 않았습니다.");
    }

    private HttpResponse<String> get(String path) throws Exception {
        return client.send(HttpRequest.newBuilder(uri(path)).build(), HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
    }

    private HttpResponse<String> post(String path, Map<String, ?> body) throws Exception {
        return client.send(HttpRequest.newBuilder(uri(path)).header("Content-Type", "application/json")
                        .POST(HttpRequest.BodyPublishers.ofString(OBJECT_MAPPER.writeValueAsString(body), StandardCharsets.UTF_8)).build(),
                HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
    }

    private URI uri(String path) {
        return URI.create("http://127.0.0.1:" + demo.getAddress().getPort() + path);
    }

    private static void respond(HttpExchange exchange, Object value) throws java.io.IOException {
        byte[] body = OBJECT_MAPPER.writeValueAsBytes(value);
        exchange.sendResponseHeaders(200, body.length);
        exchange.getResponseBody().write(body);
        exchange.close();
    }
}
