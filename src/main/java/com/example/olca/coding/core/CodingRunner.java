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
    private final EvidenceFinder evidenceFinder;
    private final int selfCheckFixLimit;

    public CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, null);
    }

    /**
     * 자체 검증 흐름으로 바꾼 실행기를 돌려준다. 답안을 제출하기 전에 격리 환경에서 직접 실행해 보고,
     * 형식·컴파일·허용 연산·공개 사례에서 문제가 나오면 그 결과를 받아 최대 fixLimit번 스스로 고친다.
     * 공개 사례가 모두 맞은 답안만 제출된 것으로 보고, 그 실행의 비공개 사례 결과가 공식 판정이다.
     * 공식 판정 뒤의 재시도는 없다. 비공개 사례의 결과는 고치는 동안 모델에 전달되지 않는다.
     */
    public CodingRunner withSelfCheck(int fixLimit) {
        if (fixLimit < 1) {
            throw new IllegalArgumentException("자체 검증의 수정 횟수는 1 이상이어야 합니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, fixLimit);
    }

    /** evidenceFinder가 null이면 근거 검색 없이 과제 글만으로 답안을 요청한다. */
    public CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                        EvidenceFinder evidenceFinder) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 0);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                         EvidenceFinder evidenceFinder, int selfCheckFixLimit) {
        this.selfCheckFixLimit = selfCheckFixLimit;
        this.evidenceFinder = evidenceFinder;
        this.tasksRoot = tasksRoot.toAbsolutePath().normalize();
        this.runsRoot = runsRoot.toAbsolutePath().normalize();
        this.judgeRunner = judgeRunner;
        this.runtime = runtime;
    }

    public CodingRunResult run(String taskId, AnswerProvider provider) throws IOException {
        return run(taskId, provider, RunProgressListener.NONE);
    }

    public CodingRunResult run(String taskId, AnswerProvider provider, RunProgressListener listener)
            throws IOException {
        CodingTask task = CodingTask.load(tasksRoot, taskId);
        Instant startedAt = Instant.now();
        String runId = RUN_ID_TIME.format(startedAt) + "-" + taskId + "-" + randomSuffix();
        Path runDir = runsRoot.resolve(runId);
        Files.createDirectories(runDir);
        Path imagePin = runDir.resolve("image-id.txt");
        try {
            return runAttempts(task, provider, listener, startedAt, runId, runDir, imagePin);
        } finally {
            judgeRunner.releaseRunImage(imagePin);
        }
    }

    private CodingRunResult runAttempts(CodingTask task, AnswerProvider provider, RunProgressListener listener,
                                        Instant startedAt, String runId, Path runDir, Path imagePin) throws IOException {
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

        List<EvidenceFinder.Evidence> evidence = List.of();
        String evidenceFile = null;
        if (evidenceFinder != null) {
            progress.onProgress(runId, taskId, Phase.SEARCHING_EVIDENCE, 0, "공식 문서 근거를 찾고 있습니다.");
            EvidenceFinder.Found found = evidenceFinder.find(task);
            evidence = found.items();
            evidenceFile = runDir.resolve("evidence.json").toString();
            write(Path.of(evidenceFile),
                    OBJECT_MAPPER.writerWithDefaultPrettyPrinter().writeValueAsString(found) + "\n");
            progress.onProgress(runId, taskId, Phase.SEARCHING_EVIDENCE, 0, evidence.isEmpty()
                    ? "근거 없이 진행합니다. (" + found.note() + ")"
                    : "근거 " + evidence.size() + "건을 찾았습니다. 검색어: " + String.join(", ", found.terms()));
        }

        boolean selfCheck = selfCheckFixLimit > 0;
        int maxAttempts = selfCheck ? 1 + selfCheckFixLimit : MAX_ATTEMPTS;
        for (int number = 1; number <= maxAttempts && status == null; number++) {
            Path attemptDir = runDir.resolve("attempt-" + number);
            Files.createDirectories(attemptDir);
            String source = provider.source(number);
            injected |= !AnswerProvider.SOURCE_OLCA.equals(source);

            String userPrompt = feedback == null
                    ? PromptFactory.firstPrompt(task, evidence)
                    : selfCheck ? PromptFactory.selfCheckPrompt(task, evidence, previousAnswer, feedback)
                    : PromptFactory.retryPrompt(task, evidence, previousAnswer, feedback);
            write(attemptDir.resolve("prompt.txt"),
                    "[system]\n" + PromptFactory.systemPrompt(task) + "\n[user]\n" + userPrompt);

            progress.onProgress(runId, taskId, Phase.ASKING_MODEL, number,
                    number + "차 답안을 요청하고 있습니다. (출처: " + source + ")");
            String response;
            try {
                response = provider.answer(new AnswerRequest(number, PromptFactory.systemPrompt(task), userPrompt));
            } catch (Exception e) {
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
                // 자체 검증에서는 허용되지 않은 연산도 고칠 수 있는 실행 결과로 본다(판정 스크립트의 종료 코드 51).
                boolean operationBlocked = selfCheck && outcome.kind() == Kind.RULE_VIOLATION && outcome.exitCode() == 51;
                outcomeName = operationBlocked ? "OPERATION_BLOCKED" : outcome.kind().name();
                detail = outcome.detail();
                failureFeedback = selfCheck ? PromptFactory.selfCheckFeedback(outcome)
                        : PromptFactory.judgeFeedback(outcome);
                attempts.add(attempt(number, source, outcomeName, detail, body.unwrapped(), outcome.result(), attemptDir,
                        repeated));
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number,
                        number + "차 판정: " + outcomeName + " - " + firstLine(detail));

                if (outcome.kind() == Kind.PASSED) {
                    status = number == 1 ? Status.PASS_FIRST_TRY : Status.PASS_AFTER_FIX;
                    break;
                }
                if (outcome.kind() == Kind.ENVIRONMENT_ERROR) {
                    status = Status.ENV_UNVERIFIABLE;
                    break;
                }
                if (outcome.kind() == Kind.RULE_VIOLATION && !operationBlocked) {
                    status = Status.RULE_VIOLATION;
                    break;
                }
                if (selfCheck && outcome.kind() == Kind.TESTS_FAILED && failedCount(outcome.result(), true) == 0) {
                    // 공개 사례가 모두 맞아 제출된 답안이다. 비공개 사례에서 틀렸으므로 공식 판정은 실패이고 더 고치지 않는다.
                    detail = "자체 검증(공개 사례)은 통과했지만 공식 판정의 비공개 사례 "
                            + failedCount(outcome.result(), false) + "개가 실패했습니다.";
                    status = Status.FAIL_AFTER_RETRY;
                    break;
                }
                if (selfCheck && repeated) {
                    detail = "실행 결과를 받고도 같은 본문을 다시 보내 자체 검증을 멈췄습니다. " + firstLine(detail);
                    status = Status.FAIL_AFTER_RETRY;
                    break;
                }
            }

            if (number == maxAttempts) {
                status = Status.FAIL_AFTER_RETRY;
            } else {
                feedback = failureFeedback;
                Path feedbackPath = runDir.resolve("feedback-" + number + ".txt");
                write(feedbackPath, feedback);
                feedbackFile = runDir.relativize(feedbackPath).toString();
                progress.onProgress(runId, taskId, Phase.FEEDBACK_SENT, number,
                        selfCheck ? "직접 실행해 본 결과를 정리해 스스로 고치게 합니다."
                                : "실패 내용을 정리해 다음 시도에 전달합니다.");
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
                runDir.toString(),
                startedAt.toString(),
                Instant.now().toString(),
                detail,
                feedbackFile,
                diffFile,
                evidence.size(),
                evidenceFile,
                selfCheckFixLimit,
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
