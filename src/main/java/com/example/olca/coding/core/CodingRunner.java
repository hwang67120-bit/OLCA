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

    /** 기존 흐름에서 판정 실패 뒤 다시 받을 수 있는 횟수의 기본값. */
    private static final int DEFAULT_RETRIES = 1;
    private static final DateTimeFormatter RUN_ID_TIME =
            DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss'Z'").withZone(ZoneOffset.UTC);
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final Path tasksRoot;
    private final Path runsRoot;
    private final JudgeRunner judgeRunner;
    private final String runtime;
    private final EvidenceFinder evidenceFinder;
    private final int selfCheckFixLimit;
    private final SelfCheckMode selfCheckMode;
    private final FixedStart fixedStart;
    private final int retryLimit;
    private final int candidateLimit;
    private final boolean reasonFirst;
    private final boolean showExamples;

    /**
     * BASIC: 실행 결과를 주고 다시 받기만 한다.
     * GUIDED: 고친 답안이 나아졌는지 실행 결과로 비교해 알려 주고, 나빠진 수정은 버리고 가장 나았던 답안에서 다시
     * 고치게 한다. 예외가 난 줄을 알려 주고, 공개 사례의 값을 그대로 적은 본문은 실행하지 않는다.
     * DIAGNOSE: GUIDED에 더해, 고치기 전에 원인을 글로 먼저 쓰게 하고 그 글을 고치는 요청에 붙인다.
     */
    public enum SelfCheckMode {
        BASIC, GUIDED, DIAGNOSE
    }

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
        return withSelfCheck(fixLimit, SelfCheckMode.BASIC);
    }

    public CodingRunner withSelfCheck(int fixLimit, SelfCheckMode mode) {
        if (fixLimit < 1) {
            throw new IllegalArgumentException("자체 검증의 수정 횟수는 1 이상이어야 합니다.");
        }
        if (reasonFirst) {
            throw new IllegalArgumentException("풀이를 말로 먼저 쓰는 흐름은 자체 검증과 함께 쓸 수 없습니다.");
        }
        if (showExamples) {
            throw new IllegalArgumentException("공개 사례를 첫 요청에 넣는 흐름은 자체 검증과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, fixLimit, mode);
    }

    /**
     * 기존 흐름(판정 후 재시도)의 재시도 횟수를 바꾼 실행기를 돌려준다. 기본은 1번이다. 자체 검증과 수정 횟수를 맞춰
     * 비교하기 위한 것이고, 판정과 실패 전달 방식은 기존 흐름 그대로다(허용되지 않은 연산은 즉시 중단).
     */
    public CodingRunner withRetries(int retries) {
        if (retries < 1) {
            throw new IllegalArgumentException("재시도 횟수는 1 이상이어야 합니다.");
        }
        if (selfCheckFixLimit > 0) {
            throw new IllegalArgumentException("재시도 횟수는 자체 검증과 함께 쓸 수 없습니다. 자체 검증은 수정 횟수로 정합니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 0, null, null, retries, 0,
                reasonFirst, showExamples);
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
        if (selfCheckFixLimit > 0 || fixedStart != null || retryLimit != DEFAULT_RETRIES) {
            throw new IllegalArgumentException("후보 선택은 자체 검증, 재시도 횟수 변경, 고정한 실패 답안과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 0, null, null, DEFAULT_RETRIES,
                candidates, reasonFirst, showExamples);
    }

    /**
     * 코드 앞에 풀이를 말로 먼저 쓰게 하는 실행기를 돌려준다. 달라지는 것은 요청의 글뿐이다(PromptFactory의 reasonFirst).
     * 답을 꺼내는 방식, 허용 범위 검사, 판정, 재시도·후보 선택의 동작은 그대로다. 기존 흐름(재시도)과 후보 선택에 붙일 수 있고,
     * 자체 검증과 고정한 실패 답안에는 붙일 수 없다.
     */
    public CodingRunner withReasoningFirst() {
        if (selfCheckFixLimit > 0 || fixedStart != null) {
            throw new IllegalArgumentException("풀이를 말로 먼저 쓰는 흐름은 자체 검증, 고정한 실패 답안과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 0, null, null, retryLimit,
                candidateLimit, true, showExamples);
    }

    /**
     * 공개 사례의 입력과 기대값을 첫 요청부터 보여 주는 실행기를 돌려준다. 달라지는 것은 요청의 글뿐이다(PromptFactory의
     * 예시 구간). 종전에는 답이 틀린 뒤의 피드백에서만 보이던 정보다. 비공개 사례는 넣지 않고, 판정과 허용 범위 검사는 그대로다.
     * 기존 흐름(재시도)과 후보 선택에 붙일 수 있고, 자체 검증과 고정한 실패 답안에는 붙일 수 없다.
     */
    public CodingRunner withPublicExamples() {
        if (selfCheckFixLimit > 0 || fixedStart != null) {
            throw new IllegalArgumentException("공개 사례를 첫 요청에 넣는 흐름은 자체 검증, 고정한 실패 답안과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 0, null, null, retryLimit,
                candidateLimit, reasonFirst, true);
    }

    /**
     * 1차 답안을 새로 받지 않고, 이전 실행에 남은 실패 본문과 그때의 공개 피드백에서 출발해 한 번만 고치게 하는 실행기를
     * 돌려준다. 같은 실패 답안을 두 방식(guided, diagnose)에 넣어 고치는 단계만 비교하기 위한 것이다.
     * 고친 답안은 공개·비공개 사례 전체로 판정하고 끝낸다. 기록에서 이 수정은 2차 시도로 남는다.
     */
    public CodingRunner withFixedStart(FixedStart start, SelfCheckMode mode) {
        if (mode != SelfCheckMode.GUIDED && mode != SelfCheckMode.DIAGNOSE) {
            throw new IllegalArgumentException("고정한 실패 답안에서 출발하는 실행은 guided 또는 diagnose여야 합니다.");
        }
        if (reasonFirst || showExamples) {
            throw new IllegalArgumentException("풀이를 말로 먼저 쓰는 흐름과 공개 사례를 넣는 흐름은 고정한 실패 답안과 함께 쓸 수 없습니다.");
        }
        return new CodingRunner(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 1, mode, start);
    }

    /** 이전 실행에서 가져온 실패 본문과 공개 피드백. 해시는 원본 파일의 바이트로 계산한다. */
    public record FixedStart(String sourceRunId, String body, String feedback, String bodySha256,
                             String feedbackSha256) {
        public static FixedStart load(Path sourceRunDirectory) throws IOException {
            Path bodyFile = sourceRunDirectory.resolve("attempt-1").resolve("body.txt");
            Path feedbackFile = sourceRunDirectory.resolve("feedback-1.txt");
            if (!Files.isRegularFile(bodyFile) || !Files.isRegularFile(feedbackFile)) {
                throw new IllegalArgumentException("원본 실행에 attempt-1/body.txt 또는 feedback-1.txt가 없습니다: "
                        + sourceRunDirectory);
            }
            byte[] body = Files.readAllBytes(bodyFile);
            byte[] feedback = Files.readAllBytes(feedbackFile);
            // body.txt는 본문 뒤에 줄바꿈 하나를 붙여 저장한 것이라, 원래 실행에서 쓰인 본문으로 되돌린다.
            String bodyText = new String(body, StandardCharsets.UTF_8);
            if (bodyText.endsWith("\n")) {
                bodyText = bodyText.substring(0, bodyText.length() - 1);
            }
            return new FixedStart(sourceRunDirectory.getFileName().toString(), bodyText,
                    new String(feedback, StandardCharsets.UTF_8), sha256(body), sha256(feedback));
        }

        private static String sha256(byte[] bytes) {
            try {
                return HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(bytes));
            } catch (java.security.NoSuchAlgorithmException e) {
                throw new IllegalStateException(e);
            }
        }
    }

    /** evidenceFinder가 null이면 근거 검색 없이 과제 글만으로 답안을 요청한다. */
    public CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                        EvidenceFinder evidenceFinder) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, 0, null, null);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                         EvidenceFinder evidenceFinder, int selfCheckFixLimit, SelfCheckMode selfCheckMode) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, selfCheckFixLimit, selfCheckMode, null);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                         EvidenceFinder evidenceFinder, int selfCheckFixLimit, SelfCheckMode selfCheckMode,
                         FixedStart fixedStart) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, selfCheckFixLimit, selfCheckMode, fixedStart,
                DEFAULT_RETRIES);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                         EvidenceFinder evidenceFinder, int selfCheckFixLimit, SelfCheckMode selfCheckMode,
                         FixedStart fixedStart, int retryLimit) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, selfCheckFixLimit, selfCheckMode, fixedStart,
                retryLimit, 0);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                         EvidenceFinder evidenceFinder, int selfCheckFixLimit, SelfCheckMode selfCheckMode,
                         FixedStart fixedStart, int retryLimit, int candidateLimit) {
        this(tasksRoot, runsRoot, judgeRunner, runtime, evidenceFinder, selfCheckFixLimit, selfCheckMode, fixedStart,
                retryLimit, candidateLimit, false, false);
    }

    private CodingRunner(Path tasksRoot, Path runsRoot, JudgeRunner judgeRunner, String runtime,
                         EvidenceFinder evidenceFinder, int selfCheckFixLimit, SelfCheckMode selfCheckMode,
                         FixedStart fixedStart, int retryLimit, int candidateLimit, boolean reasonFirst,
                         boolean showExamples) {
        this.reasonFirst = reasonFirst;
        this.showExamples = showExamples;
        this.candidateLimit = candidateLimit;
        this.retryLimit = retryLimit;
        this.fixedStart = fixedStart;
        this.selfCheckFixLimit = selfCheckFixLimit;
        this.selfCheckMode = selfCheckMode;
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
        List<PromptFactory.Example> examples = showExamples ? PromptFactory.publicExamples(task) : List.of();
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
        List<CodingRunResult.AnalysisCall> analysisCalls = new ArrayList<>();
        boolean guided = selfCheck && selfCheckMode != SelfCheckMode.BASIC;
        boolean diagnose = selfCheck && selfCheckMode == SelfCheckMode.DIAGNOSE;
        // GUIDED에서 다음 수정의 출발점이 되는 답안(지금까지 가장 나았던 것)과 그 실행 결과.
        java.util.Map<String, Boolean> basePublic = null;
        int baseScore = Integer.MIN_VALUE;
        String baseFeedback = null;
        boolean caseFailuresShown = false;
        boolean selecting = candidateLimit > 0;
        int maxAttempts = selecting ? candidateLimit : selfCheck ? 1 + selfCheckFixLimit : 1 + retryLimit;
        int firstNumber = 1;
        if (fixedStart != null) {
            // 1차 답안은 받지 않는다. 가져온 본문과 피드백을 그대로 남기고 2차(수정)부터 시작한다.
            previousAnswer = fixedStart.body();
            feedback = fixedStart.feedback();
            caseFailuresShown = true;
            firstNumber = 2;
            Files.createDirectories(runDir.resolve("attempt-1"));
            write(runDir.resolve("attempt-1").resolve("body.txt"), fixedStart.body() + "\n");
            write(runDir.resolve("feedback-1.txt"), fixedStart.feedback());
            feedbackFile = "feedback-1.txt";
            java.util.Map<String, Object> origin = new java.util.LinkedHashMap<>();
            origin.put("sourceRunId", fixedStart.sourceRunId());
            origin.put("bodySha256", fixedStart.bodySha256());
            origin.put("feedbackSha256", fixedStart.feedbackSha256());
            origin.put("mode", selfCheckMode.name().toLowerCase());
            write(runDir.resolve("fixed-start.json"),
                    OBJECT_MAPPER.writerWithDefaultPrettyPrinter().writeValueAsString(origin) + "\n");
        }
        for (int number = firstNumber; number <= maxAttempts && status == null; number++) {
            Path attemptDir = runDir.resolve("attempt-" + number);
            Files.createDirectories(attemptDir);
            String source = provider.source(number);
            injected |= !AnswerProvider.SOURCE_OLCA.equals(source);

            if (diagnose && feedback != null && caseFailuresShown) {
                // 바로 고치게 하지 않고, 이전 답안이 왜 틀렸는지부터 쓰게 한다. 쓴 글은 고치는 요청에 그대로 붙인다.
                String analysisPrompt = PromptFactory.analysisPrompt(task, previousAnswer, feedback);
                write(attemptDir.resolve("analysis-prompt.txt"),
                        "[system]\n" + PromptFactory.ANALYSIS_SYSTEM_PROMPT + "\n[user]\n" + analysisPrompt);
                progress.onProgress(runId, taskId, Phase.ASKING_MODEL, number, "고치기 전에 원인을 먼저 쓰게 합니다.");
                String analysis = null;
                String analysisFailure = null;
                try {
                    analysis = provider.analysis(
                            new AnswerRequest(number, PromptFactory.ANALYSIS_SYSTEM_PROMPT, analysisPrompt));
                } catch (Exception e) {
                    analysisFailure = String.valueOf(e);
                    write(attemptDir.resolve("analysis-error.txt"), analysisFailure);
                }
                if (analysis != null && !analysis.isBlank()) {
                    write(attemptDir.resolve("analysis.txt"), analysis);
                    feedback = feedback.strip() + "\n\n[고치기 전에 직접 쓴 원인 분석]\n" + analysis.strip();
                    analysisCalls.add(new CodingRunResult.AnalysisCall(number, true, null));
                } else {
                    // 이 시도의 수정 요청은 분석 없이 나간다(guided와 같은 요청). 요청한 방식과 다르게 돈 것을 남긴다.
                    analysisCalls.add(new CodingRunResult.AnalysisCall(number, false,
                            analysisFailure != null ? analysisFailure : "빈 응답"));
                }
            }
            String userPrompt = feedback == null
                    ? PromptFactory.firstPrompt(task, evidence, reasonFirst, examples)
                    : selfCheck ? PromptFactory.selfCheckPrompt(task, evidence, previousAnswer, feedback)
                    : PromptFactory.retryPrompt(task, evidence, previousAnswer, feedback, reasonFirst, examples);
            String systemPrompt = PromptFactory.systemPrompt(task, reasonFirst);
            write(attemptDir.resolve("prompt.txt"), "[system]\n" + systemPrompt + "\n[user]\n" + userPrompt);

            progress.onProgress(runId, taskId, Phase.ASKING_MODEL, number,
                    number + "차 답안을 요청하고 있습니다. (출처: " + source + ")");
            String response;
            try {
                response = provider.answer(new AnswerRequest(number, systemPrompt, userPrompt));
            } catch (Exception e) {
                if (selecting && e instanceof AnswerProvider.AnswerAborted) {
                    // 모델이 이 후보를 내지 못했다. 형식 오류처럼 버리고 다음 후보를 받는다. 기존 흐름에서는 종전대로 검증 불가다.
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
            String baseBefore = previousAnswer;
            java.util.Map<String, Boolean> attemptPublic = null;
            String attemptBody = null;
            String copied = guided && extraction instanceof Body candidate
                    ? SelfCheckGuide.copiedCaseValues(task, candidate.body()) : null;
            if (extraction instanceof FormatError formatError) {
                outcomeName = "FORMAT_ERROR";
                detail = formatError.reason();
                failureFeedback = PromptFactory.formatErrorFeedback(formatError.reason());
                previousAnswer = response;
                attempts.add(attempt(number, source, outcomeName, detail, false, null, attemptDir));
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number, "응답 형식 오류: " + detail);
            } else if (copied != null) {
                // 공개 사례의 값을 본문에 그대로 적어 맞추려는 답안은 실행하지 않고 돌려보낸다.
                Body body = (Body) extraction;
                write(attemptDir.resolve("body.txt"), body.body() + "\n");
                attemptBody = body.body();
                previousAnswer = body.body();
                outcomeName = "CASE_HARDCODED";
                detail = "공개 사례의 값 " + copied + "을(를) 본문에 그대로 적었습니다.";
                failureFeedback = detail + "\n이 답안은 실행하지 않았습니다. 특정 입력을 알아보고 답을 돌려주는 코드는 허용되지 않습니다."
                        + "\n어떤 입력이 와도 요구사항대로 계산하도록 본문을 다시 쓰세요.";
                attempts.add(attempt(number, source, outcomeName, detail, body.unwrapped(), null, attemptDir));
                progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number, detail);
            } else {
                Body body = (Body) extraction;
                attemptBody = body.body();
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
                failureFeedback = guided ? PromptFactory.selfCheckFeedback(outcome, answerFile)
                        : selfCheck ? PromptFactory.selfCheckFeedback(outcome)
                        : PromptFactory.judgeFeedback(outcome);
                attemptPublic = SelfCheckGuide.publicResults(outcome.result());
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
                if (selecting && outcome.kind() == Kind.TESTS_FAILED && failedCount(outcome.result(), true) == 0) {
                    // 공개 사례를 모두 통과해 뽑힌 후보다. 비공개 사례에서 틀렸으므로 공식 판정은 실패이고 후보를 더 받지 않는다.
                    detail = number + "번째 후보가 공개 사례를 통과해 뽑혔지만 공식 판정의 비공개 사례 "
                            + failedCount(outcome.result(), false) + "개가 실패했습니다.";
                    status = Status.FAIL_AFTER_RETRY;
                    break;
                }
                if (selfCheck && repeated) {
                    // 같은 본문을 다시 받아도 멈추지 않는다. 같은 답이었다는 사실만 알리고 남은 횟수 안에서 다시 받는다.
                    failureFeedback = failureFeedback.strip() + "\n\n" + PromptFactory.REPEATED_BODY_NOTICE;
                }
            }

            caseFailuresShown = attemptPublic != null;
            if (guided) {
                // 고친 답안이 직전 출발점보다 나아졌는지 실행 결과로만 판단한다.
                int score = SelfCheckGuide.score(attemptPublic);
                if (baseScore == Integer.MIN_VALUE || score >= baseScore) {
                    if (basePublic != null && attemptPublic != null) {
                        failureFeedback = failureFeedback.strip() + "\n\n"
                                + SelfCheckGuide.progress(basePublic, attemptPublic);
                    }
                    basePublic = attemptPublic;
                    baseScore = score;
                    baseFeedback = failureFeedback;
                } else {
                    // 나빠진 수정은 버리고, 가장 나았던 답안과 그 실행 결과에서 다시 고치게 한다.
                    String reason = attemptPublic == null
                            ? "실행되지 못했습니다(" + outcomeName + ")."
                            : "맞은 공개 사례가 " + baseScore + "개에서 " + score + "개로 줄었습니다.";
                    failureFeedback = baseFeedback.strip() + "\n\n[버린 수정]\n직전에 보낸 수정은 위 답안보다 나빠져서 버렸습니다: "
                            + reason + (attemptBody == null ? "" : "\n버린 본문:\n" + attemptBody.strip())
                            + "\n같은 방식으로 고치지 말고, 위의 이전 답안에서 다시 고치세요.";
                    previousAnswer = baseBefore;
                    caseFailuresShown = basePublic != null;
                    progress.onProgress(runId, taskId, Phase.ATTEMPT_RESULT, number,
                            "고친 답안이 더 나빠져 버리고 이전 답안에서 다시 고치게 합니다. " + reason);
                }
            }

            if (number == maxAttempts) {
                status = Status.FAIL_AFTER_RETRY;
                if (selecting) {
                    detail = "후보 " + maxAttempts + "개 중 공개 사례를 모두 통과한 답이 없습니다. 마지막 후보: " + detail;
                }
            } else if (selecting) {
                // 실패 내용을 전달하지 않는다. 다음 후보도 첫 요청과 같은 글로 받는다.
                progress.onProgress(runId, taskId, Phase.FEEDBACK_SENT, number,
                        "이 후보는 버리고 같은 요청으로 다음 후보를 받습니다. 실패 내용은 전달하지 않습니다.");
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
                selfCheckMode == null ? null : selfCheckMode.name().toLowerCase(),
                effectiveMode(selfCheckMode, analysisCalls),
                List.copyOf(analysisCalls),
                reasonFirst,
                showExamples,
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

    /** 요청한 방식과 원인 분석 호출 기록으로 실제 실행된 방식을 정한다. */
    static String effectiveMode(SelfCheckMode requested, List<CodingRunResult.AnalysisCall> calls) {
        if (requested == null) {
            return null;
        }
        long delivered = calls.stream().filter(CodingRunResult.AnalysisCall::delivered).count();
        if (requested != SelfCheckMode.DIAGNOSE || calls.isEmpty() || delivered == calls.size()) {
            return requested.name().toLowerCase();
        }
        return delivered == 0 ? "guided" : "diagnose-partial";
    }
}
