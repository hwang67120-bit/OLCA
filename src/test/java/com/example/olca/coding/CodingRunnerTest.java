package com.example.olca.coding;

import com.example.olca.coding.core.AnswerProvider;
import com.example.olca.coding.core.CodingRunArchive;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunResult.Status;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.CodingTask;
import com.example.olca.coding.core.EvidenceFinder;
import com.example.olca.coding.core.EvidencePolicy;
import com.example.olca.coding.core.InjectedAnswerProvider;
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
    private static final Path TEST_EVIDENCE = PROJECT_ROOT.resolve("src/test/resources/coding-evidence");
    private static final Path REAL_TASKS = PROJECT_ROOT.resolve("coding-tasks");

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
    void putsOfficialEvidenceIntoThePromptAndRecordsIt() throws Exception {
        EvidenceFinder finder = new EvidenceFinder(TEST_EVIDENCE, (system, user) -> "for loop, total, numbers");
        RecordingProvider provider = new RecordingProvider(WRONG, CORRECT);
        CodingRunResult result = new CodingRunner(TEST_TASKS, runsRoot, new JudgeRunner(PROJECT_ROOT, "local", 120),
                "local", finder).run("java-sum", provider);

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.evidenceCount()).isEqualTo(1);
        assertThat(provider.userPrompts).hasSize(2).allSatisfy(prompt -> assertThat(prompt)
                .contains("[참고 근거]", "https://docs.example.test/for.html#enhanced", "total += item;", "문법만 확인됨")
                .doesNotContain("concat"));
        assertThat(Files.readString(runDir(result).resolve("evidence.json")))
                .contains("for loop, total, numbers", "t-loop");
    }

    @Test
    void evidenceShowingOperationsTheAnswerMayNotUseIsLeftOut() throws Exception {
        EvidencePolicy policy = EvidencePolicy.load(PROJECT_ROOT.resolve("scripts/coding"));
        assertThat(policy.disallowed("java", "int pos = Collections.binarySearch(list, key);\nif (pos < 0)\n   l.add(-pos-1, key);"))
                .containsExactly("binarySearch");
        assertThat(policy.disallowed("java", "int sum = list.stream().mapToInt(Integer::intValue).sum();"))
                .containsExactly("mapToInt");
        assertThat(policy.disallowed("java", "Files.readAllLines(path); new StringBuilder();"))
                .contains("readAllLines", "new StringBuilder", "Files");
        // 허용된 연산과, 결과를 보여 주려고 붙인 출력은 걸리지 않는다. 문자열과 주석 안의 이름도 따지지 않는다.
        assertThat(policy.disallowed("java", "List<Integer> part = new ArrayList<>(list.subList(1, 3)); // rotate(list)\n"
                + "Collections.sort(part, Collections.reverseOrder());\nSystem.out.println(\"binarySearch(\" + part);")).isEmpty();
        assertThat(policy.disallowed("python", ">>> from collections import Counter\n>>> Counter(words).most_common(3)\n[('a', 2)]"))
                .contains("import collections", "Counter", "most_common");
        assertThat(policy.disallowed("python", ">>> for i, v in enumerate(sorted(set(basket))):\n...     print(i, v)\n...\n0 apple\nTraceback (most recent call last):"))
                .isEmpty();

        // 점수로 뽑힌 예제가 허용되지 않은 연산을 보여 주면 빼고, 뺀 것과 이유를 기록한다.
        EvidenceFinder filtered = new EvidenceFinder(TEST_EVIDENCE, (system, user) -> "concat, strings, joined", policy);
        RecordingProvider provider = new RecordingProvider(CORRECT);
        CodingRunResult result = new CodingRunner(TEST_TASKS, runsRoot, new JudgeRunner(PROJECT_ROOT, "local", 120),
                "local", filtered).run("java-sum", provider);
        assertThat(result.evidenceCount()).isZero();
        assertThat(provider.userPrompts.get(0)).doesNotContain("[참고 근거]").doesNotContain("concat");
        assertThat(Files.readString(runDir(result).resolve("evidence.json")))
                .contains("\"skipped\"", "t-string", "concat", "허용되지 않은 연산");

        EvidenceFinder kept = new EvidenceFinder(TEST_EVIDENCE, (system, user) -> "for loop, total, numbers", policy);
        assertThat(kept.find(CodingTask.load(TEST_TASKS, "java-sum")).items())
                .extracting(EvidenceFinder.Evidence::id).contains("t-loop");
    }

    @Test
    void runsWithoutEvidenceWhenTheKeywordStepFailsOrNothingMatches() throws Exception {
        EvidenceFinder broken = new EvidenceFinder(TEST_EVIDENCE, (system, user) -> {
            throw new IllegalStateException("model down");
        });
        EvidenceFinder unrelated = new EvidenceFinder(TEST_EVIDENCE, (system, user) -> "socket, thread");

        for (EvidenceFinder finder : List.of(broken, unrelated)) {
            RecordingProvider provider = new RecordingProvider(CORRECT);
            CodingRunResult result = new CodingRunner(TEST_TASKS, runsRoot,
                    new JudgeRunner(PROJECT_ROOT, "local", 120), "local", finder).run("java-sum", provider);

            assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
            assertThat(result.evidenceCount()).isZero();
            assertThat(provider.userPrompts.get(0)).doesNotContain("[참고 근거]");
            assertThat(Files.readString(runDir(result).resolve("evidence.json"))).contains("\"note\"");
        }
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
    void secondVersionTaskFoldersMatchTheirDefinitions() throws Exception {
        Process check = new ProcessBuilder("python3", "scripts/coding/make-tasks.py", "--check",
                "--specs", "scripts/coding/task-specs-v2.json", "--out", "coding-tasks-v2")
                .directory(PROJECT_ROOT.toFile()).redirectErrorStream(true).start();
        String output = new String(check.getInputStream().readAllBytes());

        assertThat(check.waitFor()).as(output).isZero();
    }

    @Test
    void secondVersionHoldsEveryTaskAndOnlyAddsHoldoutCasesToTheChangedOnes() throws Exception {
        Path changedRoot = PROJECT_ROOT.resolve("coding-tasks-v2");
        List<String> grown = new ArrayList<>();
        try (var originals = Files.list(REAL_TASKS); var folders = Files.list(changedRoot)) {
            assertThat(folders.map(path -> path.getFileName().toString()).sorted().toList())
                    .isEqualTo(originals.map(path -> path.getFileName().toString()).sorted().toList());
        }
        try (var folders = Files.list(changedRoot)) {
            for (Path changed : folders.toList()) {
                Path original = REAL_TASKS.resolve(changed.getFileName());
                // 모델이 보는 것(요구사항, 선언, 템플릿)과 실행 도우미는 모든 과제에서 그대로다.
                try (var files = Files.list(original)) {
                    for (Path file : files.filter(path -> !path.getFileName().toString().equals("cases.tsv")).toList()) {
                        assertThat(Files.readString(changed.resolve(file.getFileName()))).as(file.toString())
                                .isEqualTo(Files.readString(file));
                    }
                }
                List<String> before = Files.readAllLines(original.resolve("cases.tsv"));
                List<String> after = Files.readAllLines(changed.resolve("cases.tsv"));
                assertThat(after.subList(0, before.size())).as(changed.toString()).isEqualTo(before);
                assertThat(after.subList(before.size(), after.size())).as(changed.toString())
                        .allSatisfy(row -> assertThat(row.split("\t")[1]).isEqualTo("holdout"));
                if (after.size() > before.size()) {
                    grown.add(changed.getFileName().toString());
                }
            }
        }
        assertThat(grown).containsExactlyInAnyOrder("java-is-palindrome", "python-is-palindrome");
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
    void selfCheckRunsTheAnswerBeforeSubmittingAndLetsTheModelFixWhatTheRunShows() throws Exception {
        CodingRunner checking = runner(TEST_TASKS, "local").withSelfCheck(3);
        String blocked = java("List<Integer> copy = new ArrayList<>(input);\ncopy.removeIf(value -> value == 0);\n"
                + "int total = 0;\nfor (int value : copy) {\n    total += value;\n}\nreturn total;");
        String doesNotCompile = java("int total = 0;\nfor (int value : input) {\n    total += value;\n}");

        // 허용되지 않은 연산, 컴파일 오류, 공개 사례 오답을 차례로 실행해 보고 고친 뒤에야 제출된다.
        RecordingProvider provider = new RecordingProvider(blocked, doesNotCompile, WRONG, CORRECT);
        CodingRunResult result = checking.run("java-sum", provider);
        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.selfCheckFixLimit()).isEqualTo(3);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("OPERATION_BLOCKED", "COMPILE_ERROR", "TESTS_FAILED", "PASSED");
        assertThat(provider.userPrompts.get(1)).contains("[제출 전에 이전 답안을 직접 실행해 본 결과]",
                "허용되지 않은 연산을 써서 실행하지 않았습니다", "removeIf");
        assertThat(provider.userPrompts.get(2)).contains("missing return statement");
        assertThat(provider.userPrompts.get(3)).contains("입력: [1, 2, 3]", "기대값: 6");
        // 고치는 동안 비공개 사례에 대해서는 개수도 알리지 않는다.
        assertThat(provider.userPrompts).allSatisfy(prompt ->
                assertThat(prompt).doesNotContain("공개되지 않은").doesNotContain("[-5, 5, 10]"));

        // 한 번에 맞으면 고치는 과정 없이 첫 시도 통과다.
        assertThat(checking.run("java-sum", new RecordingProvider(CORRECT)).status()).isEqualTo(Status.PASS_FIRST_TRY);
    }

    @Test
    void selfCheckDoesNotUseHiddenCasesAndStopsWhenItCannotHelp() throws Exception {
        CodingRunner checking = runner(TEST_TASKS, "local").withSelfCheck(3);

        // 공개 사례는 모두 맞고 비공개 사례만 틀리면 제출된 것으로 보고, 더 고치지 않고 실패로 끝낸다.
        String positivesOnly = java("int total = 0;\nfor (int value : input) {\n    if (value > 0) {\n        total += value;\n    }\n}\nreturn total;");
        RecordingProvider hidden = new RecordingProvider(positivesOnly, CORRECT);
        CodingRunResult publicOnly = checking.run("java-sum", hidden);
        assertThat(publicOnly.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(publicOnly.attempts()).hasSize(1);
        assertThat(publicOnly.attempts().get(0).hardcodingSuspected()).isTrue();
        assertThat(publicOnly.detail()).contains("비공개 사례 1개가 실패");
        assertThat(hidden.userPrompts).hasSize(1);

        // 같은 본문을 다시 보내도 멈추지 않는다. 같은 답이었다고 알리고 남은 횟수 안에서 다시 받는다.
        RecordingProvider again = new RecordingProvider(WRONG, WRONG, CORRECT);
        CodingRunResult repeated = checking.run("java-sum", again);
        assertThat(repeated.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(repeated.attempts()).hasSize(3);
        assertThat(repeated.attempts().get(1).repeatedPreviousAnswer()).isTrue();
        assertThat(again.userPrompts.get(1)).doesNotContain("[같은 본문]");
        assertThat(again.userPrompts.get(2)).contains("[같은 본문]", "글자까지 같아서").doesNotContain("[-5, 5, 10]");
        // 끝까지 같은 본문만 보내면 횟수를 다 쓰고 실패한다.
        CodingRunResult stuck = checking.run("java-sum", new RecordingProvider(WRONG, WRONG, WRONG, WRONG, CORRECT));
        assertThat(stuck.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(stuck.attempts()).hasSize(4);

        // 고칠 수 있는 횟수를 다 쓰면 실패다. 형식 오류도 한 번으로 센다.
        CodingRunResult exhausted = checking.run("java-sum", new RecordingProvider(WRONG, java("return 0;") + "\n" + java("return 3;"),
                java("return 1;"), java("return 2;"), CORRECT));
        assertThat(exhausted.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(exhausted.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("TESTS_FAILED", "FORMAT_ERROR", "TESTS_FAILED", "TESTS_FAILED");

        // 고정 선언 변경은 자체 검증에서도 즉시 중단이다.
        CodingRunResult declaration = checking.run("java-sum", new RecordingProvider(
                java("public static long sum(List<Integer> input) {\n    return 0;\n}"), CORRECT));
        assertThat(declaration.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(declaration.attempts()).hasSize(1);
    }

    @Test
    void guidedSelfCheckTellsWhetherAFixHelpedAndDropsFixesThatMadeItWorse() throws Exception {
        CodingRunner guided = runner(TEST_TASKS, "local").withSelfCheck(3, CodingRunner.SelfCheckMode.GUIDED);
        String worse = java("return input.get(0);");
        String copiesACase = java("if (input.equals(List.of(1, 2, 3))) {\n    return 6;\n}\nreturn 0;");

        // 1차는 공개 사례 하나를 맞힌다. 2차는 하나도 못 맞혀 버려지고, 3차는 사례 값을 그대로 적어 실행되지 않는다.
        RecordingProvider provider = new RecordingProvider(WRONG, worse, copiesACase, CORRECT);
        CodingRunResult result = guided.run("java-sum", provider);
        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.selfCheckMode()).isEqualTo("guided");
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("TESTS_FAILED", "TESTS_FAILED", "CASE_HARDCODED", "PASSED");
        // 버린 뒤의 요청은 가장 나았던 1차 답안에서 다시 출발하고, 무엇을 왜 버렸는지 알려 준다.
        assertThat(provider.userPrompts.get(2)).contains("[이전 답안]\nreturn input.size();", "[버린 수정]",
                "맞은 공개 사례가 1개에서 0개로 줄었습니다", "버린 본문:\nreturn input.get(0);");
        assertThat(provider.userPrompts.get(3)).contains("[이전 답안]\nreturn input.size();",
                "실행되지 못했습니다(CASE_HARDCODED)");
        assertThat(result.attempts().get(2).detail()).contains("[1, 2, 3]");
        assertThat(Files.exists(runDir(result).resolve("attempt-3/judge"))).isFalse();

        // 예외가 난 줄을 알려 주고, 고쳐서 나아지면 무엇이 새로 맞았는지 알려 준다.
        RecordingProvider improving = new RecordingProvider(java("int first = input.get(0);\nreturn first;"), WRONG, CORRECT);
        CodingRunResult improved = guided.run("java-sum", improving);
        assertThat(improved.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(improving.userPrompts.get(1)).contains("실행 중 예외: java.lang.IndexOutOfBoundsException",
                "예외가 난 줄: int first = input.get(0);").doesNotContain("[Solution.java:");
        assertThat(improving.userPrompts.get(2)).contains(
                "직전 답안과 비교: 맞은 공개 사례가 0개에서 1개가 됐습니다. 새로 맞은 사례: 빈 입력.");

        // 기존 흐름의 실패 내용은 위치 표시가 붙지 않은 전과 같은 문구다.
        RecordingProvider plain = new RecordingProvider(java("int first = input.get(0);\nreturn first;"), CORRECT);
        runner(TEST_TASKS, "local").run("java-sum", plain);
        assertThat(plain.userPrompts.get(1)).contains("실행 중 예외: java.lang.IndexOutOfBoundsException")
                .doesNotContain("Solution.java:").doesNotContain("예외가 난 줄");
    }

    @Test
    void diagnoseModeAsksForTheCauseBeforeAskingForAFix() throws Exception {
        CodingRunner diagnosing = runner(TEST_TASKS, "local").withSelfCheck(3, CodingRunner.SelfCheckMode.DIAGNOSE);
        RecordingProvider provider = new RecordingProvider(DOES_NOT_COMPILE, WRONG, CORRECT);
        CodingRunResult result = diagnosing.run("java-sum", provider);

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        // 컴파일 오류 뒤에는 따라가 볼 사례가 없어 묻지 않고, 사례가 틀린 뒤에만 원인을 묻는다.
        assertThat(provider.analysisPrompts).hasSize(1);
        assertThat(provider.analysisPrompts.get(0)).contains("코드를 고치지 마세요", "return input.size();",
                "입력: [1, 2, 3]").doesNotContain("[-5, 5, 10]").doesNotContain("공개되지 않은");
        assertThat(provider.userPrompts.get(1)).doesNotContain("원인 분석");
        assertThat(provider.userPrompts.get(2)).contains("[고치기 전에 직접 쓴 원인 분석]",
                "분석: 합이 아니라 목록의 크기를 반환하고 있습니다.");
        assertThat(Files.readString(runDir(result).resolve("attempt-3/analysis.txt"))).contains("목록의 크기");
        assertThat(result.selfCheckMode()).isEqualTo("diagnose");
        assertThat(result.effectiveSelfCheckMode()).isEqualTo("diagnose");
        assertThat(result.analysisCalls()).containsExactly(new CodingRunResult.AnalysisCall(3, true, null));
    }

    @Test
    void diagnoseModeRecordsWhenTheAnalysisCallFailsAndTheFixWentOutWithoutIt() throws Exception {
        CodingRunner diagnosing = runner(TEST_TASKS, "local").withSelfCheck(3, CodingRunner.SelfCheckMode.DIAGNOSE);
        RecordingProvider failing = new RecordingProvider(WRONG, CORRECT) {
            @Override
            public String analysis(AnswerRequest request) {
                throw new IllegalStateException("분석 서버 시간 초과");
            }
        };
        CodingRunResult result = diagnosing.run("java-sum", failing);

        // 요청한 방식은 그대로 남기고, 실제로는 분석 없이 고치게 했다는 것과 사유를 따로 남긴다.
        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.selfCheckMode()).isEqualTo("diagnose");
        assertThat(result.effectiveSelfCheckMode()).isEqualTo("guided");
        assertThat(result.analysisCalls()).hasSize(1);
        assertThat(result.analysisCalls().get(0).delivered()).isFalse();
        assertThat(result.analysisCalls().get(0).failure()).contains("분석 서버 시간 초과");
        assertThat(failing.userPrompts.get(1)).doesNotContain("원인 분석");
        assertThat(Files.readString(runDir(result).resolve("result.json")))
                .contains("\"effectiveSelfCheckMode\" : \"guided\"");

        RecordingProvider blank = new RecordingProvider(WRONG, CORRECT) {
            @Override
            public String analysis(AnswerRequest request) {
                return "  ";
            }
        };
        CodingRunResult empty = diagnosing.run("java-sum", blank);
        assertThat(empty.effectiveSelfCheckMode()).isEqualTo("guided");
        assertThat(empty.analysisCalls().get(0).failure()).isEqualTo("빈 응답");

        // 분석을 요청하지 않는 방식은 요청한 방식 그대로다.
        CodingRunResult guided = runner(TEST_TASKS, "local").withSelfCheck(3, CodingRunner.SelfCheckMode.GUIDED)
                .run("java-sum", new RecordingProvider(WRONG, CORRECT));
        assertThat(guided.effectiveSelfCheckMode()).isEqualTo("guided");
        assertThat(guided.analysisCalls()).isEmpty();
    }

    @Test
    void fixedStartSkipsTheFirstAnswerAndGivesBothModesTheSameFailedBodyAndFeedback() throws Exception {
        Path source = runsRoot.resolve("20260101T000000Z-java-sum-abc123");
        Files.createDirectories(source.resolve("attempt-1"));
        Files.writeString(source.resolve("attempt-1/body.txt"), "return input.size();\n");
        Files.writeString(source.resolve("feedback-1.txt"),
                "실행은 됐지만 일부 사례가 실패했습니다.\n- 공개 1\n  입력: [1, 2, 3]\n  기대값: 6\n  실제값: 3\n");
        CodingRunner.FixedStart start = CodingRunner.FixedStart.load(source);

        RecordingProvider guidedProvider = new RecordingProvider("쓰이지 않는 1차", CORRECT);
        CodingRunResult guided = runner(TEST_TASKS, "local")
                .withFixedStart(start, CodingRunner.SelfCheckMode.GUIDED).run("java-sum", guidedProvider);
        RecordingProvider diagnoseProvider = new RecordingProvider("쓰이지 않는 1차", WRONG);
        CodingRunResult diagnose = runner(TEST_TASKS, "local")
                .withFixedStart(start, CodingRunner.SelfCheckMode.DIAGNOSE).run("java-sum", diagnoseProvider);

        // 조건마다 수정 요청은 한 번이고, 그 결과로 끝난다. 수정은 2차 시도로 기록된다.
        assertThat(guided.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(guided.attempts()).hasSize(1);
        assertThat(guided.attempts().get(0).attempt()).isEqualTo(2);
        assertThat(guidedProvider.userPrompts).hasSize(1);
        assertThat(guidedProvider.analysisPrompts).isEmpty();
        assertThat(diagnose.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(diagnose.attempts()).hasSize(1);
        assertThat(diagnose.attempts().get(0).repeatedPreviousAnswer()).isTrue();
        assertThat(diagnoseProvider.userPrompts).hasSize(1);
        assertThat(diagnoseProvider.analysisPrompts).hasSize(1);

        // 두 수정 요청은 원인 분석을 덧붙인 부분만 다르다.
        String appended = "\n\n[고치기 전에 직접 쓴 원인 분석]\n분석: 합이 아니라 목록의 크기를 반환하고 있습니다.";
        assertThat(guidedProvider.userPrompts.get(0)).contains("return input.size();", "입력: [1, 2, 3]")
                .doesNotContain("원인 분석");
        assertThat(diagnoseProvider.userPrompts.get(0)).contains(appended);
        assertThat(diagnoseProvider.userPrompts.get(0).replace(appended, "")).isEqualTo(guidedProvider.userPrompts.get(0));
        assertThat(diagnoseProvider.analysisPrompts.get(0)).contains("return input.size();", "입력: [1, 2, 3]");

        // 어디서 가져왔는지와 해시가 두 실행에 똑같이 남는다.
        String guidedOrigin = Files.readString(runDir(guided).resolve("fixed-start.json"));
        assertThat(guidedOrigin).contains("20260101T000000Z-java-sum-abc123", start.bodySha256(), start.feedbackSha256());
        assertThat(Files.readString(runDir(diagnose).resolve("fixed-start.json")))
                .contains(start.bodySha256(), start.feedbackSha256());
        assertThat(start.bodySha256()).hasSize(64).isNotEqualTo(start.feedbackSha256());
        assertThat(Files.readString(runDir(diagnose).resolve("attempt-2/analysis.txt"))).contains("목록의 크기");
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
        // 판정과 실패 전달은 기존 흐름 그대로다.
        assertThat(thrice.selfCheckFixLimit()).isZero();
        assertThat(provider.userPrompts.get(3)).contains("[이전 답안의 실행 결과]").doesNotContain("제출 전에");

        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withRetries(0)).isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withSelfCheck(3).withRetries(3))
                .isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void reasoningFirstChangesOnlyTheRequestTextAndStillReadsOneCodeBlock() throws Exception {
        // 기존 요청: 설명을 금지한다.
        RecordingProvider plain = new RecordingProvider(CORRECT);
        CodingRunResult before = runner(TEST_TASKS, "local").run("java-sum", plain);
        assertThat(before.reasoningFirst()).isFalse();
        assertThat(plain.systemPrompts.get(0)).contains("그 밖의 설명은 쓰지 않습니다").doesNotContain("풀이를 말로 먼저");

        // 말로 먼저: 규칙 2와 마지막 확인 문장만 달라진다. 코드 블록 밖의 글은 답으로 읽지 않는다.
        String explained = "1. 합계를 0으로 둔다.\n2. 값을 차례로 더한다.\n3. 빈 입력이면 0이다.\n\n" + CORRECT;
        RecordingProvider reasoning = new RecordingProvider(explained);
        CodingRunResult first = runner(TEST_TASKS, "local").withReasoningFirst().run("java-sum", reasoning);
        assertThat(first.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(first.reasoningFirst()).isTrue();
        assertThat(reasoning.systemPrompts.get(0)).contains("풀이를 말로 먼저 씁니다", "코드 블록은 응답 전체에서 하나뿐")
                .doesNotContain("그 밖의 설명은 쓰지 않습니다");
        assertThat(reasoning.userPrompts.get(0)).contains("풀이를 말로 먼저 쓴 뒤");
        assertThat(reasoning.userPrompts.get(0).replace("풀이를 말로 먼저 쓴 뒤, 두 표시 줄 사이에 들어갈 코드만 담은 코드 블록 하나를 씁니다.",
                "답은 두 표시 줄 사이에 들어갈 코드만 담은 코드 블록 하나입니다.")).isEqualTo(plain.userPrompts.get(0));
        assertThat(Files.readString(runDir(first).resolve("attempt-1").resolve("body.txt"))).doesNotContain("합계를 0으로");

        // 설명 속에 코드 블록을 하나 더 쓰면 기존과 같은 형식 오류다. 재시도 요청에도 말로 먼저 쓰라는 문장이 남는다.
        RecordingProvider twoBlocks = new RecordingProvider("```java\nint total = 0;\n```\n설명\n" + CORRECT, explained);
        CodingRunResult retried = runner(TEST_TASKS, "local").withRetries(2).withReasoningFirst().run("java-sum", twoBlocks);
        assertThat(retried.attempts().get(0).outcome()).isEqualTo("FORMAT_ERROR");
        assertThat(retried.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(twoBlocks.userPrompts.get(1)).contains("풀이를 말로 먼저 쓴 뒤", "[이전 답안의 실행 결과]");

        // 후보 선택과 함께: 후보마다 같은 요청이고 규칙은 그대로다.
        RecordingProvider candidates = new RecordingProvider(WRONG, explained);
        CodingRunResult selected = runner(TEST_TASKS, "local").withCandidates(3).withReasoningFirst().run("java-sum", candidates);
        assertThat(selected.status()).isEqualTo(Status.PASS_SELECTED);
        assertThat(candidates.userPrompts.get(1)).isEqualTo(candidates.userPrompts.get(0));
        assertThat(candidates.systemPrompts.get(1)).contains("풀이를 말로 먼저 씁니다");

        // 자체 검증과는 함께 쓸 수 없다.
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withSelfCheck(2).withReasoningFirst())
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withReasoningFirst().withSelfCheck(2))
                .isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void publicExamplesAddOnlyTheExampleSectionAndNeverShowHiddenCases() throws Exception {
        RecordingProvider plain = new RecordingProvider(CORRECT);
        CodingRunResult before = runner(TEST_TASKS, "local").run("java-sum", plain);
        assertThat(before.publicExamplesShown()).isFalse();
        assertThat(plain.userPrompts.get(0)).doesNotContain("[예시]");

        // 예시 구간만 더해진다. 그 구간을 빼면 종전 요청과 한 글자도 다르지 않다.
        RecordingProvider shown = new RecordingProvider(CORRECT);
        CodingRunResult first = runner(TEST_TASKS, "local").withPublicExamples().run("java-sum", shown);
        assertThat(first.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(first.publicExamplesShown()).isTrue();
        String prompt = shown.userPrompts.get(0);
        assertThat(prompt).contains("[예시]", "- 빈 입력\n  입력: []\n  기대값: 0\n", "- 양수\n  입력: [1, 2, 3]\n  기대값: 6\n");
        int from = prompt.indexOf("[예시]");
        int to = prompt.indexOf("[고정된 선언]");
        assertThat(prompt.substring(0, from) + prompt.substring(to)).isEqualTo(plain.userPrompts.get(0));
        assertThat(shown.systemPrompts.get(0)).isEqualTo(plain.systemPrompts.get(0));

        // 비공개 사례는 이름도 입력도 기대값도 넣지 않는다.
        for (String line : Files.readAllLines(TEST_TASKS.resolve("java-sum").resolve("cases.tsv"))) {
            String[] parts = line.split("\t", -1);
            if (parts.length == 4 && !"public".equals(parts[1])) {
                assertThat(prompt).doesNotContain(parts[0]).doesNotContain("입력: " + parts[2] + "\n");
            }
        }

        // 입력에 값이 여러 개인 과제에서만 표기 설명 한 줄이 붙는다.
        CodingTask sum = CodingTask.load(TEST_TASKS, "java-sum");
        assertThat(prompt).doesNotContain("나눠 적었습니다");
        assertThat(PromptFactory.firstPrompt(sum, false, List.of(new PromptFactory.Example("둘", "[1, 2] | 0", "[1, 2]"))))
                .contains("\" | \"로 나눠 적었습니다", "  입력: [1, 2] | 0\n  기대값: [1, 2]\n");

        // 재시도 요청에도 예시가 남고, 후보 선택에서는 후보마다 같은 요청이다.
        RecordingProvider retrying = new RecordingProvider(WRONG, CORRECT);
        CodingRunResult retried = runner(TEST_TASKS, "local").withRetries(2).withPublicExamples().run("java-sum", retrying);
        assertThat(retried.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(retrying.userPrompts.get(1)).contains("[예시]", "[이전 답안의 실행 결과]");
        RecordingProvider candidates = new RecordingProvider(WRONG, CORRECT);
        CodingRunResult selected = runner(TEST_TASKS, "local").withCandidates(3).withPublicExamples().run("java-sum", candidates);
        assertThat(selected.status()).isEqualTo(Status.PASS_SELECTED);
        assertThat(candidates.userPrompts.get(1)).isEqualTo(candidates.userPrompts.get(0)).contains("[예시]");

        // 말로 먼저 쓰기와 함께 쓸 수 있고, 자체 검증과는 함께 쓸 수 없다.
        assertThat(runner(TEST_TASKS, "local").withPublicExamples().withReasoningFirst()
                .run("java-sum", new RecordingProvider(CORRECT)).publicExamplesShown()).isTrue();
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withSelfCheck(2).withPublicExamples())
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withPublicExamples().withSelfCheck(2))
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
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withSelfCheck(3).withCandidates(3))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withRetries(3).withCandidates(3))
                .isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void fixedStartNeedsTheSourceFilesAndAGuidedMode() throws Exception {
        Path empty = Files.createDirectories(runsRoot.resolve("no-source"));
        assertThatThrownBy(() -> CodingRunner.FixedStart.load(empty)).isInstanceOf(IllegalArgumentException.class);
        CodingRunner.FixedStart start = new CodingRunner.FixedStart("x", "return 0;", "피드백", "a", "b");
        assertThatThrownBy(() -> runner(TEST_TASKS, "local").withFixedStart(start, CodingRunner.SelfCheckMode.BASIC))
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
        private final List<String> analysisPrompts = new ArrayList<>();

        @Override
        public String analysis(AnswerRequest request) {
            analysisPrompts.add(request.userPrompt());
            return "분석: 합이 아니라 목록의 크기를 반환하고 있습니다.";
        }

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
