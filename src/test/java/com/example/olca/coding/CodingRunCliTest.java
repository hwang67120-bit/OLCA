package com.example.olca.coding;

import com.example.olca.coding.cli.CodingRunCli;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * 서버(스프링) 없이 명령줄로 실행하는 경로. Ollama 자리는 테스트가 띄운 가짜 HTTP 서버가 대신한다.
 * 테스트 전용 과제(java-sum)만 쓴다.
 */
class CodingRunCliTest {

    private static final Path PROJECT_ROOT = Path.of("").toAbsolutePath();
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    @TempDir
    Path runsRoot;

    private HttpServer ollama;
    private final List<JsonNode> requests = new ArrayList<>();
    private final List<String> replies = new ArrayList<>();

    @BeforeEach
    void startFakeOllama() throws Exception {
        ollama = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        ollama.createContext("/api/chat", exchange -> {
            String reply;
            synchronized (requests) {
                requests.add(OBJECT_MAPPER.readTree(exchange.getRequestBody().readAllBytes()));
                reply = replies.remove(0);
            }
            byte[] body = OBJECT_MAPPER.writeValueAsBytes(Map.of("message", Map.of("role", "assistant", "content", reply)));
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
            exchange.close();
        });
        ollama.start();
    }

    @AfterEach
    void stopFakeOllama() {
        ollama.stop(0);
    }

    @Test
    void runsATaskEndToEndWithoutTheServer() throws Exception {
        replies.add("for loop, total, numbers");
        replies.add("```java\nreturn input.size();\n```");
        replies.add("```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream err = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(err, true, StandardCharsets.UTF_8));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_AFTER_FIX");
        assertThat(result.path("containsInjectedAnswer").asBoolean()).isFalse();
        assertThat(result.path("evidenceCount").asInt()).isEqualTo(1);
        assertThat(Files.isRegularFile(Path.of(result.path("runDirectory").asString(), "result.json"))).isTrue();
        assertThat(err.toString(StandardCharsets.UTF_8)).contains("[SEARCHING_EVIDENCE]", "[RUN_FINISHED");

        assertThat(requests).hasSize(3).allSatisfy(request -> {
            assertThat(request.path("model").asString()).isEqualTo("test-model");
            assertThat(request.path("stream").asBoolean()).isFalse();
            assertThat(request.path("options").path("temperature").asDouble()).isZero();
            assertThat(request.path("options").path("seed").asInt()).isEqualTo(42);
        });
        assertThat(requests.get(2).path("messages").get(1).path("content").asString())
                .contains("[이전 답안의 실행 결과]", "[참고 근거]");
    }

    @Test
    void noEvidenceSkipsTheKeywordCallAndInjectedAnswersAreMarked() throws Exception {
        Path injected = runsRoot.resolve("first.txt");
        Files.writeString(injected, "```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence",
                        "--quiet", "--inject-1", injected.toString()),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_FIRST_TRY");
        assertThat(result.path("containsInjectedAnswer").asBoolean()).isTrue();
        assertThat(result.path("evidenceCount").asInt()).isZero();
        assertThat(requests).isEmpty();
    }

    @Test
    void rejectsBadArguments() {
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        PrintStream sink = new PrintStream(err, true, StandardCharsets.UTF_8);

        assertThat(CodingRunCli.run(new String[] {"--model", "m"}, sink, sink)).isEqualTo(2);
        assertThat(CodingRunCli.run(new String[] {"--task", "java-sum", "--runtime", "host"}, sink, sink)).isEqualTo(2);
        assertThat(err.toString(StandardCharsets.UTF_8)).contains("사용법");
    }

    @Test
    void experimentScriptSummarizesRecordedRuns() throws Exception {
        Path out = runsRoot.resolve("experiment");
        Files.createDirectories(out);
        Files.writeString(out.resolve("runs.jsonl"), String.join("\n",
                run("java-a", false, "PASS_AFTER_FIX", 0),
                run("java-b", false, "FAIL_AFTER_RETRY", 0),
                run("python-a", false, "ENV_UNVERIFIABLE", 0),
                run("python-a", false, "RULE_VIOLATION", 0),
                run("java-a", true, "PASS_FIRST_TRY", 2),
                run("java-b", true, "PASS_AFTER_FIX", 1),
                run("python-a", true, "PASS_FIRST_TRY", 0)) + "\n");

        Process script = new ProcessBuilder("python3", "scripts/experiments/run-matrix.py", "--summarize-only",
                "--out", out.toString()).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(script.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(script.waitFor()).as(output).isZero();

        String summary = Files.readString(out.resolve("summary.md"));
        // 근거 없음: 환경 문제였던 python-a는 뒤의 재실행 기록으로 대체되어 판정된 실행은 3개다.
        assertThat(summary).contains("| m | 근거 없음 | 전체 | 0/3 (0%) | 1/3 (33%) | 1/2 (50%) | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |");
        assertThat(summary).contains("| m | 근거 있음 | 전체 | 2/3 (67%) | 3/3 (100%) | 3/3 (100%) | 1 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |");
        assertThat(summary).contains("근거를 넣어 1차 통과로 바뀐 과제 2개: java-a, python-a",
                "근거를 넣어 최종 통과로 바뀐 과제 2개: java-b, python-a",
                "근거를 넣어 최종 통과를 잃은 과제 0개: 없음");
    }

    private static String run(String task, boolean evidence, String status, int evidenceCount) {
        return "{\"model\":\"m\",\"evidence\":" + evidence + ",\"taskId\":\"" + task
                + "\",\"repeat\":1,\"runtime\":\"docker\",\"status\":\"" + status
                + "\",\"evidenceCount\":" + evidenceCount + ",\"detail\":\"사유\"}";
    }

    private String[] arguments(String... head) {
        List<String> all = new ArrayList<>(List.of(head));
        all.addAll(List.of("--runtime", "local",
                "--ollama-url", "http://127.0.0.1:" + ollama.getAddress().getPort(),
                "--root", PROJECT_ROOT.toString(),
                "--tasks-dir", PROJECT_ROOT.resolve("src/test/resources/coding-tasks").toString(),
                "--evidence-dir", PROJECT_ROOT.resolve("src/test/resources/coding-evidence").toString(),
                "--runs-dir", runsRoot.resolve("runs").toString()));
        return all.toArray(String[]::new);
    }
}
