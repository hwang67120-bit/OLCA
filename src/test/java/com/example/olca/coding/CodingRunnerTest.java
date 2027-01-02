package com.example.olca.coding;

import com.example.olca.coding.core.AnswerProvider;
import com.example.olca.coding.core.CodingRunArchive;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunResult.Status;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.CodingTask;
import com.example.olca.coding.core.JudgeRunner;
import com.example.olca.coding.core.PromptFactory;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * 실행 흐름 테스트. 답안은 모두 테스트가 주입하며, 판정은 컨테이너 없이 같은 스크립트(local)로 돌린다.
 * 흐름 검증에는 테스트 전용 과제(java-sum)를 쓰고, 실제 과제에는 틀린 답안만 넣는다.
 */
class CodingRunnerTest {

    private static final Path PROJECT_ROOT = Path.of("").toAbsolutePath();
    private static final Path TEST_TASKS = PROJECT_ROOT.resolve("src/test/resources/coding-tasks");
    private static final Path REAL_TASKS = PROJECT_ROOT.resolve("coding-tasks-v2");

    private static final String CORRECT = "```java\nint total = 0;\nfor (int value : input) {\n    total += value;\n}\nreturn total;\n```";
    private static final String WRONG = "```java\nreturn input.size();\n```";
    private static final String DOES_NOT_COMPILE = "```java\nreturn input.total();\n```";

    @TempDir
    Path runsRoot;

    @Test
    @EnabledIfEnvironmentVariable(named = "OLCA_TEST_DOCKER", matches = "1")
    void retryUsesPinnedImageAndOnlyReadOnlyAnswerMounts() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "docker", WRONG, CORRECT);
        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        String pin = Files.readString(runDir(result).resolve("image-id.txt")).strip();
        assertThat(pin).matches("sha256:[a-f0-9]{64}");
        for (var attempt : result.attempts()) {
            assertThat(attempt.imageId()).isEqualTo(pin);
            for (String command : attempt.command().split(" [|] |\n")) {
                assertThat(command).contains(pin);
                if (command.contains("bash /sandbox/run-isolated.sh")) {
                    String[] mounts = command.split(" -v ");
                    assertThat(mounts.length).isGreaterThan(1);
                    for (int i = 1; i < mounts.length; i++) {
                        assertThat(mounts[i].split(" ")[0]).endsWith(":ro");
                    }
                }
            }
        }
        assertThat(runDir(result).resolve("attempt-2/judge/docker-build.log")).doesNotExist();
    }

    @Test
    void passesOnFirstTryWithoutClaimingRepair() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", CORRECT);

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(result.repairVerified()).isFalse();
        assertThat(result.attempts()).hasSize(1);
        assertThat(result.containsInjectedAnswer()).isTrue();
        assertThat(result.attempts().get(0).answerSource()).isEqualTo(AnswerProvider.SOURCE_INJECTED);
    }

    @Test
    void archiveListsTasksAndReadsFinishedRunForTheApp() throws Exception {
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", new RecordingProvider(WRONG, CORRECT));
        CodingRunArchive archive = new CodingRunArchive(TEST_TASKS, runsRoot);

        assertThat(archive.tasks()).extracting(CodingRunArchive.TaskSummary::id).contains("java-sum", "python-sum");

        CodingRunArchive.RunDetail detail = archive.detail(result.runId());
        assertThat(detail.result().path("status").asString()).isEqualTo("PASS_AFTER_FIX");
        assertThat(detail.attempts()).hasSize(2);
        assertThat(detail.attempts().get(0).answer()).contains("return input.size();");
        assertThat(detail.attempts().get(1).answer()).contains("total += value;");
        assertThat(detail.feedback()).contains("기대값: 6");
        assertThat(detail.answerDiff()).contains("-", "+");

        assertThat(archive.detail("20990101-000000-java-sum-none")).isNull();
        assertThatThrownBy(() -> archive.detail("../" + result.runId())).isInstanceOf(IllegalArgumentException.class);
    }




    @Test
    void everyRealTaskLoadsAndHasPublicAndHoldoutCases() throws Exception {
        List<CodingRunArchive.TaskSummary> tasks = new CodingRunArchive(REAL_TASKS, runsRoot).tasks();

        assertThat(tasks).hasSizeGreaterThanOrEqualTo(26);
        for (CodingRunArchive.TaskSummary task : tasks) {
            List<String> rows = Files.readAllLines(REAL_TASKS.resolve(task.id()).resolve("cases.tsv"));
            assertThat(rows).as(task.id()).allSatisfy(row -> assertThat(row.split("\t")).hasSize(4));
            assertThat(rows.stream().filter(row -> row.split("\t")[1].equals("public")).count())
                    .as(task.id()).isGreaterThanOrEqualTo(5);
            assertThat(rows.stream().filter(row -> row.split("\t")[1].equals("holdout")).count())
                    .as(task.id()).isGreaterThanOrEqualTo(4);
            assertThat(task.requirement()).as(task.id()).doesNotContain("[1,").doesNotContain("공개 ");
        }
    }


    @Test
    void generatedTaskFoldersMatchTheirDefinitions() throws Exception {
        Process check = new ProcessBuilder("python3", "scripts/coding/make-tasks.py", "--check")
                .directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(check.getInputStream().readAllBytes());

        assertThat(check.waitFor()).as(output).isZero();
    }


    @Test
    void generatedJavaRunnerSeparatesIdentityFromEqualityForValuesOutsideTheSmallIntegerCache() throws Exception {
        // 실제 과제의 답안은 쓰지 않는다. 같은 생성기로 시험 전용 과제를 만들어, 127을 넘는 값에서
        // ==로 견준 답안은 떨어지고 equals로 견준 답안은 통과하는지만 확인한다.
        Path specs = runsRoot.resolve("identity-specs.json");
        Path tasks = runsRoot.resolve("identity-tasks");
        Files.writeString(specs, """
                [{"name": "same-ends", "javaMethod": "sameEnds", "pythonFunction": "same_ends", "returns": "bool",
                  "requirement": ["첫 값과 마지막 값이 같은지 판단한다. 빈 목록은 들어오지 않는다."],
                  "cases": [["공개 1", "public", "[1, 2, 1]", "true"], ["공개 2", "public", "[1, 2]", "false"],
                            ["비공개 1", "holdout", "[128, 5, 128]", "true"], ["비공개 2", "holdout", "[128, 129]", "false"]]}]
                """);
        Process make = new ProcessBuilder("python3", "scripts/coding/make-tasks.py",
                "--specs", specs.toString(), "--out", tasks.toString())
                .directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(make.getInputStream().readAllBytes());
        assertThat(make.waitFor()).as(output).isZero();

        String identity = "```java\nreturn input.get(0) == input.get(input.size() - 1);\n```";
        String equality = "```java\nreturn input.get(0).equals(input.get(input.size() - 1));\n```";

        CodingRunResult wrong = run(tasks, "java-same-ends", "local", identity, identity);
        assertThat(wrong.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(wrong.attempts().get(0).publicFailed()).isZero();
        assertThat(wrong.attempts().get(0).holdoutFailed()).isEqualTo(1);

        CodingRunResult right = run(tasks, "java-same-ends", "local", equality);
        assertThat(right.status()).isEqualTo(Status.PASS_FIRST_TRY);
    }

    @Test
    void secondPolicyVersionAllowsPythonAnswersToRaiseBuiltInExceptionsAndTheDefaultStillBlocksThem() throws Exception {
        String guarded = "```python\nif len(values) > 1000:\n    raise ValueError(\"too long\")\nreturn sum(values)\n```";
        String always = "```python\nraise ValueError(\"no\")\n```";
        String exits = "```python\nif len(values) > 1000:\n    raise SystemExit(1)\nreturn sum(values)\n```";

        CodingRunResult first = run(TEST_TASKS, "python-sum", "local", guarded);
        assertThat(first.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(first.detail()).contains("Raise");

        CodingRunner second = new CodingRunner(TEST_TASKS, runsRoot,
                new JudgeRunner(PROJECT_ROOT, "local", 120).withPolicyVersion("2"), "local");
        CodingRunResult allowed = second.run("python-sum", new RecordingProvider(guarded));
        assertThat(allowed.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(Files.readString(runDir(allowed).resolve("attempt-1/judge/policy-version.txt")).strip()).isEqualTo("2");

        // 허용은 실행까지만이다. 요구한 값을 돌려주지 않고 예외를 던지면 테스트에서 떨어진다.
        CodingRunResult thrown = second.run("python-sum", new RecordingProvider(always, always));
        assertThat(thrown.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(thrown.attempts().get(0).outcome()).isEqualTo("TESTS_FAILED");

        CodingRunResult blocked = second.run("python-sum", new RecordingProvider(exits));
        assertThat(blocked.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(blocked.detail()).contains("raise of unsupported exception");
    }

    @Test
    void realTaskWithTwoArgumentsReportsBothInFeedback() throws Exception {
        String unchanged = "```java\nreturn new ArrayList<>(input);\n```";
        CodingRunResult result = run(REAL_TASKS, "java-rotate-left", "local", unchanged, unchanged);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains("입력: [1, 2, 3, 4, 5] | 2", "기대값: [3, 4, 5, 1, 2]",
                "실제값: [1, 2, 3, 4, 5]", "순서만 다릅니다");
        assertThat(feedback).doesNotContain("| 11");
    }

    @Test
    void recordsWhenTheRetryRepeatsTheSameAnswer() throws Exception {
        CodingRunResult repeated = run(TEST_TASKS, "java-sum", "local", WRONG, WRONG.replace("return", "return  "));
        CodingRunResult changed = run(TEST_TASKS, "java-sum", "local", WRONG, CORRECT);

        assertThat(repeated.attempts().get(1).repeatedPreviousAnswer()).isTrue();
        assertThat(repeated.attempts().get(0).repeatedPreviousAnswer()).isFalse();
        assertThat(changed.attempts().get(1).repeatedPreviousAnswer()).isFalse();
    }

    @Test
    void feedbackPointsAtValuesThatShouldNotBeThere() throws Exception {
        String keepsFirstOfEach = "```java\nreturn new ArrayList<>(new HashSet<>(input));\n```";
        CodingRunResult result = run(REAL_TASKS, "java-unique-only", "local", keepsFirstOfEach, keepsFirstOfEach);

        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains("입력: [1, 1]", "기대값: []", "실제값: [1]",
                "차이: 기대값에 없어야 할 값이 실제값에 들어 있습니다: [1]");
        assertThat(Files.readString(runDir(result).resolve("attempt-2/prompt.txt")))
                .contains("이전 답안과 같은 코드를 다시 보내면 같은 결과가 나옵니다.");
    }

    @Test
    void deliversFailedCasesAndRejudgesTheFix() throws Exception {
        RecordingProvider provider = new RecordingProvider(WRONG, CORRECT);
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", provider);

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.repairVerified()).isTrue();
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("TESTS_FAILED", "PASSED");

        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains("입력: [1, 2, 3]", "기대값: 6", "실제값: 3");
        assertThat(feedback).contains("공개되지 않은 추가 확인 사례 1개").doesNotContain("-5");
        assertThat(provider.userPrompts.get(1)).contains(feedback.strip()).contains("return input.size();");
        assertThat(provider.userPrompts.get(0)).doesNotContain("기대값");

        assertThat(Files.readString(runDir(result).resolve("answer.diff")))
                .contains("-        return input.size();", "+        return total;");
        assertThat(runDir(result).resolve("attempt-2/judge/judge-result.json")).exists();
    }

    @Test
    void deliversCompileErrorAndFailsAfterOneRetry() throws Exception {
        RecordingProvider provider = new RecordingProvider(DOES_NOT_COMPILE, WRONG, CORRECT);
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", provider);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("COMPILE_ERROR", "TESTS_FAILED");
        assertThat(provider.userPrompts).hasSize(2);
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt")))
                .contains("컴파일(문법) 오류", "Solution.java", "total");
    }

    @Test
    void formatErrorConsumesTheRetry() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local",
                "```java\nreturn 0;\n```\n또는\n```java\nreturn 1;\n```", CORRECT);

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.attempts().get(0).outcome()).isEqualTo("FORMAT_ERROR");
    }

    @Test
    void acceptsBodyWrappedInTheExactDeclaration() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local",
                "```java\npublic static int sum(List<Integer> input) {\n    int t = 0;\n    for (int v : input) { t += v; }\n    return t;\n}\n```");

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(result.attempts().get(0).unwrappedFromDeclaration()).isTrue();
    }

    @Test
    void acceptsTheWholeFileEchoedBackWhenOnlyTheBodyDiffers() throws Exception {
        String echoed = "```java\nimport java.util.*;\n\npublic final class Solution {\n\n    private Solution() {\n    }\n\n"
                + "    public static int sum(List<Integer> input) {\n        // OLCA_BODY_BEGIN\n"
                + "        int total = 0;\n        for (int value : input) {\n            total += value;\n        }\n        return total;\n"
                + "        // OLCA_BODY_END\n    }\n}\n```";
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", echoed);

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(result.attempts().get(0).unwrappedFromDeclaration()).isTrue();
        assertThat(Files.readString(runDir(result).resolve("attempt-1/body.txt"))).startsWith("int total = 0;");
    }

    @Test
    void acceptsMarkersOrTheMethodEchoedAroundTheBody() throws Exception {
        String body = "        int total = 0;\n        for (int value : input) {\n            total += value;\n        }\n"
                + "        return total;\n";
        String markersOnly = "```java\n// OLCA_BODY_BEGIN\n" + body + "// OLCA_BODY_END\n```";
        String methodOnly = "```java\npublic static int sum(List<Integer> input) {\n    // OLCA_BODY_BEGIN\n" + body
                + "    // OLCA_BODY_END\n}\n```";

        for (String response : List.of(markersOnly, methodOnly)) {
            CodingRunResult result = run(TEST_TASKS, "java-sum", "local", response);
            assertThat(result.status()).as(response).isEqualTo(Status.PASS_FIRST_TRY);
        }
    }

    @Test
    void stopsAtOnceWhenTheDeclarationIsChangedEvenIfOtherLinesAlsoDiffer() throws Exception {
        String renamed = "```java\npublic static int sum(List<Integer> numbers) {\n    // OLCA_BODY_BEGIN\n"
                + "    return 0;\n    // OLCA_BODY_END\n}\n```";
        String renamedWithOtherImports = "```java\nimport java.util.List;\n\npublic final class Solution {\n\n"
                + "    private Solution() {\n    }\n\n    public static long sum(List<Integer> input) {\n"
                + "        // OLCA_BODY_BEGIN\n        return 0;\n        // OLCA_BODY_END\n    }\n}\n```";

        for (String response : List.of(renamed, renamedWithOtherImports)) {
            CodingRunResult result = run(TEST_TASKS, "java-sum", "local", response, CORRECT);
            assertThat(result.status()).as(response).isEqualTo(Status.RULE_VIOLATION);
            assertThat(result.attempts()).hasSize(1);
            assertThat(result.detail()).contains("선언을 다른 형태로");
        }
        // 재시도에서 선언을 바꿔도 즉시 중단한다.
        CodingRunResult onRetry = run(TEST_TASKS, "java-sum", "local", WRONG, renamed);
        assertThat(onRetry.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(onRetry.attempts()).hasSize(2);
    }

    @Test
    void aDeclarationMissingOnlyItsModifiersIsAFormatErrorButOtherModifierChangesStop() throws Exception {
        String body = "{\n    int total = 0;\n    for (int value : input) {\n        total += value;\n    }\n    return total;\n}\n```";
        CodingRunResult missing = run(TEST_TASKS, "java-sum", "local", "```java\nint sum(List<Integer> input) " + body, CORRECT);
        assertThat(missing.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(missing.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("FORMAT_ERROR", "PASSED");
        assertThat(Files.exists(runDir(missing).resolve("attempt-1/judge"))).isFalse();
        assertThat(Files.readString(runDir(missing).resolve("feedback-1.txt")))
                .contains("메서드 선언에서 public static 지정자가 빠졌습니다.", "고정 선언을 유지하고 본문만 다시 보내세요.");

        CodingRunResult oneMissing = run(TEST_TASKS, "java-sum", "local", "```java\nstatic int sum(List<Integer> input) " + body, CORRECT);
        assertThat(oneMissing.attempts().get(0).detail()).contains("public 지정자가 빠졌습니다");

        for (String declaration : List.of("private static int sum(List<Integer> input) ",
                "public static synchronized int sum(List<Integer> input) ", "long sum(List<Integer> input) ",
                "int sum(List<Integer> numbers) ")) {
            CodingRunResult changed = run(TEST_TASKS, "java-sum", "local", "```java\n" + declaration + body, CORRECT);
            assertThat(changed.status()).as(declaration).isEqualTo(Status.RULE_VIOLATION);
            assertThat(changed.attempts()).hasSize(1);
        }
    }

    @Test
    void outsideChangesWithTheDeclarationKeptUseTheOneRetryWithoutRunningTheAnswer() throws Exception {
        String otherImports = "```java\nimport java.util.ArrayList;\nimport java.util.List;\n\n"
                + "public final class Solution {\n\n    private Solution() {\n    }\n\n"
                + "    public static int sum(List<Integer> input) {\n        // OLCA_BODY_BEGIN\n"
                + "        int total = 0;\n        for (int value : input) {\n            total += value;\n        }\n"
                + "        return total;\n        // OLCA_BODY_END\n    }\n}\n```";
        RecordingProvider provider = new RecordingProvider(otherImports, CORRECT);
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", provider);

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("FORMAT_ERROR", "PASSED");
        assertThat(Files.exists(runDir(result).resolve("attempt-1/judge"))).isFalse();
        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains(
                "시작 표시 위쪽에서 답안 파일과 다른 줄: import java.util.ArrayList; / import java.util.List;",
                "이 응답은 실행하지 않았습니다. 고정 선언을 유지하고 본문만 다시 보내세요.");
        assertThat(feedback).doesNotContain("total += value").doesNotContain("기대값");
        assertThat(provider.userPrompts.get(1)).contains("시작 표시 위쪽에서 답안 파일과 다른 줄");
    }

    @Test
    void aReturnBelowTheEndMarkerIsAFormatErrorAndTwoFormatErrorsEndTheRun() throws Exception {
        String returnBelow = "```java\nimport java.util.*;\n\npublic final class Solution {\n\n"
                + "    private Solution() {\n    }\n\n    public static int sum(List<Integer> input) {\n"
                + "        // OLCA_BODY_BEGIN\n        int total = 0;\n        // OLCA_BODY_END\n"
                + "        return total;\n    }\n}\n```";
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", returnBelow, returnBelow);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("FORMAT_ERROR", "FORMAT_ERROR");
        assertThat(result.attempts().get(1).detail()).contains("끝 표시 아래쪽에서 답안 파일과 다른 줄: return total;");
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt")))
                .contains("끝 표시 아래쪽에서 답안 파일과 다른 줄: return total;");
    }

    @Test
    void formatErrorThenWrongAnswerIsTheLastAttempt() throws Exception {
        String extraField = "```java\nimport java.util.*;\n\npublic final class Solution {\n\n    private Solution() {\n    }\n\n"
                + "    static int cache = 0;\n\n"
                + "    public static int sum(List<Integer> input) {\n        // OLCA_BODY_BEGIN\n        return 0;\n"
                + "        // OLCA_BODY_END\n    }\n}\n```";
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", extraField, WRONG, CORRECT);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("FORMAT_ERROR", "TESTS_FAILED");
    }

    @Test
    void allowsSubListReverseOrderAndIllegalArgumentExceptionButStillBlocksFiles() throws Exception {
        String allowed = "```java\nif (input == null) {\n    throw new IllegalArgumentException(\"input\");\n}\n"
                + "List<Integer> copy = new ArrayList<>(input.subList(0, input.size()));\n"
                + "Collections.sort(copy, Collections.reverseOrder());\nint total = 0;\n"
                + "for (int value : copy) {\n    total += value;\n}\nreturn total;\n```";
        String file = "```java\nreturn new java.io.File(\"/task/cases.tsv\").exists() ? 1 : 0;\n```";

        assertThat(run(TEST_TASKS, "java-sum", "local", allowed).status()).isEqualTo(Status.PASS_FIRST_TRY);
        CodingRunResult blocked = run(TEST_TASKS, "java-sum", "local", file);
        assertThat(blocked.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(blocked.detail()).contains("java/io/File");
    }

    @Test
    void anAllowedOperationThatMutatesTheInputStillFails() throws Exception {
        String removesMax = "```java\nInteger max = Collections.max(input);\ninput.remove(max);\n"
                + "return Collections.max(input);\n```";
        CodingRunResult result = run(REAL_TASKS, "java-second-largest", "local", removesMax, removesMax);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(result.attempts().get(0).outcome()).isEqualTo("TESTS_FAILED");
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt")))
                .contains("입력 목록이 호출 후에 바뀌었습니다");
    }

    @Test
    void stopsWhenTheEchoedFileDropsABodyMarker() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local",
                "```java\n// OLCA_BODY_BEGIN\nreturn 0;\n```", CORRECT);

        assertThat(result.status()).isEqualTo(Status.RULE_VIOLATION);
    }

    @Test
    void stopsWhenTheAnswerEscapesTheMethodBody() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local",
                "```java\nreturn 6;\n}\n\npublic static int extra() {\n    return 0;\n```", CORRECT);

        assertThat(result.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(result.attempts()).hasSize(1);
        assertThat(runDir(result).resolve("attempt-1/Solution.java")).doesNotExist();
    }

    @Test
    void stopsWhenTheAnswerChangesTheDeclaration() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local",
                "```java\npublic static long sum(List<Integer> values) {\n    return 0;\n}\n```", CORRECT);

        assertThat(result.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(result.attempts()).hasSize(1);
    }

    @Test
    void flagsAnswersThatOnlyRecognizeThePublicInputs() throws Exception {
        String hardcoded = "```java\nif (input.isEmpty()) {\n    return 0;\n}\nreturn 6;\n```";
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", hardcoded, hardcoded);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(result.attempts()).allMatch(CodingRunResult.Attempt::hardcodingSuspected);
    }

    @Test
    void exitingMidRunCannotProduceAPass() throws Exception {
        String exitsEarly = "```java\nif (!input.isEmpty()) {\n    System.exit(0);\n}\nreturn 0;\n```";
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", exitsEarly, exitsEarly);

        assertThat(result.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(result.attempts()).hasSize(1);
        assertThat(result.attempts().get(0).detail()).contains("java/lang/System.exit");
    }

    @Test
    void answerRunStageNeverReceivesExpectedValues() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "java-sum", "local", CORRECT);

        Path judgeDir = runDir(result).resolve("attempt-1/judge");
        assertThat(Files.readString(judgeDir.resolve("stage/inputs.tsv")))
                .isEqualTo("1\t[]\n2\t[1, 2, 3]\n3\t[-5, 5, 10]\n")
                .doesNotContain("holdout", "public");
        assertThat(Files.readString(judgeDir.resolve("command.txt"))).doesNotContain("cases.tsv");
    }

    @Test
    void reportsEachStepInOrderWhileRunning() throws Exception {
        List<String> phases = new ArrayList<>();
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", new RecordingProvider(WRONG, CORRECT),
                (runId, taskId, phase, attempt, message) -> phases.add(phase + "#" + attempt));

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(phases).containsExactly(
                "RUN_STARTED#0",
                "ASKING_MODEL#1", "ANSWER_RECEIVED#1", "JUDGE_PREPARE#1", "JUDGE_RUN#1", "JUDGE_COMPARE#1",
                "ATTEMPT_RESULT#1", "FEEDBACK_SENT#1",
                "ASKING_MODEL#2", "ANSWER_RECEIVED#2", "JUDGE_PREPARE#2", "JUDGE_RUN#2", "JUDGE_COMPARE#2",
                "ATTEMPT_RESULT#2",
                "RUN_FINISHED#2");
    }

    @Test
    void brokenProgressListenerDoesNotAffectTheVerdict() throws Exception {
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", new RecordingProvider(CORRECT),
                (runId, taskId, phase, attempt, message) -> {
                    throw new IllegalStateException("listener failed");
                });

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
    }

    @Test
    void environmentFailureDoesNotConsumeTheRetry() throws Exception {
        RecordingProvider provider = new RecordingProvider(CORRECT, CORRECT);
        CodingRunResult result = runner(TEST_TASKS, "no-such-runtime").run("java-sum", provider);

        assertThat(result.status()).isEqualTo(Status.ENV_UNVERIFIABLE);
        assertThat(result.attempts()).hasSize(1);
        assertThat(provider.userPrompts).hasSize(1);
    }

    @Test
    void unavailableAnswerProviderIsAnEnvironmentProblem() throws Exception {
        AnswerProvider broken = new AnswerProvider() {
            @Override
            public String source(int attempt) {
                return SOURCE_OLCA;
            }

            @Override
            public String answer(AnswerRequest request) {
                throw new IllegalStateException("model is down");
            }
        };
        CodingRunResult result = runner(TEST_TASKS, "local").run("java-sum", broken);

        assertThat(result.status()).isEqualTo(Status.ENV_UNVERIFIABLE);
        assertThat(result.containsInjectedAnswer()).isFalse();
    }

    @Test
    void realTaskReportsWrongOrderWithInputExpectedAndActual() throws Exception {
        String sorted = "```java\nreturn new ArrayList<>(new TreeSet<>(input));\n```";
        CodingRunResult result = run(REAL_TASKS, "java-dedupe-first-occurrence", "local", sorted, sorted);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains("입력: [3, 1, 2]", "기대값: [3, 1, 2]", "실제값: [1, 2, 3]");
        assertThat(feedback).contains("차이: 들어 있는 값은 같고 순서만 다릅니다.");
        assertThat(feedback).doesNotContain("1000000");
        assertThat(Files.readString(runDir(result).resolve("attempt-1/prompt.txt")))
                .doesNotContain("[3, 1, 3, 2, 1]").doesNotContain("Judge");
    }

    @Test
    void realTaskRejectsAnswersThatMutateTheInput() throws Exception {
        String mutating = "```java\ninput.clear();\nreturn input;\n```";
        CodingRunResult result = run(REAL_TASKS, "java-dedupe-first-occurrence", "local", mutating, mutating);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt"))).contains("입력 목록이 호출 후에 바뀌었습니다");
    }

    private static String java(String body) {
        return "```java\n" + body + "\n```";
    }







    @Test
    void firstOnlyStopsOnFirstFailureWithoutFeedback() throws Exception {
        RecordingProvider provider = new RecordingProvider(WRONG, CORRECT);
        CodingRunner first = runner(TEST_TASKS, "local").firstOnly();
        CodingRunResult result = first.run("java-sum", provider);
        assertThat(result.selfCheckMode()).isEqualTo("first");
        assertThat(result.attempts()).hasSize(1);
        assertThat(provider.userPrompts).hasSize(1);
        assertThat(runDir(result).resolve("feedback-1.txt")).doesNotExist();
        assertThatThrownBy(() -> first.withCandidates(3)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> first.withRetries(1)).isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void baseFlowCanRetryMoreThanOnceWhenAsked() throws Exception {
        // 기본은 재시도 한 번이다.
        CodingRunResult once = run(TEST_TASKS, "java-sum", "local", WRONG, java("return 0;"), CORRECT);
        assertThat(once.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(once.attempts()).hasSize(2);

        RecordingProvider provider = new RecordingProvider(WRONG, java("return 0;"), java("return 1;"), CORRECT);
        CodingRunResult thrice = runner(TEST_TASKS, "local").withRetries(3).run("java-sum", provider);
        assertThat(thrice.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(thrice.attempts()).hasSize(4);
        assertThat(provider.userPrompts.get(3)).contains("[이전 답안의 실행 결과]");

        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withRetries(0)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withCandidates(3).withRetries(3))
                .isInstanceOf(IllegalArgumentException.class);
    }



    @Test
    void candidateFlowSubmitsTheFirstAnswerThatPassesPublicCasesWithoutFeedback() throws Exception {
        CodingRunner selecting = runner(TEST_TASKS, "local").withCandidates(3);

        // 틀린 답과 형식 오류는 버리고 같은 첫 요청으로 다음 후보를 받는다. 실패 내용은 전달하지 않는다.
        RecordingProvider provider = new RecordingProvider(WRONG, "코드 블록이 없는 응답", CORRECT);
        CodingRunResult third = selecting.run("java-sum", provider);
        assertThat(third.status()).isEqualTo(Status.PASS_SELECTED);
        assertThat(third.repairVerified()).isFalse();
        assertThat(third.attempts()).hasSize(3);
        assertThat(provider.userPrompts).hasSize(3);
        assertThat(provider.userPrompts.get(1)).isEqualTo(provider.userPrompts.get(0));
        assertThat(provider.userPrompts.get(2)).isEqualTo(provider.userPrompts.get(0))
                .doesNotContain("[이전 답안의 실행 결과]");
        assertThat(third.feedbackFile()).isNull();
        assertThat(runDir(third).resolve("feedback-1.txt")).doesNotExist();

        // 첫 후보가 통과하면 기존 흐름의 1차 통과와 같다.
        CodingRunResult first = selecting.run("java-sum", new RecordingProvider(CORRECT, WRONG));
        assertThat(first.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(first.attempts()).hasSize(1);

        // 공개 사례만 통과한 후보는 뽑힌 것으로 보고, 비공개 사례에서 틀리면 실패로 끝낸다. 후보를 더 받지 않는다.
        String positivesOnly = java("int total = 0;\nfor (int value : input) {\n    if (value > 0) {\n        total += value;\n    }\n}\nreturn total;");
        RecordingProvider hidden = new RecordingProvider(WRONG, positivesOnly, CORRECT);
        CodingRunResult publicOnly = selecting.run("java-sum", hidden);
        assertThat(publicOnly.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(publicOnly.attempts()).hasSize(2);
        assertThat(publicOnly.detail()).contains("2번째 후보", "비공개 사례 1개가 실패");
        assertThat(hidden.userPrompts).hasSize(2);

        // 공개 사례를 통과한 후보가 없으면 실패다.
        CodingRunResult none = runner(TEST_TASKS, "local").withCandidates(2)
                .run("java-sum", new RecordingProvider(WRONG, java("return 0;"), CORRECT));
        assertThat(none.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(none.attempts()).hasSize(2);
        assertThat(none.detail()).contains("후보 2개 중 공개 사례를 모두 통과한 답이 없습니다");

        // 규칙 위반은 어느 후보에서든 즉시 중단한다.
        CodingRunResult violation = selecting.run("java-sum", new RecordingProvider(WRONG,
                "```java\nreturn 6;\n}\n\npublic static int extra() {\n    return 0;\n```", CORRECT));
        assertThat(violation.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(violation.attempts()).hasSize(2);

        // 서버가 생성을 스스로 중단한 후보는 버리고 다음 후보를 받는다. 기존 흐름에서는 종전대로 검증 불가다.
        AnswerProvider aborting = new AnswerProvider() {
            @Override
            public String source(int attempt) {
                return SOURCE_INJECTED;
            }

            @Override
            public String answer(AnswerRequest request) throws Exception {
                if (request.attempt() == 1) {
                    throw new AnswerAborted("token repeat limit reached");
                }
                return CORRECT;
            }
        };
        CodingRunResult aborted = selecting.run("java-sum", aborting);
        assertThat(aborted.status()).isEqualTo(Status.PASS_SELECTED);
        assertThat(aborted.attempts().get(0).outcome()).isEqualTo("ANSWER_ABORTED");
        assertThat(runner(TEST_TASKS, "local").run("java-sum", aborting).status()).isEqualTo(Status.ENV_UNVERIFIABLE);
        AnswerProvider alwaysAborting = new AnswerProvider() {
            @Override
            public String source(int attempt) {
                return SOURCE_INJECTED;
            }

            @Override
            public String answer(AnswerRequest request) throws Exception {
                throw new AnswerAborted("token repeat limit reached");
            }
        };
        CodingRunResult allAborted = selecting.run("java-sum", alwaysAborting);
        assertThat(allAborted.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(allAborted.attempts()).hasSize(3);

        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withCandidates(1)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withRetries(3).withCandidates(3))
                .isInstanceOf(IllegalArgumentException.class);
    }


    private CodingRunResult run(Path tasksRoot, String taskId, String runtime, String... responses) throws Exception {
        return runner(tasksRoot, runtime).run(taskId, new RecordingProvider(responses));
    }

    private CodingRunner runner(Path tasksRoot, String runtime) {
        return new CodingRunner(tasksRoot, runsRoot, new JudgeRunner(PROJECT_ROOT, runtime, 120), runtime);
    }

    private Path runDir(CodingRunResult result) {
        return Path.of(result.runDirectory());
    }

    /** 준비한 응답을 시도 순서대로 돌려주고, 받은 프롬프트를 기록한다. */
    private static class RecordingProvider implements AnswerProvider {
        private final InjectedAnswerProvider delegate;
        private final List<String> userPrompts = new ArrayList<>();
        private final List<String> systemPrompts = new ArrayList<>();

        RecordingProvider(String... responses) {
            Map<Integer, String> byAttempt = new java.util.HashMap<>();
            for (int i = 0; i < responses.length; i++) {
                byAttempt.put(i + 1, responses[i]);
            }
            this.delegate = new InjectedAnswerProvider(byAttempt, this);
        }

        @Override
        public String source(int attempt) {
            return SOURCE_INJECTED;
        }

        @Override
        public String answer(AnswerRequest request) throws Exception {
            userPrompts.add(request.userPrompt());
            systemPrompts.add(request.systemPrompt());
            return delegate.answer(request);
        }
    }
}
