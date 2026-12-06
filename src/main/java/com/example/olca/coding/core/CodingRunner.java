package com.example.olca.coding.core;

import com.example.olca.coding.core.AnswerExtractor.Body;
import com.example.olca.coding.core.AnswerExtractor.Extraction;
import com.example.olca.coding.core.AnswerExtractor.FormatError;
import com.example.olca.coding.core.AnswerExtractor.Violation;
import com.example.olca.coding.core.AnswerProvider.AnswerRequest;
import com.example.olca.coding.core.CodingRunResult.Attempt;
import com.example.olca.coding.core.CodingRunResult.Status;
import com.example.olca.coding.core.JudgeRunner.JudgeOutcome;
import com.example.olca.coding.core.JudgeRunner.Kind;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;

/**
 * 답안 요청, 반영, 판정, 실패 전달, 한 번의 재시도를 순서대로 진행하고 증적을 남긴다.
 * 답안은 AnswerProvider만 만들고, 통과 여부는 JudgeRunner만 정한다.
 */
public final class CodingRunner {

    private static final int MAX_ATTEMPTS = 2;
    private static final DateTimeFormatter RUN_ID_TIME =
            DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss'Z'").withZone(ZoneOffset.UTC);
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final Path tasksRoot;
    private final Path runsRoot;
    private final JudgeRunner judgeRunner;
    private final String runtime;

    public CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime) {
        this.tasksRoot = tasksRoot.toAbsolutePath().normalize();
        this.runsRoot = runsRoot.toAbsolutePath().normalize();
        this.judgeRunner = judgeRunner;
        this.runtime = runtime;
    }

    public CodingRunResult run(String taskId, AnswerProvider provider) throws IOException {
        CodingTask task = CodingTask.load(tasksRoot, taskId);
        Instant startedAt = Instant.now();
        String runId = RUN_ID_TIME.format(startedAt) + "-" + taskId + "-" + randomSuffix();
        Path runDir = runsRoot.resolve(runId);
        Files.createDirectories(runDir);

        List<Attempt> attempts = new ArrayList<>();
        List<Path> answerFiles = new ArrayList<>();
        boolean injected = false;
        Status status = null;
        String detail = null;
        String feedback = null;
        String feedbackFile = null;
        String previousAnswer = null;

        for (int number = 1; number <= MAX_ATTEMPTS && status == null; number++) {
            Path attemptDir = runDir.resolve("attempt-" + number);
            Files.createDirectories(attemptDir);
            String source = provider.source(number);
            injected |= !AnswerProvider.SOURCE_OLCA.equals(source);

            String userPrompt = feedback == null
                    ? PromptFactory.firstPrompt(task)
                    : PromptFactory.retryPrompt(task, previousAnswer, feedback);
            write(attemptDir.resolve("prompt.txt"),
                    "[system]\n" + PromptFactory.systemPrompt(task) + "\n[user]\n" + userPrompt);

            String response;
            try {
                response = provider.answer(new AnswerRequest(number, PromptFactory.systemPrompt(task), userPrompt));
            } catch (Exception e) {
                detail = "답안을 받아 오지 못했습니다: " + e;
                attempts.add(attempt(number, source, "ANSWER_UNAVAILABLE", detail, false, null, attemptDir));
                status = Status.ENV_UNVERIFIABLE;
                break;
            }
            write(attemptDir.resolve("raw-response.txt"), response == null ? "" : response);

            Extraction extraction = AnswerExtractor.extract(response, task);
            if (extraction instanceof Violation violation) {
                detail = violation.reason();
                attempts.add(attempt(number, source, "RULE_VIOLATION", detail, false, null, attemptDir));
                status = Status.RULE_VIOLATION;
                break;
            }

            String outcomeName;
            String failureFeedback;
            if (extraction instanceof FormatError formatError) {
                outcomeName = "FORMAT_ERROR";
                detail = formatError.reason();
                failureFeedback = PromptFactory.formatErrorFeedback(formatError.reason());
                previousAnswer = response;
                attempts.add(attempt(number, source, outcomeName, detail, false, null, attemptDir));
            } else {
                Body body = (Body) extraction;
                write(attemptDir.resolve("body.txt"), body.body() + "\n");
                Path answerFile = attemptDir.resolve(task.answerFileName());
                write(answerFile, AnswerApplier.apply(task, body.body()));
                answerFiles.add(answerFile);
                previousAnswer = body.body();

                JudgeOutcome outcome = judgeRunner.judge(task, answerFile, attemptDir.resolve("judge"));
                outcomeName = outcome.kind().name();
                detail = outcome.detail();
                failureFeedback = PromptFactory.judgeFeedback(outcome);
                attempts.add(attempt(number, source, outcomeName, detail, body.unwrapped(), outcome.result(), attemptDir));

                if (outcome.kind() == Kind.PASSED) {
                    status = number == 1 ? Status.PASS_FIRST_TRY : Status.PASS_AFTER_FIX;
                    break;
                }
                if (outcome.kind() == Kind.ENVIRONMENT_ERROR) {
                    status = Status.ENV_UNVERIFIABLE;
                    break;
                }
                if (outcome.kind() == Kind.RULE_VIOLATION) {
                    status = Status.RULE_VIOLATION;
                    break;
                }
            }

            if (number == MAX_ATTEMPTS) {
                status = Status.FAIL_AFTER_RETRY;
            } else {
                feedback = failureFeedback;
                Path feedbackPath = runDir.resolve("feedback-" + number + ".txt");
                write(feedbackPath, feedback);
                feedbackFile = runDir.relativize(feedbackPath).toString();
            }
        }

        String diffFile = answerFiles.size() == 2 ? writeDiff(runDir, answerFiles.get(0), answerFiles.get(1)) : null;

        CodingRunResult result = new CodingRunResult(
                runId,
                taskId,
                status,
                status.label(),
                status == Status.PASS_AFTER_FIX,
                injected,
                runtime,
                runDir.toString(),
                startedAt.toString(),
                Instant.now().toString(),
                detail,
                feedbackFile,
                diffFile,
                List.copyOf(attempts)
        );
        write(runDir.resolve("result.json"),
                OBJECT_MAPPER.writerWithDefaultPrettyPrinter().writeValueAsString(result) + "\n");
        write(runsRoot.resolve("latest-run.txt"), runId + "\n");
        return result;
    }

    private Attempt attempt(int number, String source, String outcome, String detail, boolean unwrapped,
                            JsonNode judgeResult, Path attemptDir) {
        int publicFailed = 0;
        int holdoutFailed = 0;
        if (judgeResult != null) {
            for (JsonNode testCase : judgeResult.path("cases")) {
                if (testCase.path("passed").asBoolean()) {
                    continue;
                }
                if ("public".equals(testCase.path("visibility").asString())) {
                    publicFailed++;
                } else {
                    holdoutFailed++;
                }
            }
        }
        Path judgeDir = attemptDir.resolve("judge");
        return new Attempt(
                number,
                source,
                outcome,
                detail,
                unwrapped,
                publicFailed,
                holdoutFailed,
                publicFailed == 0 && holdoutFailed > 0,
                readOrNull(judgeDir.resolve("image-id.txt")),
                readOrNull(judgeDir.resolve("toolchain-version.txt")),
                readOrNull(judgeDir.resolve("command.txt")),
                attemptDir.getFileName().toString()
        );
    }

    private static String writeDiff(Path runDir, Path first, Path second) {
        Path diffPath = runDir.resolve("answer.diff");
        try {
            Process process = new ProcessBuilder("diff", "-u",
                    "--label", runDir.relativize(first).toString(),
                    "--label", runDir.relativize(second).toString(),
                    first.toString(), second.toString())
                    .redirectErrorStream(true)
                    .redirectOutput(diffPath.toFile())
                    .start();
            if (!process.waitFor(30, TimeUnit.SECONDS)) {
                process.destroyForcibly();
                return null;
            }
            if (Files.size(diffPath) == 0) {
                write(diffPath, "(두 답안 파일이 동일합니다)\n");
            }
            return runDir.relativize(diffPath).toString();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return null;
        } catch (IOException e) {
            return null;
        }
    }

    private static String readOrNull(Path path) {
        try {
            String text = Files.readString(path, StandardCharsets.UTF_8).lines()
                    .filter(line -> !line.startsWith("Picked up "))
                    .reduce("", (a, b) -> a.isEmpty() ? b : a + "\n" + b)
                    .strip();
            return text.isEmpty() ? null : text;
        } catch (IOException e) {
            return null;
        }
    }

    private static void write(Path path, String text) throws IOException {
        Files.writeString(path, text, StandardCharsets.UTF_8);
    }

    private static String randomSuffix() {
        byte[] bytes = new byte[3];
        ThreadLocalRandom.current().nextBytes(bytes);
        return HexFormat.of().formatHex(bytes);
    }
}
