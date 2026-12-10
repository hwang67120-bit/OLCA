package com.example.olca.coding.core;

import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;
import java.util.stream.Stream;

/**
 * 답안 파일 하나를 판정 스크립트에 넘기고 결과를 분류한다. 통과 기준은 판정기(Judge)가 소유한다.
 */
public final class JudgeRunner {

    public enum Kind {
        PASSED, TESTS_FAILED, COMPILE_ERROR, TIMEOUT, CRASHED, ENVIRONMENT_ERROR, RULE_VIOLATION
    }

    public record JudgeOutcome(Kind kind, String detail, JsonNode result, int exitCode) {
    }

    private static final int MAX_DETAIL_LENGTH = 2000;
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();

    private final Path projectRoot;
    private final String runtime;
    private final long timeoutSeconds;
    private final String policyVersion;

    public JudgeRunner(Path projectRoot, String runtime, long timeoutSeconds) {
        this(projectRoot, runtime, timeoutSeconds, "1");
    }

    private JudgeRunner(Path projectRoot, String runtime, long timeoutSeconds, String policyVersion) {
        this.projectRoot = projectRoot.toAbsolutePath().normalize();
        this.runtime = runtime;
        this.timeoutSeconds = timeoutSeconds;
        this.policyVersion = policyVersion;
    }

    /**
     * 허용 연산 정책의 판을 바꾼 판정기. 1이 기본이고 2는 Python 답안의 raise(내장 예외)를 추가로 허용한다.
     * 주변 환경 변수와 관계없이 여기서 정한 값이 판정 스크립트로 넘어간다.
     */
    public JudgeRunner withPolicyVersion(String version) {
        if (!"1".equals(version) && !"2".equals(version)) {
            throw new IllegalArgumentException("정책 판은 1 또는 2여야 합니다: " + version);
        }
        return new JudgeRunner(projectRoot, runtime, timeoutSeconds, version);
    }

    public JudgeOutcome judge(CodingTask task, Path answerFile, Path outDir) {
        return judge(task, answerFile, outDir, null, stage -> {
        });
    }

    public JudgeOutcome judge(CodingTask task, Path answerFile, Path outDir, Consumer<String> stageListener) {
        return judge(task, answerFile, outDir, null, stageListener);
    }

    /**
     * stageListener에는 판정 스크립트가 들어간 단계 이름(image, prepare, run, compare)이 순서대로 전달된다.
     */
    public JudgeOutcome judge(CodingTask task, Path answerFile, Path outDir, Path imagePin, Consumer<String> stageListener) {
        Path script = projectRoot.resolve("scripts/coding/judge-attempt.sh");
        List<Path> scripts = List.of(
                script,
                projectRoot.resolve("scripts/coding/sandbox-" + task.language() + ".sh"),
                projectRoot.resolve("scripts/coding/judge-tool.py"),
                projectRoot.resolve("scripts/coding/run-isolated.sh"),
                projectRoot.resolve("scripts/coding/run-output.py"),
                projectRoot.resolve("scripts/coding").resolve(task.language().equals("java")
                        ? "AnswerPolicy.java" : "answer-policy.py"));

        int exitCode;
        Map<String, String> before;
        Map<String, String> after;
        try {
            Files.createDirectories(outDir);
            before = fingerprints(task.directory(), scripts, answerFile);

            ProcessBuilder builder = new ProcessBuilder(
                    "bash", script.toString(), task.directory().toString(), answerFile.toString(), outDir.toString())
                    .directory(projectRoot.toFile())
                    .redirectErrorStream(true)
                    .redirectOutput(outDir.resolve("judge-script.log").toFile());
            if (imagePin != null) {
                builder.command().add(imagePin.toString());
                builder.environment().put("JUDGE_RUN_IMAGE_TAG", runImageTag(imagePin));
            }
            builder.environment().put("JUDGE_RUNTIME", runtime);
            builder.environment().put("ANSWER_POLICY_VERSION", policyVersion);

            Process process = builder.start();
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(timeoutSeconds);
            int reportedStages = 0;
            while (!process.waitFor(200, TimeUnit.MILLISECONDS)) {
                reportedStages = reportStages(outDir, reportedStages, stageListener);
                if (System.nanoTime() > deadline) {
                    process.destroyForcibly();
                    return environmentError("판정 스크립트가 " + timeoutSeconds + "초 안에 끝나지 않았습니다.", -1);
                }
            }
            reportStages(outDir, reportedStages, stageListener);
            exitCode = process.exitValue();
            after = fingerprints(task.directory(), scripts, answerFile);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return environmentError("판정 실행이 중단되었습니다.", -1);
        } catch (Exception e) {
            return environmentError("판정 스크립트를 실행하지 못했습니다: " + e, -1);
        }

        if (!before.equals(after)) {
            return new JudgeOutcome(Kind.RULE_VIOLATION,
                    "실행 중에 판정 파일 또는 답안 파일이 바뀌었습니다: " + changedKeys(before, after), null, exitCode);
        }

        return switch (exitCode) {
            case 0 -> readResult(outDir, exitCode);
            case 20 -> new JudgeOutcome(Kind.COMPILE_ERROR, readLog(outDir.resolve("run/compile.log")), null, exitCode);
            case 30 -> new JudgeOutcome(Kind.TIMEOUT, "제한 시간 안에 테스트가 끝나지 않았습니다.", null, exitCode);
            case 40 -> new JudgeOutcome(Kind.CRASHED,
                    "한 사례도 실행 결과를 남기지 못하고 프로그램이 종료되었습니다.\n"
                            + readLog(outDir.resolve("run/run-stderr.log")),
                    null, exitCode);
            case 51 -> new JudgeOutcome(Kind.RULE_VIOLATION, readLog(outDir.resolve("run/policy.log")), null, exitCode);
            case 50 -> new JudgeOutcome(Kind.RULE_VIOLATION,
                    "답안 파일이 템플릿의 본문 구간 밖을 바꿨습니다.", null, exitCode);
            case 10 -> environmentError("템플릿과 실행 도우미를 컴파일하지 못했습니다.\n"
                    + readLog(outDir.resolve("run/preflight.log")), exitCode);
            default -> environmentError("격리 환경을 준비하지 못했습니다.\n"
                    + readLog(outDir.resolve("environment-error.log")), exitCode);
        };
    }

    /**
     * 판정 스크립트가 한 줄씩 덧붙이는 단계 이름 중 아직 알리지 않은 것을 순서대로 알린다.
     */
    private static int reportStages(Path outDir, int reported, Consumer<String> stageListener) {
        try {
            List<String> stages = Files.readAllLines(outDir.resolve("stage.txt"), StandardCharsets.UTF_8);
            for (int i = reported; i < stages.size(); i++) {
                if (!stages.get(i).isBlank()) {
                    stageListener.accept(stages.get(i).strip());
                }
            }
            return Math.max(reported, stages.size());
        } catch (IOException | RuntimeException ignored) {
            // 진행 표시용 파일이다. 읽지 못해도 판정에는 영향이 없다.
            return reported;
        }
    }

    private static String runImageTag(Path imagePin) {
        return "olca-judge-pin:" + java.util.UUID.nameUUIDFromBytes(
                imagePin.toAbsolutePath().normalize().toString().getBytes(StandardCharsets.UTF_8));
    }

    void releaseRunImage(Path pin) {
        if (!"docker".equals(runtime) || !Files.exists(pin)) {
            return;
        }
        Path log = pin.resolveSibling("image-release.log");
        try {
            Process cleanup = new ProcessBuilder("docker", "image", "rm", "--no-prune", runImageTag(pin))
                    .redirectErrorStream(true).redirectOutput(log.toFile()).start();
            if (!cleanup.waitFor(15, TimeUnit.SECONDS)) {
                cleanup.destroyForcibly();
            }
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
        } catch (IOException error) {
            System.getLogger(JudgeRunner.class.getName()).log(System.Logger.Level.WARNING,
                    "Could not release the pinned image tag for " + pin, error);
        }
    }

    private JudgeOutcome readResult(Path outDir, int exitCode) {
        JsonNode result;
        try {
            result = OBJECT_MAPPER.readTree(Files.readString(outDir.resolve("judge-result.json"), StandardCharsets.UTF_8));
        } catch (Exception e) {
            return environmentError("판정 결과 파일을 읽지 못했습니다: " + e, exitCode);
        }

        JsonNode allPassed = result.get("allPassed");
        if (allPassed == null || !allPassed.isBoolean() || !result.path("cases").isArray()) {
            return environmentError("판정 결과 형식이 올바르지 않습니다.", exitCode);
        }
        return allPassed.asBoolean()
                ? new JudgeOutcome(Kind.PASSED, "전체 테스트 통과", result, exitCode)
                : new JudgeOutcome(Kind.TESTS_FAILED, "기대값과 다른 사례가 있습니다.", result, exitCode);
    }

    private static JudgeOutcome environmentError(String detail, int exitCode) {
        return new JudgeOutcome(Kind.ENVIRONMENT_ERROR, detail.strip(), null, exitCode);
    }

    private static Map<String, String> fingerprints(Path taskDirectory, List<Path> scripts, Path answerFile)
            throws Exception {
        Map<String, String> fingerprints = new TreeMap<>();
        try (Stream<Path> files = Files.walk(taskDirectory)) {
            for (Path file : files.filter(Files::isRegularFile).toList()) {
                fingerprints.put("task/" + taskDirectory.relativize(file), sha256(file));
            }
        }
        for (Path script : scripts) {
            fingerprints.put("script/" + script.getFileName(), sha256(script));
        }
        fingerprints.put("answer", sha256(answerFile));
        return fingerprints;
    }

    private static String sha256(Path file) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (InputStream in = Files.newInputStream(file)) {
            digest.update(in.readAllBytes());
        }
        return HexFormat.of().formatHex(digest.digest());
    }

    private static List<String> changedKeys(Map<String, String> before, Map<String, String> after) {
        Map<String, String> all = new TreeMap<>(before);
        all.putAll(after);
        return all.keySet().stream()
                .filter(key -> !java.util.Objects.equals(before.get(key), after.get(key)))
                .toList();
    }

    private static String readLog(Path path) {
        try {
            String text = Files.readString(path, StandardCharsets.UTF_8).lines()
                    .filter(line -> !line.startsWith("Picked up "))
                    .reduce("", (a, b) -> a.isEmpty() ? b : a + "\n" + b);
            return text.length() <= MAX_DETAIL_LENGTH ? text : text.substring(0, MAX_DETAIL_LENGTH) + "\n...(생략)";
        } catch (IOException e) {
            return "(로그 없음)";
        }
    }
}
