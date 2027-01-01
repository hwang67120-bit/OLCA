package com.example.olca.coding.demo;

import com.example.olca.coding.cli.OllamaHttpModel;
import com.example.olca.coding.core.CodingMemory;
import com.example.olca.coding.core.CodingRunArchive;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.CodingTask;
import com.example.olca.coding.core.JudgeRunner;
import com.example.olca.coding.core.PromptFactory;
import com.example.olca.coding.core.RunProgressListener;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.io.InputStream;
import java.io.PrintStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Pattern;

/**
 * 시범용 화면. 과제와 모델, 흐름을 고르면 측정에 쓴 것과 같은 실행기(CodingRunner)로 한 번 실행하고 과정을 보여 준다.
 *
 * JDK의 HTTP 서버만 써서 뜬다. 실행기와 판정 스크립트, 모델 요청은 측정(CodingRunCli)과 같은 코드다.
 * 이 서버가 더하는 것은 화면과, 실행 폴더의 기록을 읽어 보여 주는 일뿐이다. 판정에는 관여하지 않는다.
 * 한 번에 실행 하나만 받는다. 요청마다 모델을 내렸다 올리므로 동시에 돌리면 서로의 결과에 영향을 준다.
 */
public final class DemoServer {

    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();
    private static final Pattern RUN_ID = Pattern.compile("[0-9]{8}T[0-9]{6}Z-[a-z0-9-]{1,64}-[a-z0-9]{6}");
    private static final int MAX_EVENTS = 500;
    private static final int MAX_BODY_BYTES = 4096;

    /** 화면에서 고를 수 있는 흐름. 이름은 측정 도구(run_matrix)의 흐름 이름과 같다. */
    enum Flow {
        SELECT3("select3", "답 3개까지 받기", 0.8),
        RETRY2("retry2", "틀리면 결과를 알려 주고 2번까지 고치게 하기", 0.0);

        final String id;
        final String label;
        final double temperature;

        Flow(String id, String label, double temperature) {
            this.id = id;
            this.label = label;
            this.temperature = temperature;
        }

        static Flow of(String id) {
            for (Flow flow : values()) {
                if (flow.id.equals(id)) {
                    return flow;
                }
            }
            return null;
        }
    }

    record Event(long seq, String time, String runId, String taskId, String phase, int attempt, String message) {
    }

    record Settings(Path root, Path tasksDir, Path runsDir, String runtime, String policyVersion, String ollamaUrl,
                    List<String> models, int seed, boolean freshModel) {
    }

    private final Settings settings;
    private final CodingRunArchive archive;
    private final ExecutorService worker = Executors.newSingleThreadExecutor(runnable -> {
        Thread thread = new Thread(runnable, "demo-run");
        thread.setDaemon(true);
        return thread;
    });
    private final Deque<Event> events = new ArrayDeque<>();
    private long nextSeq = 1;
    private boolean busy;
    private Map<String, Object> current = Map.of();
    private String lastError;

    DemoServer(Settings settings) {
        this.settings = settings;
        this.archive = new CodingRunArchive(settings.tasksDir(), settings.runsDir());
    }

    public static void main(String[] args) throws Exception {
        // 콘솔 설정과 관계없이 한글이 깨지지 않게 UTF-8로 쓴다(CodingRunCli와 같은 방식).
        System.exit(run(args,
                new PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out), true, StandardCharsets.UTF_8),
                new PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.err), true, StandardCharsets.UTF_8)));
    }

    static int run(String[] args, PrintStream out, PrintStream err) throws Exception {
        Map<String, String> options = new LinkedHashMap<>();
        for (int index = 0; index < args.length; index++) {
            String name = args[index];
            if (name.equals("--no-fresh-model")) {
                options.put(name, "true");
            } else if (name.startsWith("--") && index + 1 < args.length) {
                options.put(name, args[++index]);
            } else {
                err.println("알 수 없는 인자: " + name);
                err.print(USAGE);
                return 2;
            }
        }
        HttpServer server;
        try {
            server = start(options);
        } catch (IllegalArgumentException e) {
            err.println(e.getMessage());
            err.print(USAGE);
            return 2;
        }
        out.println("OLCA 시범 화면: http://" + server.getAddress().getHostString() + ":" + server.getAddress().getPort() + "/");
        Thread.currentThread().join();
        return 0;
    }

    /** 서버를 띄워 돌려준다. 시험에서도 쓴다. */
    public static HttpServer start(Map<String, String> options) throws IOException {
        Path root = Path.of(options.getOrDefault("--root", "")).toAbsolutePath().normalize();
        String runtime = options.getOrDefault("--runtime", "docker");
        if (!runtime.equals("docker") && !runtime.equals("local")) {
            throw new IllegalArgumentException("--runtime은 docker 또는 local이어야 합니다.");
        }
        List<String> models = List.of(options.getOrDefault("--models", "qwen2.5:3b,gemma2:2b,llama3.2:3b").split(","))
                .stream().map(String::strip).filter(name -> !name.isEmpty()).toList();
        if (models.isEmpty()) {
            throw new IllegalArgumentException("--models에 모델 이름이 하나 이상 필요합니다.");
        }
        int port;
        int seed;
        try {
            port = Integer.parseInt(options.getOrDefault("--port", "8090"));
            seed = Integer.parseInt(options.getOrDefault("--seed", "201"));
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("--port와 --seed는 정수여야 합니다.");
        }
        Settings settings = new Settings(root,
                resolve(root, options.getOrDefault("--tasks-dir", "coding-tasks-v2")),
                resolve(root, options.getOrDefault("--runs-dir", "demo-runs")),
                runtime, options.getOrDefault("--policy-version", "2"),
                options.getOrDefault("--ollama-url",
                        System.getenv().getOrDefault("OLLAMA_BASE_URL", "http://localhost:11434")),
                models, seed, !options.containsKey("--no-fresh-model"));
        if (!Files.isDirectory(settings.tasksDir())) {
            throw new IllegalArgumentException("과제 폴더가 없습니다: " + settings.tasksDir());
        }
        DemoServer demo = new DemoServer(settings);
        // 기본은 이 기계에서만 열린다. 같은 공유기의 다른 기계에서 보려면 --host 0.0.0.0을 준다(로그인 없음).
        HttpServer server = HttpServer.create(new InetSocketAddress(options.getOrDefault("--host", "127.0.0.1"), port), 0);
        server.createContext("/", demo::handle);
        server.setExecutor(Executors.newFixedThreadPool(4, runnable -> {
            Thread thread = new Thread(runnable, "demo-http");
            thread.setDaemon(true);
            return thread;
        }));
        server.start();
        return server;
    }

    private static Path resolve(Path root, String value) {
        Path path = Path.of(value);
        return (path.isAbsolute() ? path : root.resolve(path)).normalize();
    }

    private static final String USAGE = """
            사용법: DemoServer [옵션]
              --root <폴더>           저장소 위치 (기본: 현재 폴더)
              --tasks-dir <폴더>      과제 폴더 (기본 coding-tasks-v2)
              --runs-dir <폴더>       실행 기록을 둘 폴더 (기본 demo-runs)
              --ollama-url <주소>     Ollama 주소 (기본: 환경 변수 OLLAMA_BASE_URL 또는 http://localhost:11434)
              --models <이름,이름>    화면에서 고를 모델 (기본 qwen2.5:3b,gemma2:2b,llama3.2:3b)
              --runtime docker|local  판정 실행 방식 (기본 docker)
              --policy-version <판>   허용 연산 정책 (기본 2)
              --seed <정수>           모델 요청의 시드 (기본 201)
              --host <주소>           열 주소 (기본 127.0.0.1. 다른 기계에서 보려면 0.0.0.0)
              --port <정수>           포트 (기본 8090)
              --no-fresh-model        요청마다 모델을 내렸다 올리지 않는다 (측정 조건과 달라진다)
            """;

    private void handle(HttpExchange exchange) throws IOException {
        try {
            String path = exchange.getRequestURI().getPath();
            String method = exchange.getRequestMethod();
            if (method.equals("GET") && (path.equals("/") || path.equals("/index.html"))) {
                page(exchange);
            } else if (method.equals("GET") && path.equals("/api/config")) {
                json(exchange, 200, config());
            } else if (method.equals("GET") && path.equals("/api/tasks")) {
                json(exchange, 200, tasks());
            } else if (method.equals("GET") && path.equals("/api/progress")) {
                json(exchange, 200, progress(query(exchange, "since")));
            } else if (method.equals("POST") && path.equals("/api/runs")) {
                startRun(exchange);
            } else if (method.equals("GET") && path.startsWith("/api/runs/")) {
                runDetail(exchange, path.substring("/api/runs/".length()));
            } else {
                json(exchange, 404, Map.of("error", "없는 주소입니다."));
            }
        } catch (IllegalArgumentException e) {
            json(exchange, 400, Map.of("error", String.valueOf(e.getMessage())));
        } catch (Exception e) {
            json(exchange, 500, Map.of("error", String.valueOf(e)));
        } finally {
            exchange.close();
        }
    }

    private void page(HttpExchange exchange) throws IOException {
        try (InputStream resource = DemoServer.class.getResourceAsStream("/demo/index.html")) {
            if (resource == null) {
                json(exchange, 500, Map.of("error", "화면 파일을 찾지 못했습니다."));
                return;
            }
            byte[] body = resource.readAllBytes();
            exchange.getResponseHeaders().set("Content-Type", "text/html; charset=utf-8");
            exchange.getResponseHeaders().set("Cache-Control", "no-store");
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
        }
    }

    private Map<String, Object> config() {
        List<Map<String, Object>> flows = new ArrayList<>();
        for (Flow flow : Flow.values()) {
            flows.add(Map.of("id", flow.id, "label", flow.label, "temperature", flow.temperature));
        }
        Map<String, Object> config = new LinkedHashMap<>();
        config.put("models", settings.models());
        config.put("flows", flows);
        config.put("memoryAvailable", memoryAvailable());
        config.put("seed", settings.seed());
        config.put("freshModel", settings.freshModel());
        config.put("runtime", settings.runtime());
        config.put("policyVersion", settings.policyVersion());
        config.put("tasksDir", settings.root().relativize(settings.tasksDir()).toString());
        return config;
    }

    /** 과제 목록. 공개 사례는 모델에도 보여 줄 수 있는 정보라 함께 보낸다. 비공개 사례는 개수도 보내지 않는다. */
    private List<Map<String, Object>> tasks() throws IOException {
        List<Map<String, Object>> tasks = new ArrayList<>();
        for (CodingRunArchive.TaskSummary summary : archive.tasks()) {
            Map<String, Object> task = new LinkedHashMap<>();
            task.put("id", summary.id());
            task.put("language", summary.language());
            task.put("signature", summary.signature());
            task.put("requirement", summary.requirement());
            task.put("examples", PromptFactory.publicExamples(CodingTask.load(settings.tasksDir(), summary.id())));
            tasks.add(task);
        }
        return tasks;
    }

    private synchronized Map<String, Object> progress(String since) {
        long from;
        try {
            from = since == null ? 0 : Long.parseLong(since);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("since는 정수여야 합니다.");
        }
        Map<String, Object> snapshot = new LinkedHashMap<>();
        snapshot.put("latestSeq", nextSeq - 1);
        snapshot.put("busy", busy);
        snapshot.put("current", current);
        snapshot.put("lastError", lastError);
        snapshot.put("events", events.stream().filter(event -> event.seq() > from).toList());
        return snapshot;
    }

    private synchronized void record(String runId, String taskId, String phase, int attempt, String message) {
        events.addLast(new Event(nextSeq++, Instant.now().toString(), runId, taskId, phase, attempt, message));
        while (events.size() > MAX_EVENTS) {
            events.removeFirst();
        }
        if (runId != null && !runId.equals(current.get("runId"))) {
            Map<String, Object> updated = new LinkedHashMap<>(current);
            updated.put("runId", runId);
            current = updated;
        }
    }

    private boolean memoryAvailable() {
        return Files.isReadable(settings.root().resolve(CodingMemory.FILE));
    }

    private void startRun(HttpExchange exchange) throws IOException {
        byte[] raw = exchange.getRequestBody().readNBytes(MAX_BODY_BYTES + 1);
        if (raw.length > MAX_BODY_BYTES) {
            throw new IllegalArgumentException("요청이 너무 큽니다.");
        }
        JsonNode request;
        try {
            request = OBJECT_MAPPER.readTree(raw);
        } catch (Exception e) {
            throw new IllegalArgumentException("요청을 읽지 못했습니다.");
        }
        String taskId = request.path("taskId").asString("");
        String model = request.path("model").asString("");
        Flow flow = Flow.of(request.path("flow").asString(""));
        if (request.has("memory") && !request.path("memory").isBoolean()) {
            throw new IllegalArgumentException("기억 검색 설정은 true 또는 false여야 합니다.");
        }
        boolean memory = request.path("memory").asBoolean(false);
        if (memory && !memoryAvailable()) {
            throw new IllegalArgumentException("기억 파일을 읽을 수 없습니다.");
        }
        // 화면이 보낸 값을 그대로 믿지 않는다. 과제는 폴더에 있는 것, 모델과 흐름은 서버가 내준 목록 안의 것만 받는다.
        if (archive.tasks().stream().noneMatch(task -> task.id().equals(taskId))) {
            throw new IllegalArgumentException("없는 과제입니다.");
        }
        if (!settings.models().contains(model)) {
            throw new IllegalArgumentException("고를 수 없는 모델입니다.");
        }
        if (flow == null) {
            throw new IllegalArgumentException("고를 수 없는 흐름입니다.");
        }
        synchronized (this) {
            if (busy) {
                json(exchange, 409, Map.of("error", "이미 실행 중입니다. 끝난 뒤에 다시 눌러 주세요."));
                return;
            }
            busy = true;
            lastError = null;
            Map<String, Object> started = new LinkedHashMap<>();
            started.put("taskId", taskId);
            started.put("model", model);
            started.put("flow", flow.id);
            started.put("memoryEnabled", memory);
            started.put("flowLabel", flow.label);
            started.put("temperature", flow.temperature);
            started.put("seed", settings.seed());
            started.put("startedAt", Instant.now().toString());
            current = started;
        }
        worker.submit(() -> execute(taskId, model, flow, memory));
        json(exchange, 202, Map.of("started", true, "since", latestSeq()));
    }

    private synchronized long latestSeq() {
        return nextSeq - 1;
    }

    /** 측정(CodingRunCli)과 같은 순서로 실행기를 만든다: 정책 판, 흐름, 후보마다 시드 올리기. */
    private void execute(String taskId, String model, Flow flow, boolean memoryEnabled) {
        try {
            OllamaHttpModel ollama = new OllamaHttpModel(settings.ollamaUrl(), model, Duration.ofMinutes(10),
                    settings.seed(), settings.freshModel(), flow.temperature);
            CodingRunner runner = new CodingRunner(settings.tasksDir(), settings.runsDir(),
                    new JudgeRunner(settings.root(), settings.runtime(), 600).withPolicyVersion(settings.policyVersion()),
                    settings.runtime());
            switch (flow) {
                case SELECT3 -> {
                    runner = runner.withCandidates(3);
                    ollama.seedPerAttempt();
                }
                case RETRY2 -> runner = runner.withRetries(2);
            }
            RunProgressListener listener = (runId, id, phase, attempt, message) ->
                    record(runId, id, phase.name(), attempt, message);
            CodingMemory memory = memoryEnabled ? new CodingMemory(settings.root(), null) : null;
            CodingRunResult result = runner.run(taskId, ollama, listener, memory);
            synchronized (this) {
                current = new LinkedHashMap<>(current);
                current.put("evidenceCount", result.evidenceCount());
            }
            Files.writeString(Path.of(result.runDirectory(), "model-requests.json"),
                    OBJECT_MAPPER.writerWithDefaultPrettyPrinter().writeValueAsString(Map.of(
                            "ollamaUrl", settings.ollamaUrl(), "requests", ollama.sentRequests())) + "\n",
                    StandardCharsets.UTF_8);
        } catch (Exception e) {
            synchronized (this) {
                lastError = String.valueOf(e);
            }
            record(null, taskId, "RUN_ERROR", 0, "실행하지 못했습니다: " + e);
        } finally {
            synchronized (this) {
                busy = false;
            }
        }
    }

    /**
     * 실행 폴더의 기록을 읽어 돌려준다. 도는 중에도 끝난 시도까지 보인다.
     * 공개 사례는 입력·기대값·실제값을, 비공개 사례는 통과한 수와 전체 수만 보낸다.
     */
    private void runDetail(HttpExchange exchange, String runId) throws IOException {
        if (!RUN_ID.matcher(runId).matches()) {
            throw new IllegalArgumentException("실행 이름이 올바르지 않습니다.");
        }
        Path runDir = settings.runsDir().resolve(runId).normalize();
        if (!runDir.startsWith(settings.runsDir()) || !Files.isDirectory(runDir)) {
            json(exchange, 404, Map.of("error", "없는 실행입니다."));
            return;
        }
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("runId", runId);
        Path resultFile = runDir.resolve("result.json");
        JsonNode result = Files.isRegularFile(resultFile) ? OBJECT_MAPPER.readTree(read(resultFile)) : null;
        detail.put("finished", result != null);
        if (result != null) {
            detail.put("status", result.path("status").asString());
            if (result.has("memoryEnabled")) {
                detail.put("memoryEnabled", result.path("memoryEnabled").asBoolean());
                detail.put("evidenceCount", result.path("evidenceCount").asInt());
            }
            detail.put("detail", result.path("detail").asString(""));
            detail.put("startedAt", result.path("startedAt").asString(""));
            detail.put("finishedAt", result.path("finishedAt").asString(""));
        }
        List<Map<String, Object>> attempts = new ArrayList<>();
        for (int number = 1; Files.isDirectory(runDir.resolve("attempt-" + number)); number++) {
            Path attemptDir = runDir.resolve("attempt-" + number);
            Map<String, Object> attempt = new LinkedHashMap<>();
            attempt.put("attempt", number);
            attempt.put("response", readOrNull(attemptDir.resolve("raw-response.txt")));
            attempt.put("body", readOrNull(attemptDir.resolve("body.txt")));
            if (result != null && result.path("attempts").size() >= number) {
                JsonNode recorded = result.path("attempts").get(number - 1);
                attempt.put("outcome", recorded.path("outcome").asString());
                attempt.put("outcomeDetail", recorded.path("detail").asString(""));
            }
            Path judged = attemptDir.resolve("judge").resolve("judge-result.json");
            if (Files.isRegularFile(judged)) {
                attempt.put("cases", cases(OBJECT_MAPPER.readTree(read(judged))));
            }
            attempts.add(attempt);
        }
        detail.put("attempts", attempts);
        json(exchange, 200, detail);
    }

    private static Map<String, Object> cases(JsonNode judgeResult) {
        List<Map<String, Object>> shown = new ArrayList<>();
        int hidden = 0;
        int hiddenPassed = 0;
        for (JsonNode testCase : judgeResult.path("cases")) {
            boolean passed = testCase.path("passed").asBoolean();
            if (!"public".equals(testCase.path("visibility").asString())) {
                hidden++;
                hiddenPassed += passed ? 1 : 0;
                continue;
            }
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("name", testCase.path("name").asString());
            row.put("input", testCase.path("input").asString());
            row.put("expected", testCase.path("expected").asString());
            row.put("actual", testCase.path("actual").isNull() ? null : testCase.path("actual").asString());
            row.put("error", testCase.path("error").isNull() ? null : testCase.path("error").asString());
            row.put("passed", passed);
            shown.add(row);
        }
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("public", shown);
        summary.put("hiddenTotal", hidden);
        summary.put("hiddenPassed", hiddenPassed);
        return summary;
    }

    private static String query(HttpExchange exchange, String name) {
        String query = exchange.getRequestURI().getQuery();
        if (query == null) {
            return null;
        }
        for (String part : query.split("&")) {
            int equals = part.indexOf('=');
            if (equals > 0 && part.substring(0, equals).equals(name)) {
                return part.substring(equals + 1);
            }
        }
        return null;
    }

    private static void json(HttpExchange exchange, int status, Object value) throws IOException {
        byte[] body = OBJECT_MAPPER.writeValueAsBytes(value);
        exchange.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        exchange.getResponseHeaders().set("Cache-Control", "no-store");
        exchange.sendResponseHeaders(status, body.length);
        exchange.getResponseBody().write(body);
    }

    private static String readOrNull(Path path) throws IOException {
        return Files.isRegularFile(path) ? read(path) : null;
    }

    private static String read(Path path) throws IOException {
        return Files.readString(path, StandardCharsets.UTF_8);
    }
}
