package com.example.olca.coding.core;

import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * 앱이 보여 줄 과제 목록과 지난 실행의 증적을 읽기만 한다. 실행과 판정에는 관여하지 않는다.
 */
public class CodingRunArchive {

    public record TaskSummary(String id, String language, String signature, String requirement) {
    }

    public record AttemptFiles(int attempt, String rawResponse, String answer) {
    }

    public record RunDetail(JsonNode result, List<AttemptFiles> attempts, String feedback, String answerDiff,
                            String evidence) {
    }

    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();
    private static final Pattern RUN_ID = Pattern.compile("[A-Za-z0-9][A-Za-z0-9-]{0,127}");

    private final Path tasksRoot;
    private final Path runsRoot;

    public CodingRunArchive(Path tasksRoot, Path runsRoot) {
        this.tasksRoot = tasksRoot.toAbsolutePath().normalize();
        this.runsRoot = runsRoot.toAbsolutePath().normalize();
    }

    public List<TaskSummary> tasks() throws IOException {
        if (!Files.isDirectory(tasksRoot)) {
            return List.of();
        }
        List<String> ids;
        try (Stream<Path> children = Files.list(tasksRoot)) {
            ids = children.filter(path -> Files.isRegularFile(path.resolve("task.properties")))
                    .map(path -> path.getFileName().toString())
                    .sorted()
                    .toList();
        }
        List<TaskSummary> tasks = new ArrayList<>();
        for (String id : ids) {
            CodingTask task = CodingTask.load(tasksRoot, id);
            tasks.add(new TaskSummary(task.id(), task.language(), task.signature(), task.requirement()));
        }
        return tasks;
    }

    /** 끝난 실행만 돌려준다. 없는 실행이거나 아직 result.json이 없으면 null. */
    public RunDetail detail(String runId) throws IOException {
        if (runId == null || !RUN_ID.matcher(runId).matches()) {
            throw new IllegalArgumentException("Invalid run id: " + runId);
        }
        Path runDir = runsRoot.resolve(runId);
        Path resultFile = runDir.resolve("result.json");
        if (!Files.isRegularFile(resultFile)) {
            return null;
        }
        JsonNode result = OBJECT_MAPPER.readTree(read(resultFile));
        String answerFileName = CodingTask.load(tasksRoot, result.path("taskId").asString()).answerFileName();

        List<AttemptFiles> attempts = new ArrayList<>();
        for (int number = 1; Files.isDirectory(runDir.resolve("attempt-" + number)); number++) {
            Path attemptDir = runDir.resolve("attempt-" + number);
            attempts.add(new AttemptFiles(number,
                    readOrNull(attemptDir.resolve("raw-response.txt")),
                    readOrNull(attemptDir.resolve(answerFileName))));
        }
        return new RunDetail(result, attempts,
                readOrNull(runDir.resolve("feedback-1.txt")),
                readOrNull(runDir.resolve("answer.diff")),
                readOrNull(runDir.resolve("evidence.json")));
    }

    private static String readOrNull(Path path) throws IOException {
        return Files.isRegularFile(path) ? read(path) : null;
    }

    private static String read(Path path) throws IOException {
        return Files.readString(path, StandardCharsets.UTF_8);
    }
}
