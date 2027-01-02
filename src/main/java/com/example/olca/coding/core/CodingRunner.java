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
import com.example.olca.coding.core.RunProgressListener.Phase;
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
 * 답안 요청, 반영, 판정을 순서대로 진행하고 증적을 남긴다. 답안이 통과하지 못했을 때의 진행 방식은 둘이다.
 * 재시도: 실패 내용을 전달하고 고친 답을 다시 받는다(기본 1번).
 * 후보 선택: 실패 내용을 전달하지 않고 같은 요청으로 다음 후보를 받아, 공개 사례를 모두 통과한 첫 후보를 낸다.
 * 답안은 AnswerProvider만 만들고, 통과 여부는 JudgeRunner만 정한다.
 */
public final class CodingRunner {

    /** 판정 실패 뒤 다시 받을 수 있는 횟수의 기본값. */
    private static final int DEFAULT_RETRIES = 1;
    private static final DateTimeFormatter RUN_ID_TIME =
            DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss'Z'").withZone(ZoneOffset.UTC);
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final Path tasksRoot;
    private final Path runsRoot;
    private final JudgeRunner judgeRunner;
    private final String runtime;
    private final int retryLimit;
    private final String selfCheckMode;
    /** 0이면 재시도 흐름, 2 이상이면 후보 선택 흐름이고 값은 받을 후보의 최대 개수다. */
    private final int candidateLimit;

    public CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, null, 0);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime, Integer retries,
                         int candidateLimit) {
        this.tasksRoot = tasksRoot.toAbsolutePath().normalize();
        this.runsRoot = runsRoot.toAbsolutePath().normalize();
        this.judgeRunner = judgeRunner;
        this.runtime = runtime;
        this.retryLimit = retries == null ? DEFAULT_RETRIES : retries;
        this.selfCheckMode = candidateLimit > 0 ? "select" + candidateLimit
                : retries == null ? "off" : retries == 0 ? "first" : "retry" + retries;
        this.candidateLimit = candidateLimit;
    }

    /** 첫 답 하나만 판정하며 실패해도 피드백을 보내지 않는다. */
    public CodingRunner firstOnly() {
        if (candidateLimit > 0 || !selfCheckMode.equals("off")) {
            throw new IllegalArgumentException("첫 답 측정은 다른 흐름과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, 0, 0);
    }

    /** 재시도 횟수를 바꾼 실행기를 돌려준다. 판정과 실패 전달 방식은 그대로다. */
    public CodingRunner withRetries(int retries) {
        if (retries < 1) {
            throw new IllegalArgumentException("재시도 횟수는 1 이상이어야 합니다.");
        }
        if (candidateLimit > 0 || selfCheckMode.equals("first")) {
            throw new IllegalArgumentException("재시도 횟수는 후보 선택과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, retries, 0);
    }

    /**
     * 후보 선택 흐름으로 바꾼 실행기를 돌려준다. 같은 첫 요청으로 답안을 최대 candidates개까지 차례로 받고(실패 내용은
     * 전달하지 않는다), 공개 사례를 모두 통과한 첫 후보를 제출한 것으로 본다. 그 후보의 비공개 사례 결과가 공식 판정이고
     * 그 뒤로는 후보를 더 받지 않는다. 규칙 위반은 어느 후보에서든 즉시 중단한다.
     * 후보마다 답이 달라지도록 요청의 시드와 온도를 정하는 것은 답안을 주는 쪽의 일이다.
     */
    public CodingRunner withCandidates(int candidates) {
        if (candidates < 2) {
            throw new IllegalArgumentException("후보 수는 2 이상이어야 합니다.");
        }
        if (selfCheckMode.startsWith("retry") || selfCheckMode.equals("first")) {
            throw new IllegalArgumentException("후보 선택은 재시도 횟수 변경과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, null, candidates);
    }

    public CodingRunResult run(String taskId, AnswerProvider provider) throws IOException {
        return run(taskId, provider, RunProgressListener.NONE);
    }

    public CodingRunResult run(String taskId, AnswerProvider provider, RunProgressListener listener)
            throws IOException {
        return run(taskId, provider, listener, null);
    }

    public CodingRunResult run(String taskId, AnswerProvider provider, RunProgressListener listener,
                               CodingMemory memory) throws IOException {
        CodingTask task = CodingTask.load(tasksRoot, taskId);
        Instant startedAt = Instant.now();
        String runId = RUN_ID_TIME.format(startedAt) + "-" + taskId + "-" + randomSuffix();
        Path runDir = runsRoot.resolve(runId);
        Files.createDirectories(runDir);
        Path imagePin = runDir.resolve("image-id.txt");
        try {
            CodingMemory.Selection selection = memory == null ? null : memory.select(task);
            if (selection != null) {
                write(runDir.resolve("memory.json"), OBJECT_MAPPER.writeValueAsString(selection.trace()) + "\n");
            }
            return runAttempts(task, provider, listener, startedAt, runId, runDir, imagePin, selection, memory);
        } finally {
            judgeRunner.releaseRunImage(imagePin);
        }
    }

    private CodingRunResult runAttempts(CodingTask task, AnswerProvider provider, RunProgressListener listener,
                                        Instant startedAt, String runId, Path runDir, Path imagePin,
                                        CodingMemory.Selection selection, CodingMemory memory) throws IOException {
        String prefix = selection == null ? "" : selection.prefix();
        String taskId = task.id();
        RunProgressListener progress = (id, tid, phase, attempt, message) -> {
            try {
                listener.onProgress(id, tid, phase, attempt, message);
            } catch (RuntimeException ignored) {
                // 진행 표시가 실패해도 실행과 판정은 계속한다.
            }
        };
        progress.onProgress(runId, taskId, Phase.RUN_STARTED, 0, "과제 " + taskId + " 실행을 시작합니다.");

        List<Attempt> attempts = new ArrayList<>();
        List<Path> answerFiles = new ArrayList<>();
        boolean injected = false;
        Status status = null;
        String detail = null;
        String feedback = null;
        String feedbackFile = null;
        String previousAnswer = null;

        boolean selecting = candidateLimit > 0;
        int maxAttempts = selecting ? candidateLimit : 1 + retryLimit;
        var mode = memory == null ? RequestContext.Mode.STANDARD : memory.mode();
        if (mode != RequestContext.Mode.STANDARD && candidateLimit != 3) {
            throw new IllegalArgumentException("요청 구성 실험은 select3에서만 지원합니다.");
        }
        for (int number = 1; number <= maxAttempts && status == null; number++) {
            Path attemptDir = runDir.resolve("attempt-" + number);
            Files.createDirectories(attemptDir);
            String source = provider.source(number);
            injected |= !AnswerProvider.SOURCE_OLCA.equals(source);

            String contextMessage = "";
            if (mode != RequestContext.Mode.STANDARD) {
                var trigger = RequestContext.Trigger.FIRST;
                if (!attempts.isEmpty()) {
                    trigger = switch (attempts.getLast().outcome()) {
                        case "FORMAT_ERROR" -> RequestContext.Trigger.FORMAT;
                        case "COMPILE_ERROR" -> RequestContext.Trigger.COMPILE;
                        // Selection stops immediately when all public cases pass.
                        case "TESTS_FAILED" -> RequestContext.Trigger.PUBLIC_FAILURE;
                        default -> RequestContext.Trigger.UNCHANGED;
                    };
                }
                var active = number > 1 && mode.reselects()
                        ? memory.select(task, trigger) : selection;
                var prepared = RequestContext.prepare(mode, task, active, trigger);
                prefix = prepared.prefix();
                write(attemptDir.resolve("request-context.json"),
                        OBJECT_MAPPER.writeValueAsString(prepared.trace()) + "\n");
                contextMessage = " · " + trigger + " · 기억 " + prepared.trace().ids()
                        + " · " + prepared.trace().characters() + "자";
                if (active.review() != null) {
                    write(attemptDir.resolve("memory-decision.json"),
                            OBJECT_MAPPER.writeValueAsString(active.review()) + "\n");
                    for (var decision : active.review().rulings()) {
                        contextMessage += " · " + decision.id() + " " + decision.action() + " " + decision.reason();
                    }
                }
            }
            String userPrompt = prefix + (feedback == null ? PromptFactory.firstPrompt(task)
                    : PromptFactory.retryPrompt(task, previousAnswer, feedback));
            String systemPrompt = PromptFactory.systemPrompt(task);
            write(attemptDir.resolve("prompt.txt"), "[system]\n" + systemPrompt + "\n[user]\n" + userPrompt);

            progress.onProgress(runId, taskId, Phase.ASKING_MODEL, number,
                    number + "차 답안을 요청하고 있습니다. (출처: " + source + ")" + contextMessage);
            String response;
            try {
                response = provider.answer(new AnswerRequest(number, systemPrompt, userPrompt));
            } catch (Exception e) {
                if (selecting && e instanceof AnswerProvider.AnswerAborted) {
                    // 모델이 이 후보를 내지 못했다. 형식 오류처럼 버리고 다음 후보를 받는다. 재시도 흐름에서는 검증 불가로 끝낸다.
                    detail = "모델 서버가 이 후보의 생성을 중단했습니다: " + e.getMessage();
                    attempts.add(attempt(number, source, "ANSWER_ABORTED", detail, false, null, attemptDir));
                    progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number, "후보를 받지 못했습니다(생성 중단).");
                    if (number == maxAttempts) {
                        status = Status.FAIL_AFTER_RETRY;
                        detail = "후보 " + maxAttempts + "개 중 공개 사례를 모두 통과한 답이 없습니다. 마지막 후보: " + detail;
                    }
                    continue;
                }
                detail = "답안을 받아 오지 못했습니다: " + e;
                attempts.add(attempt(number, source, "ANSWER_UNAVAILABLE", detail, false, null, attemptDir));
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number, "답안을 받아 오지 못했습니다.");
                status = Status.ENV_UNVERIFIABLE;
                break;
            }
            write(attemptDir.resolve("raw-response.txt"), response == null ? "" : response);
            progress.onProgress(runId, taskId, Phase.ANSWER_RECEIVED, number,
                    "응답을 받았습니다. 본문을 꺼내고 허용 범위를 확인합니다.");

            Extraction extraction = AnswerExtractor.extract(response, task);
            if (extraction instanceof Violation violation) {
                detail = violation.reason();
                attempts.add(attempt(number, source, "RULE_VIOLATION", detail, false, null, attemptDir));
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number, "규칙 위반: " + detail);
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
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number, "응답 형식 오류: " + detail);
            } else {
                Body body = (Body) extraction;
                write(attemptDir.resolve("body.txt"), body.body() + "\n");
                Path answerFile = attemptDir.resolve(task.answerFileName());
                write(answerFile, AnswerApplier.apply(task, body.body()));
                answerFiles.add(answerFile);
                // 실패 내용을 받고도 이전과 같은 본문을 다시 냈는지 기록한다. 공백 차이는 무시한다.
                boolean repeated = previousAnswer != null
                        && body.body().replaceAll("\\s+", "").equals(previousAnswer.replaceAll("\\s+", ""));
                previousAnswer = body.body();

                final int attemptNumber = number;
                JudgeOutcome outcome = judgeRunner.judge(task, answerFile, attemptDir.resolve("judge"), imagePin,
                        stage -> progress.onProgress(runId, taskId, judgePhase(stage), attemptNumber, judgeMessage(stage)));
                outcomeName = outcome.kind().name();
                detail = outcome.detail();
                failureFeedback = PromptFactory.judgeFeedback(outcome);
                attempts.add(attempt(number, source, outcomeName, detail, body.unwrapped(), outcome.result(), attemptDir,
                        repeated));
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number,
                        number + "차 판정: " + outcomeName + " - " + firstLine(detail));

                if (outcome.kind() == Kind.PASSED) {
                    status = number == 1 ? Status.PASS_FIRST_TRY
                            : selecting ? Status.PASS_SELECTED : Status.PASS_AFTER_FIX;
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
                if (selecting && outcome.kind() == Kind.TESTS_FAILED && failedCount(outcome.result(), true) == 0) {
                    // 공개 사례를 모두 통과해 뽑힌 후보다. 비공개 사례에서 틀렸으므로 공식 판정은 실패이고 후보를 더 받지 않는다.
                    detail = number + "번째 후보가 공개 사례를 통과해 뽑혔지만 공식 판정의 비공개 사례 "
                            + failedCount(outcome.result(), false) + "개가 실패했습니다.";
                    status = Status.FAIL_AFTER_RETRY;
                    break;
                }
            }

            if (number == maxAttempts) {
                status = Status.FAIL_AFTER_RETRY;
                if (selecting) {
                    detail = "후보 " + maxAttempts + "개 중 공개 사례를 모두 통과한 답이 없습니다. 마지막 후보: " + detail;
                }
            } else if (selecting) {
                // 후보의 실패 본문은 전달하지 않는다.
                progress.onProgress(runId, taskId, Phase.FEEDBACK_SENT, number,
                        mode.reselects()
                                ? "다음 후보의 기억을 다시 선택합니다. 실패 내용은 전달하지 않습니다."
                                : "이 후보는 버리고 같은 요청으로 다음 후보를 받습니다. 실패 내용은 전달하지 않습니다.");
            } else {
                feedback = failureFeedback;
                Path feedbackPath = runDir.resolve("feedback-" + number + ".txt");
                write(feedbackPath, feedback);
                feedbackFile = runDir.relativize(feedbackPath).toString();
                progress.onProgress(runId, taskId, Phase.FEEDBACK_SENT, number,
                        "실패 내용을 정리해 다음 시도에 전달합니다.");
            }
        }

        String diffFile = answerFiles.size() >= 2 ? writeDiff(runDir, answerFiles.get(answerFiles.size() - 2),
                answerFiles.get(answerFiles.size() - 1)) : null;

        CodingRunResult result = new CodingRunResult(
                runId,
                taskId,
                status,
                status.label(),
                status == Status.PASS_AFTER_FIX,
                injected,
                runtime,
                selfCheckMode,
                selection != null,
                selection == null ? 0 : selection.trace().hits().size(),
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
        progress.onProgress(runId, taskId, Phase.RUN_FINISHED, attempts.size(),
                "최종 결과: " + status.label() + " (" + status.name() + ")");
        return result;
    }

    private static int failedCount(JsonNode judgeResult, boolean publicCases) {
        int failed = 0;
        for (JsonNode testCase : judgeResult == null ? List.<JsonNode>of() : judgeResult.path("cases")) {
            if (!testCase.path("passed").asBoolean()
                    && publicCases == "public".equals(testCase.path("visibility").asString())) {
                failed++;
            }
        }
        return failed;
    }

    private static Phase judgePhase(String stage) {
        return switch (stage) {
            case "image" -> Phase.JUDGE_IMAGE;
            case "prepare" -> Phase.JUDGE_PREPARE;
            case "compare" -> Phase.JUDGE_COMPARE;
            default -> Phase.JUDGE_RUN;
        };
    }

    private static String judgeMessage(String stage) {
        return switch (stage) {
            case "image" -> "격리 환경 이미지를 준비하고 있습니다.";
            case "prepare" -> "답안 파일이 본문 구간만 바꿨는지 확인하고 입력을 준비합니다.";
            case "compare" -> "실행 기록을 기대값과 비교하고 있습니다.";
            default -> "격리 환경에서 답안을 컴파일하고 전체 입력으로 실행하고 있습니다.";
        };
    }

    private static String firstLine(String text) {
        return text == null ? "" : text.lines().findFirst().orElse("");
    }

    private Attempt attempt(int number, String source, String outcome, String detail, boolean unwrapped,
                            JsonNode judgeResult, Path attemptDir) {
        return attempt(number, source, outcome, detail, unwrapped, judgeResult, attemptDir, false);
    }

    private Attempt attempt(int number, String source, String outcome, String detail, boolean unwrapped,
                            JsonNode judgeResult, Path attemptDir, boolean repeatedPreviousAnswer) {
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
                repeatedPreviousAnswer,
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
