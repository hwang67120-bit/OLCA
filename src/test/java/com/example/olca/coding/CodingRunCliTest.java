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
    void runsATaskEndToEndWithoutTheServer() throws Exception {
        replies.add("for loop, total, numbers");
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
        assertThat(result.path("evidenceCount").asInt()).isEqualTo(1);
        assertThat(Files.isRegularFile(Path.of(result.path("runDirectory").asString(), "result.json"))).isTrue();
        assertThat(err.toString(StandardCharsets.UTF_8)).contains("[SEARCHING_EVIDENCE]", "[RUN_FINISHED");

        assertThat(requests).hasSize(3).allSatisfy(request -> {
            assertThat(request.path("model").asString()).isEqualTo("test-model");
            assertThat(request.path("stream").asBoolean()).isFalse();
            assertThat(request.path("options").path("temperature").asDouble()).isZero();
            assertThat(request.path("options").path("seed").asInt()).isEqualTo(20261206);
        });
        // 실제로 나간 요청의 시드가 실행 폴더에 남는다.
        JsonNode sent = OBJECT_MAPPER.readTree(Files.readString(
                Path.of(result.path("runDirectory").asString(), "model-requests.json")));
        assertThat(sent.path("requests")).hasSize(3).allSatisfy(request ->
                assertThat(request.path("options").path("seed").asInt()).isEqualTo(20261206));
        assertThat(sent.path("requests").get(0).path("purpose").asString()).isEqualTo("keywords");
        assertThat(sent.path("requests").get(2).path("purpose").asString()).isEqualTo("answer-2");
        assertThat(requests.get(2).path("messages").get(1).path("content").asString())
                .contains("[이전 답안의 실행 결과]", "[참고 근거]");
    }

    @Test
    void freshModelUnloadsTheModelBeforeEveryRequest() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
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

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet"),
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
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));
        JsonNode plain = OBJECT_MAPPER.readTree(Files.readString(Path.of(
                OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8)).path("runDirectory").asString(),
                "model-requests.json")));
        assertThat(plain.path("requests").get(0).path("response").path("doneReasonProvided").asBoolean()).isFalse();
        assertThat(plain.path("requests").get(0).path("response").path("doneReason").isNull()).isTrue();
    }

    @Test
    void showExamplesSendsThePublicCasesAndRecordsIt() throws Exception {
        replies.add("```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--show-examples"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_FIRST_TRY");
        assertThat(result.path("publicExamplesShown").asBoolean()).isTrue();
        assertThat(requests.get(0).path("messages").toString()).contains("[예시]", "기대값: 6");
    }

    @Test
    void reasonFirstSendsTheReasoningRuleAndRecordsIt() throws Exception {
        replies.add("값을 차례로 더한다. 빈 입력이면 0이다.\n```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--reason-first"),
                new PrintStream(out, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));

        assertThat(exit).isZero();
        JsonNode result = OBJECT_MAPPER.readTree(out.toString(StandardCharsets.UTF_8));
        assertThat(result.path("status").asString()).isEqualTo("PASS_FIRST_TRY");
        assertThat(result.path("reasoningFirst").asBoolean()).isTrue();
        assertThat(requests.get(0).path("messages").toString()).contains("풀이를 말로 먼저 씁니다");

        // 자체 검증과는 함께 쓸 수 없다.
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--reason-first", "--self-check"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(new ByteArrayOutputStream()))).isEqualTo(2);
    }

    @Test
    void candidatesRaiseTheSeedPerCandidateAndNeedATemperature() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        replies.add("```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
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
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--temperature", "0.8", "--seed", "301", "--candidates", "3"),
                new PrintStream(afterAbort, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));
        JsonNode recovered = OBJECT_MAPPER.readTree(afterAbort.toString(StandardCharsets.UTF_8));
        assertThat(recovered.path("status").asString()).isEqualTo("PASS_SELECTED");
        assertThat(recovered.path("attempts").get(0).path("outcome").asString()).isEqualTo("ANSWER_ABORTED");
        replies.add("!500:out of memory");
        ByteArrayOutputStream afterError = new ByteArrayOutputStream();
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--temperature", "0.8", "--seed", "301", "--candidates", "3"),
                new PrintStream(afterError, true, StandardCharsets.UTF_8), new PrintStream(new ByteArrayOutputStream()));
        assertThat(OBJECT_MAPPER.readTree(afterError.toString(StandardCharsets.UTF_8)).path("status").asString())
                .isEqualTo("ENV_UNVERIFIABLE");

        // 온도 0에서는 후보가 모두 같은 답이라 거부한다. 주입 답안과도 함께 쓸 수 없다.
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--candidates", "3"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(err, true, StandardCharsets.UTF_8))).isEqualTo(2);
        assertThat(err.toString(StandardCharsets.UTF_8)).contains("0보다 큰 --temperature");
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
                        "--temperature", "0.8", "--candidates", "3", "--self-check"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(new ByteArrayOutputStream()))).isEqualTo(2);
    }

    @Test
    void temperatureIsSentAndRecordedAndDefaultsToZero() throws Exception {
        replies.add("```java\nreturn input.size();\n```");
        ByteArrayOutputStream out = new ByteArrayOutputStream();

        int exit = CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet",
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
        CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--no-evidence", "--quiet"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(new ByteArrayOutputStream()));
        assertThat(requests).isNotEmpty().allSatisfy(request ->
                assertThat(request.path("options").path("temperature").asDouble()).isZero());

        ByteArrayOutputStream errors = new ByteArrayOutputStream();
        assertThat(CodingRunCli.run(arguments("--task", "java-sum", "--model", "test-model", "--temperature", "3"),
                new PrintStream(new ByteArrayOutputStream()), new PrintStream(errors, true, StandardCharsets.UTF_8))).isNotZero();
        assertThat(errors.toString(StandardCharsets.UTF_8)).contains("--temperature");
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
    void experimentScriptPairsEvidenceConditionsPerSeedAndRecordsTheConditions() throws Exception {
        Path out = runsRoot.resolve("seeded");
        List<String> command = new ArrayList<>(List.of("python3", "ml/run.py", "evaluation.run_matrix",
                "--models", "test-model", "--seeds", "7,1234", "--tasks", "java-sum", "--runtime", "local",
                "--self-check", "off,guided",
                "--out", out.toString(), "--classpath", System.getProperty("java.class.path"),
                "--ollama-url", "http://127.0.0.1:" + ollama.getAddress().getPort(),
                "--tasks-dir", PROJECT_ROOT.resolve("src/test/resources/coding-tasks").toString(),
                "--evidence-dir", PROJECT_ROOT.resolve("src/test/resources/coding-evidence").toString()));
        Process script = new ProcessBuilder(command).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(script.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(script.waitFor()).as(output).isZero();

        List<JsonNode> runs = new ArrayList<>();
        for (String line : Files.readAllLines(out.resolve("runs.jsonl"))) {
            runs.add(OBJECT_MAPPER.readTree(line));
        }
        // 같은 시드의 근거 없음과 있음이 이어서 돈다.
        assertThat(runs).extracting(run -> run.path("seed").asInt() + ":" + run.path("evidence").asBoolean())
                .containsExactly("7:false", "7:false", "7:true", "7:true", "1234:false", "1234:false", "1234:true", "1234:true");
        assertThat(runs).extracting(run -> run.path("selfCheck").asString("off"))
                .containsExactly("false", "guided", "false", "guided", "false", "guided", "false", "guided");
        assertThat(runs).allSatisfy(run -> {
            assertThat(run.path("status").asString()).isEqualTo("PASS_FIRST_TRY");
            assertThat(run.path("modelDigest").asString()).isEqualTo("abc123");
            assertThat(run.path("runId").asString()).isNotBlank();
            assertThat(run.path("sentSeeds")).hasSize(1);
            assertThat(run.path("sentSeeds").get(0).asInt()).isEqualTo(run.path("seed").asInt());
        });
        // 요청에 실린 시드: 근거 없음은 답안 1회, 근거 있음은 검색어와 답안 2회.
        synchronized (requests) {
            assertThat(requests).extracting(request -> request.path("options").path("seed").asInt())
                    .containsExactly(7, 7, 7, 7, 7, 7, 1234, 1234, 1234, 1234, 1234, 1234);
        }
        JsonNode conditions = OBJECT_MAPPER.readTree(Files.readString(out.resolve("conditions.json")));
        assertThat(conditions.path("models").path("test-model").asString()).isEqualTo("abc123");
        assertThat(conditions.path("seeds")).hasSize(2);

        String summary = Files.readString(out.resolve("summary.md"));
        assertThat(summary).contains("- 모델 digest: abc123", "- 시드: 1234, 7 (온도 0)",
                "기록된 실행 8회 중 집계 대상 실행 8회(답안 실행 전에 중단된 규칙 위반 포함), 제외 0회", "예상 실행 8회 = 완료 8 + 제외 0 + 누락 0. 예상 목록에 없는 기록(계획 밖) 0회.",
                "## 자체 검증 있음과 없음 비교",
                "| test-model · 자체 검증+방향 | test-model | 근거 없음 | 2 | 최종 통과 | 2 | 0 | 0 | 0 |",
                "| test-model · 자체 검증+방향 | 근거 있음 | 전체 |",
                "모델에 실제로 나간 요청의 시드가 설정한 시드와 같음을",
                "| 7 | 1 | 최종 통과 | 1 | 0 | 0 | 0 |", "| 전체 | 2 | 1차 통과 | 2 | 0 | 0 | 0 |",
                "| java-sum | 1차 통과 → 1차 통과 | 1차 통과 → 1차 통과 |");

        // 같은 폴더에 다른 시드로 이어서 돌리면 조건이 섞이므로 멈춘다.
        command.set(command.indexOf("7,1234"), "8");
        Process again = new ProcessBuilder(command).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String refused = new String(again.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(again.waitFor()).isNotZero();
        assertThat(refused).contains("조건이 다릅니다");
    }

    @Test
    void experimentScriptPairsSelfCheckWithTheBaseFlowAtTheSameNumberOfFixes() throws Exception {
        Path out = runsRoot.resolve("retries");
        Files.createDirectories(out);
        // java-a: 기존 흐름만 실패. java-b: 재시도 3회도 실패하고 자체 검증만 통과.
        Files.writeString(out.resolve("runs.jsonl"), String.join("\n",
                moded("java-a", "false", "FAIL_AFTER_RETRY"), moded("java-a", "\"retry3\"", "PASS_AFTER_FIX"),
                moded("java-a", "\"basic\"", "PASS_AFTER_FIX"),
                moded("java-b", "false", "FAIL_AFTER_RETRY"), moded("java-b", "\"retry3\"", "FAIL_AFTER_RETRY"),
                moded("java-b", "\"basic\"", "PASS_AFTER_FIX")) + "\n");

        Process script = new ProcessBuilder("python3", "ml/run.py", "evaluation.run_matrix", "--summarize-only",
                "--out", out.toString()).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(script.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(script.waitFor()).as(output).isZero();

        assertThat(Files.readString(out.resolve("summary.md"))).contains(
                "| m · 재시도 3회 | m | 근거 없음 | 2 | 최종 통과 | 0 | 1 | 0 | 1 |",
                "| m · 자체 검증 | m | 근거 없음 | 2 | 최종 통과 | 0 | 2 | 0 | 0 |",
                "| m · 자체 검증 | m · 재시도 3회 | 근거 없음 | 2 | 최종 통과 | 1 | 1 | 0 | 0 |",
                "- m · 자체 검증 (비교 대상 m · 재시도 3회) · 근거 없음: 이 조건에서만 최종 통과한 과제 1개: java-b");
    }

    private static String moded(String task, String selfCheck, String status) {
        return "{\"model\":\"m\",\"evidence\":false,\"taskId\":\"" + task + "\",\"seed\":1,\"runtime\":\"docker\","
                + "\"status\":\"" + status + "\",\"selfCheck\":" + selfCheck + ",\"outcomes\":[\"TESTS_FAILED\"],\"detail\":\"사유\"}";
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

    @Test
    void fixPairsScriptRunsBothModesFromTheSameFailureAndAsksForTheAnalysisVerdictFirst() throws Exception {
        Path source = runsRoot.resolve("fifth");
        String sourceRun = "20260101T000000Z-java-sum-abc123";
        Path sourceDir = Files.createDirectories(source.resolve("coding-runs").resolve(sourceRun).resolve("attempt-1")).getParent();
        Files.writeString(sourceDir.resolve("attempt-1/body.txt"), "return input.size();\n");
        Files.writeString(sourceDir.resolve("feedback-1.txt"), "실행은 됐지만 일부 사례가 실패했습니다.\n- 양수\n  입력: [1, 2, 3]\n  기대값: 6\n");
        Files.writeString(sourceDir.resolve("result.json"), "{\"taskId\":\"java-sum\",\"attempts\":[{\"outcome\":\"TESTS_FAILED\","
                + "\"publicFailed\":1,\"holdoutFailed\":1}]}");
        Path out = runsRoot.resolve("sixth");
        String port = "http://127.0.0.1:" + ollama.getAddress().getPort();
        // guided 수정, diagnose 원인 분석, diagnose 수정 순서로 응답한다.
        replies.add("```java\nreturn input.size();\n```");
        replies.add("입력 [1, 2, 3]에서 합이 아니라 목록의 크기 3을 돌려줍니다.");
        replies.add(SUM_BODY);

        String ran = script("run", "--source", source.toString(), "--out", out.toString(), "--model", "test-model",
                "--seed", "101", "--runtime", "local", "--runs", sourceRun + ",20260101T000000Z-java-sum-missing",
                "--classpath", System.getProperty("java.class.path"), "--ollama-url", port,
                "--tasks-dir", PROJECT_ROOT.resolve("src/test/resources/coding-tasks").toString());
        assertThat(ran).contains("두 조건 실행 완료", "확인 불가").doesNotContain("PASS").doesNotContain("통과");
        synchronized (requests) {
            assertThat(requests).hasSize(3);
            // 비공개 사례의 입력은 어느 요청에도 없다.
            assertThat(requests).allSatisfy(request -> assertThat(request.toString()).doesNotContain("-5, 5, 10"));
        }
        String review = Files.readString(out.resolve("review/java-sum.md"));
        assertThat(review).contains("return input.size();", "입력: [1, 2, 3]", "목록의 크기 3")
                .doesNotContain("int total").doesNotContain("-5, 5, 10").doesNotContain("PASS");

        // 평가를 적기 전에는 판단표를 만들지 않는다.
        assertThat(scriptExit("summary", "--out", out.toString())).isNotZero();
        assertThat(Files.exists(out.resolve("summary.md"))).isFalse();
        Path reason = runsRoot.resolve("reason.txt");
        Files.writeString(reason, "크기를 돌려주는 줄을 짚음\n");
        script("judge", "--out", out.toString(), "--task", "java-sum", "--verdict", "correct", "--reason-file", reason.toString());
        assertThat(scriptExit("judge", "--out", out.toString(), "--task", "java-sum", "--verdict", "wrong", "--reason", "changed"))
                .isNotZero();

        String summary = script("summary", "--out", out.toString());
        assertThat(summary).contains(
                "| java-sum | TESTS_FAILED (공개 실패 1 · 비공개 실패 1) | 실패 (공개 실패 1 · 비공개 실패 1) · 1차와 같은 본문 "
                        + "| 정확 - 크기를 돌려주는 줄을 짚음 | 통과 (공개 실패 0 · 비공개 실패 0) | diagnose만 통과 · 수정 본문 다름 |",
                "- diagnose만 통과: 1건 (java-sum)", "| 정확 | 1건 (java-sum) | 0건 |",
                "- 확인 불가: 1건 (java-sum)",
                "두 수정 요청이 원인 분석을 덧붙인 부분만 다름: 예", "모델 요청 1회", "모델 요청 2회", sourceRun,
                "격리되지 않은 판정 환경");
        JsonNode pairs = OBJECT_MAPPER.readTree(Files.readString(out.resolve("pairs.json")));
        assertThat(pairs.get(0).path("guided").path("bodySha256").asString())
                .isEqualTo(pairs.get(0).path("bodySha256").asString()).hasSize(64);
        assertThat(pairs.get(0).path("diagnose").path("feedbackSha256").asString())
                .isEqualTo(pairs.get(0).path("feedbackSha256").asString());
        // 원본 폴더는 그대로다.
        try (var files = Files.list(sourceDir)) {
            assertThat(files.map(path -> path.getFileName().toString())).containsExactlyInAnyOrder(
                    "attempt-1", "feedback-1.txt", "result.json");
        }
    }

    @Test
    void varianceScriptResendsRecordedRequestsAndReportsWhereResponsesSplit() throws Exception {
        Path fifth = experiment("fifth", SUM_BODY, SUM_BODY);
        Path fourth = experiment("fourth", "전과 다른 응답", SUM_BODY);
        Path out = runsRoot.resolve("variance");
        String port = "http://127.0.0.1:" + ollama.getAddress().getPort();
        // 확률 없이: java-sum 세 번 중 한 번만 다르고 python-sum은 같다. 확률과 함께: java-sum의 둘째 토큰이 갈린다.
        replies.addAll(List.of(SUM_BODY, "다른 응답", SUM_BODY, SUM_BODY, SUM_BODY, SUM_BODY,
                "one two three", "one zwei three", "one two three"));

        Process process = new ProcessBuilder("python3", "ml/run.py", "evaluation.trace_variance", "--source", fifth.toString(),
                "--out", out.toString(), "--model", "test-model", "--repeats", "3", "--scenarios", "repeat", "--logprobs",
                "--ollama-url", port).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(process.waitFor()).as(output).isZero();

        synchronized (requests) {
            assertThat(requests).hasSize(12);
            // 원본 실행에 기록된 옵션과 요청 글을 그대로 보낸다.
            assertThat(requests).allSatisfy(request -> {
                assertThat(request.path("options").path("seed").asInt()).isEqualTo(101);
                assertThat(request.path("options").path("num_predict").asInt()).isEqualTo(77);
                assertThat(request.path("messages").get(0).path("content").asString()).isEqualTo("시스템 글");
            });
            assertThat(requests.get(0).path("messages").get(1).path("content").asString()).isEqualTo("java-sum 요청\n둘째 줄");
            assertThat(requests.get(0).has("logprobs")).isFalse();
            assertThat(requests.get(6).path("logprobs").asBoolean()).isTrue();
        }
        String summary = Files.readString(out.resolve("summary.md"));
        assertThat(summary).contains("## 토큰 확률 없이", "## 토큰 확률을 함께 요청했을 때",
                "| 연달아 | 2 | 1 | java-sum |",
                "- 연달아 · java-sum: 응답 2가지(2·1회씩), 처음 달라진 글자 위치 0",
                "처음 달라진 토큰 1번째('two' 대 'zwei'), 그 자리의 1·2위 로그 확률 차이 0.2 대 0.2",
                "- 원본 실험의 1차 응답과 다른 응답이 한 번이라도 나온 과제: 1개 (java-sum)",
                "test-model (abc123) · Ollama 0.0.test");
        assertThat(Files.readAllLines(out.resolve("trace.jsonl"))).hasSize(12);

        // 다른 실험과 비교하면 1차 응답이 달랐던 과제만 고른다.
        Path picked = runsRoot.resolve("variance-picked");
        Process compared = new ProcessBuilder("python3", "ml/run.py", "evaluation.trace_variance", "--source", fifth.toString(),
                "--compare", fourth.toString(), "--out", picked.toString(), "--model", "test-model", "--repeats", "2",
                "--scenarios", "repeat,reload", "--unload-wait", "0",
                "--ollama-url", port).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String comparedOutput = new String(compared.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(compared.waitFor()).as(comparedOutput).isZero();
        assertThat(Files.readString(picked.resolve("summary.md"))).contains(
                "함께 있는 과제 2개 중 1차 요청이 같은 과제 2개, 그중 1차 응답이 달랐던 과제 1개(이번 대상)",
                "- 대상 과제 1개: java-sum", "| 연달아 | 1 | 0 | - |", "| 모델을 다시 올려 | 1 | 0 | - |",
                "| java-sum | A | A | - | A | 연달아 1번째, 연달아 2번째부터, 모델을 다시 올려 |",
                "- 두 상태의 응답이 같은 과제: 연달아 1번째 = 연달아 2번째부터 1/1, 연달아 1번째 = 모델을 다시 올려 1/1, "
                        + "연달아 2번째부터 = 모델을 다시 올려 1/1");

        // 기록만으로 요약을 다시 만들 수 있다.
        String before = Files.readString(picked.resolve("summary.md"));
        Files.delete(picked.resolve("summary.md"));
        Process again = new ProcessBuilder("python3", "ml/run.py", "evaluation.trace_variance", "--summarize-only",
                "--out", picked.toString()).directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String againOutput = new String(again.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertThat(again.waitFor()).as(againOutput).isZero();
        assertThat(Files.readString(picked.resolve("summary.md"))).isEqualTo(before);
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
                "--evidence-dir", PROJECT_ROOT.resolve("src/test/resources/coding-evidence").toString(),
                "--runs-dir", runsRoot.resolve("runs").toString()));
        return all.toArray(String[]::new);
    }
}
