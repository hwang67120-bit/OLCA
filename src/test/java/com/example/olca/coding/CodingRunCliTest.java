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
    /** null이면 가짜 서버가 done_reason을 주지 않는다. */
    private volatile String doneReason;

    private static final String SUM_BODY =
            "```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```";

    @BeforeEach
    void startFakeOllama() throws Exception {
        ollama = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        ollama.createContext("/api/chat", exchange -> {
            String reply;
            synchronized (requests) {
                JsonNode request = OBJECT_MAPPER.readTree(exchange.getRequestBody().readAllBytes());
                requests.add(request);
                // 모델을 내리는 요청(keep_alive 0, 메시지 없음)은 준비한 응답을 쓰지 않는다.
                reply = request.path("messages").isEmpty() ? "" : replies.isEmpty() ? SUM_BODY : replies.remove(0);
            }
            if (reply.startsWith("!500:")) {
                // 준비한 응답이 이 표시로 시작하면 서버 오류를 흉내 낸다.
                byte[] error = OBJECT_MAPPER.writeValueAsBytes(Map.of("error", reply.substring(5)));
                exchange.sendResponseHeaders(500, error.length);
                exchange.getResponseBody().write(error);
                exchange.close();
                return;
            }
            Map<String, Object> answer = new java.util.LinkedHashMap<>();
            answer.put("message", Map.of("role", "assistant", "content", reply));
            if (doneReason != null) {
                answer.put("done_reason", doneReason);
            }
            boolean wantsLogprobs;
            synchronized (requests) {
                wantsLogprobs = requests.get(requests.size() - 1).path("logprobs").asBoolean(false);
            }
            if (wantsLogprobs) {
                // 낱말 하나를 토큰 하나로 보고, 1위와 2위 후보의 로그 확률을 -0.1과 -0.3으로 돌려준다.
                List<Map<String, Object>> tokens = new ArrayList<>();
                for (String word : reply.split("\\s+")) {
                    tokens.add(Map.of("token", word, "logprob", -0.1, "top_logprobs", List.of(
                            Map.of("token", word, "logprob", -0.1), Map.of("token", "?", "logprob", -0.3))));
                }
                answer.put("logprobs", tokens);
            }
            byte[] body = OBJECT_MAPPER.writeValueAsBytes(answer);
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
            exchange.close();
        });
        ollama.createContext("/api/tags", exchange -> respond(exchange,
                Map.of("models", List.of(Map.of("name", "test-model:latest", "digest", "abc123")))));
        ollama.createContext("/api/ps", exchange -> respond(exchange, Map.of("models", List.of())));
        ollama.createContext("/api/version", exchange -> respond(exchange, Map.of("version", "0.0.test")));
        ollama.start();
    }

    @AfterEach
    void stopFakeOllama() {
        ollama.stop(0);
    }

    @Test
    void runsATaskEndToEndAgainstTheModelServer() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        replies.add("```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream err = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--seed", "20261206"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(err, true, StandardCharsets.UTF_8));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_AFTER_FIX");
        assertThat(result.path("containsInjectedAnswer").asBoolean()).isFalse();
        assertThat(Files.isRegularFile(Path.of(result.path("runDirectory").asString(), "result.json"))).isTrue();
        assertThat(err.toString(StandardCharsets.UTF_8)).contains("[ASKING_MODEL 1차]", "[RUN_FINISHED");

        assertThat(requests).hasSize(2).allSatisfy(request -> {
            assertThat(request.path("model").asString()).isEqualTo("test-model");
            assertThat(request.path("stream").asBoolean()).isFalse();
            assertThat(request.path("options").path("temperature").asDouble()).isZero();
            assertThat(request.path("options").path("seed").asInt()).isEqualTo(20261206);
        });
        // 실제로 나간 요청의 시드가 실행 폴더에 남는다.
        JsonNode sent = OBJECT_MAPPER.readTree(Files.readString(
                Path.of(result.path("runDirectory").asString(), "model-requests.json")));
        assertThat(sent.path("requests")).hasSize(2).allSatisfy(request ->
                assertThat(request.path("options").path("seed").asInt()).isEqualTo(20261206));
        assertThat(sent.path("requests").get(0).path("purpose").asString()).isEqualTo("answer-1");
        assertThat(sent.path("requests").get(1).path("purpose").asString()).isEqualTo("answer-2");
        assertThat(requests.get(1).path("messages").get(1).path("content").asString())
                .contains("[이전 답안의 실행 결과]");
    }

    @Test
    void freshModelUnloadsTheModelBeforeEveryRequest() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--fresh-model"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_AFTER_FIX");
        // 답안 요청마다 그 앞에 모델을 내리는 요청(keep_alive 0, 메시지 없음)이 나간다.
        assertThat(requests).extracting(request -> request.path("messages").size()).containsExactly(0, 2, 0, 2);
        assertThat(requests.get(0).path("keep_alive").asInt(-1)).isZero();
        assertThat(requests.get(2).path("keep_alive").asInt(-1)).isZero();
        JsonNode sent = OBJECT_MAPPER.readTree(Files.readString(
                Path.of(result.path("runDirectory").asString(), "model-requests.json")));
        assertThat(sent.path("requests")).hasSize(2).allSatisfy(request ->
                assertThat(request.path("freshModel").asBoolean()).isTrue());
    }

    @Test
    void responseCutoffSignalsAreRecordedWithoutChangingTheVerdict() throws Exception {
        doneReason = "length";
        replies.add("```java\nreturn input.size();\n```");
        replies.add("");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        // 기록만 한다. 빈 응답은 전과 같이 형식 오류로 끝난다.
        assertThat(result.path("status").asString()).isEqualTo("FAIL_AFTER_RETRY");
        JsonNode sent = OBJECT_MAPPER.readTree(Files.readString(
                Path.of(result.path("runDirectory").asString(), "model-requests.json")));
        assertThat(sent.path("requests")).hasSize(2).allSatisfy(request -> {
            assertThat(request.path("response").path("doneReasonProvided").asBoolean()).isTrue();
            assertThat(request.path("response").path("doneReason").asString()).isEqualTo("length");
            // 컨텍스트 크기는 요청에 지정하지 않았고, 그 사실이 남는다.
            assertThat(request.path("numCtxSpecified").asBoolean()).isFalse();
            assertThat(request.path("numCtx").isNull()).isTrue();
            assertThat(request.path("options").has("num_ctx")).isFalse();
        });
        assertThat(requests).allSatisfy(request -> assertThat(request.path("options").has("num_ctx")).isFalse());
        assertThat(sent.path("requests").get(0).path("response").path("emptyContent").asBoolean()).isFalse();
        assertThat(sent.path("requests").get(1).path("response").path("emptyContent").asBoolean()).isTrue();

        // 서버가 done_reason을 주지 않으면 '주지 않음'으로 구분해 남긴다.
        doneReason = null;
        out.reset();
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));
        JsonNode plain = OBJECT_MAPPER.readTree(Files.readString(Path.of(
                OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8)).path("runDirectory").asString(),
                "model-requests.json")));
        assertThat(plain.path("requests").get(0).path("response").path("doneReasonProvided").asBoolean()).isFalse();
        assertThat(plain.path("requests").get(0).path("response").path("doneReason").isNull()).isTrue();
    }



    @Test
    void candidatesRaiseTheSeedPerCandidateAndNeedATemperature() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        replies.add("```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--temperature", "0.8", "--seed", "301", "--candidates", "3"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_SELECTED");
        assertThat(requests).hasSize(2);
        assertThat(requests.get(0).path("options").path("seed").asInt()).isEqualTo(301);
        assertThat(requests.get(1).path("options").path("seed").asInt()).isEqualTo(302);
        // 두 요청은 시드만 다르다. 실패 내용이 다음 후보에 전달되지 않는다.
        assertThat(requests.get(1).path("messages")).isEqualTo(requests.get(0).path("messages"));

        // 서버가 반복 생성을 끊은 후보(500, token repeat limit)는 버리고 다음 후보를 받는다. 다른 500은 검증 불가다.
        requests.clear();
        replies.add("!500:prediction aborted, token repeat limit reached");
        ByteArrayOutputStream afterAbort = new ByteArrayOutputStream();
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--temperature", "0.8", "--seed", "301", "--candidates", "3"),
                new PrintStream(afterAbort, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));
        JsonNode recovered = OBJECT_MAPPER.readTree(afterAbort.toString(StandardCharsets.UTF_8));
        assertThat(recovered.path("status").asString()).isEqualTo("PASS_SELECTED");
        assertThat(recovered.path("attempts").get(0).path("outcome").asString()).isEqualTo("ANSWER_ABORTED");
        replies.add("!500:out of memory");
        ByteArrayOutputStream afterError = new ByteArrayOutputStream();
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--temperature", "0.8", "--seed", "301", "--candidates", "3"),
                new PrintStream(afterError, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));
        assertThat(OBJECT_MAPPER.readTree(afterError.toString(StandardCharsets.UTF_8)).path("status").asString())
                .isEqualTo("ENV_UNVERIFIABLE");

        // 온도 0에서는 후보가 모두 같은 답이라 거부한다. 재시도 횟수 변경과도 함께 쓸 수 없다.
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--candidates", "3"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(err, true, StandardCharsets.UTF_8))).isEqualTo(2);
        assertThat(err.toString(StandardCharsets.UTF_8)).contains("0보다 큰 --temperature");
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--temperature", "0.8", "--retries", "2", "--candidates", "3"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(new ByteArrayOutputStream()))).isEqualTo(2);
    }

    @Test
    void temperatureIsSentAndRecordedAndDefaultsToZero() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet",
                        "--temperature", "0.7", "--seed", "201"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        assertThat(requests).isNotEmpty().allSatisfy(request -> {
            assertThat(request.path("options").path("temperature").asDouble()).isEqualTo(0.7);
            assertThat(request.path("options").path("seed").asInt()).isEqualTo(201);
        });
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        JsonNode sent = OBJECT_MAPPER.readTree(Files.readString(
                Path.of(result.path("runDirectory").asString(), "model-requests.json")));
        assertThat(sent.path("requests")).isNotEmpty().allSatisfy(request ->
                assertThat(request.path("options").path("temperature").asDouble()).isEqualTo(0.7));

        requests.clear();
        replies.add("```java\nreturn input.size();\n```");
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--quiet"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(new ByteArrayOutputStream()));
        assertThat(requests).isNotEmpty().allSatisfy(request ->
                assertThat(request.path("options").path("temperature").asDouble()).isZero());

        ByteArrayOutputStream errors = new ByteArrayOutputStream();
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--temperature", "3"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(errors, true, StandardCharsets.UTF_8))).isNotZero();
        assertThat(errors.toString(StandardCharsets.UTF_8)).contains("--temperature");
    }


    @Test
    void rejectsBadArguments() {
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        PrintStream sink = new PrintStream(err, true, StandardCharsets.UTF_8);

        assertThat(CodingRunCli.run(new String[] {"--model", "m"}, sink, sink)).isEqualTo(2);
        assertThat(CodingRunCli.run(new String[] {"--task", "java-sum", "--runtime", "host"}, sink, sink)).isEqualTo(2);
        assertThat(CodingRunCli.run(new String[] {"--task", "java-sum", "--model", "m", "--seed", "x"}, sink, sink))
                .isEqualTo(2);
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

        Process script = new ProcessBuilder("python3", "ml/run.py", "evaluation.run_matrix", "--summarize-only",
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



    @Test
    void experimentScriptSeparatesTheWaysARunEnded() throws Exception {
        Path out = runsRoot.resolve("paths");
        Files.createDirectories(out);
        Files.writeString(out.resolve("runs.jsonl"), String.join("\n",
                seeded("java-a", 1, false, "PASS_AFTER_FIX", false, "FORMAT_ERROR", "PASSED"),
                seeded("java-a", 1, true, "PASS_AFTER_FIX", false, "TESTS_FAILED", "PASSED"),
                seeded("java-a", 2, false, "FAIL_AFTER_RETRY", true, "TESTS_FAILED", "TESTS_FAILED"),
                seeded("java-a", 2, true, "FAIL_AFTER_RETRY", false, "FORMAT_ERROR", "FORMAT_ERROR"),
                seeded("java-b", 1, false, "FAIL_AFTER_RETRY", false, "COMPILE_ERROR", "TESTS_FAILED"),
                seeded("java-b", 1, true, "RULE_VIOLATION", false, "RULE_VIOLATION"),
                seeded("java-b", 2, false, "ENV_UNVERIFIABLE", false),
                seeded("java-b", 2, true, "PASS_FIRST_TRY", false, "PASSED")) + "\n");

        Process script = new ProcessBuilder("python3", "ml/run.py", "evaluation.run_matrix", "--summarize-only",
                "--out", out.toString()).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(script.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(script.waitFor()).as(output).isZero();

        String summary = Files.readString(out.resolve("summary.md"));
        assertThat(summary).contains(
                "| m | 근거 없음 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |",
                "| m | 근거 있음 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |",
                "| java-a | 형식 오류 후 통과 → 고쳐서 통과 | 같은 본문 반복 후 실패 → 형식 오류만 반복 |",
                "| java-b | 고쳤지만 실패 → 규칙 위반 | 환경 문제 → 1차 통과 |",
                "기록된 실행 8회 중 집계 대상 실행 7회(답안 실행 전에 중단된 규칙 위반 포함), 제외 1회",
                "| m | 2 | 근거 없음 | 0/1 (0%) | 0/1 (0%) | 1 |",
                "- m · 근거 없음 · java-b · 시드 2 · 환경 문제: 사유",
                // 집계 대상, 형식 오류를 겪은 실행, 연산이 차단된 적 있는 실행, 답안 테스트가 돈 실행, 근거 예제가 들어간 실행, 최종 통과, 테스트가 돈 실행 중 통과
                "| m | 근거 없음 | 3 | 1 | 0 | 3 | 0 | 1 | 1/3 (33%) |",
                "| m | 근거 있음 | 4 | 1 | 0 | 2 | 0 | 2 | 2/2 (100%) |",
                "근거 예제가 실제로 들어간 짝 0개만 보면");
        // 환경 문제로 빠진 java-b 시드 2는 짝에 들어가지 않는다.
        assertThat(summary).contains("### m (짝 3개)", "| 전체 | 3 | 최종 통과 | 1 | 0 | 0 | 2 |");
    }

    private static String seeded(String task, int seed, boolean evidence, String status, boolean repeated,
                                 String... outcomes) {
        return "{\"model\":\"m\",\"evidence\":" + evidence + ",\"taskId\":\"" + task + "\",\"seed\":" + seed
                + ",\"runtime\":\"docker\",\"status\":\"" + status + "\",\"repeatedAnswer\":" + repeated
                + ",\"outcomes\":[" + (outcomes.length == 0 ? "" : "\"" + String.join("\",\"", outcomes) + "\"")
                + "],\"detail\":\"사유\"}";
    }



    /** 기존 흐름의 실행 두 개(java-sum, python-sum)가 남아 있는 실험 폴더를 만든다. */
    private Path experiment(String name, String javaResponse, String pythonResponse) throws Exception {
        Path root = runsRoot.resolve(name);
        StringBuilder runs = new StringBuilder();
        for (String[] task : new String[][]{{"java-sum", javaResponse}, {"python-sum", pythonResponse}}) {
            String runId = "run-" + task[0];
            Path attempt = Files.createDirectories(root.resolve("coding-runs").resolve(runId).resolve("attempt-1"));
            Files.writeString(attempt.resolve("prompt.txt"), "[system]\n시스템 글\n[user]\n" + task[0] + " 요청\n둘째 줄");
            Files.writeString(attempt.resolve("raw-response.txt"), task[1]);
            Files.writeString(attempt.getParent().resolve("model-requests.json"), "{\"requests\":[{\"purpose\":\"answer-1\","
                    + "\"options\":{\"temperature\":0.0,\"seed\":101,\"num_predict\":77}}]}");
            runs.append("{\"model\":\"m\",\"evidence\":false,\"selfCheck\":false,\"taskId\":\"").append(task[0])
                    .append("\",\"runId\":\"").append(runId).append("\"}\n");
            // 자체 검증 실행은 고르지 않는다.
            runs.append("{\"model\":\"m\",\"evidence\":false,\"selfCheck\":\"guided\",\"taskId\":\"").append(task[0])
                    .append("\",\"runId\":\"none\"}\n");
        }
        Files.writeString(root.resolve("runs.jsonl"), runs.toString());
        return root;
    }

    private String script(String... arguments) throws Exception {
        Process process = scriptProcess(arguments);
        String output = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(process.waitFor()).as(output).isZero();
        return output;
    }

    private int scriptExit(String... arguments) throws Exception {
        Process process = scriptProcess(arguments);
        process.getInputStream().readAllBytes();
        return process.waitFor();
    }

    private Process scriptProcess(String... arguments) throws Exception {
        List<String> command = new ArrayList<>(List.of("python3", "ml/run.py", "evaluation.run_fix_pairs"));
        command.addAll(List.of(arguments));
        return new ProcessBuilder(command).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
    }

    private static void respond(com.sun.net.httpserver.HttpExchange exchange, Object value) throws java.io.IOException {
        byte[] body = OBJECT_MAPPER.writeValueAsBytes(value);
        exchange.sendResponseHeaders(200, body.length);
        exchange.getResponseBody().write(body);
        exchange.close();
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
                "--runs-dir", runsRoot.resolve("runs").toString()));
        return all.toArray(String[]::new);
    }
}
