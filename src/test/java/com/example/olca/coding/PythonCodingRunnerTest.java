package com.example.olca.coding;

import com.example.olca.coding.core.AnswerProvider;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunResult.Status;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.InjectedAnswerProvider;
import com.example.olca.coding.core.JudgeRunner;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * 파이썬 과제의 실행 흐름 테스트. 흐름 검증에는 테스트 전용 과제(python-sum)를 쓰고,
 * 실제 과제에는 틀린 답안만 넣는다.
 */
class PythonCodingRunnerTest {

    private static final Path PROJECT_ROOT = Path.of("").toAbsolutePath();
    private static final Path TEST_TASKS = PROJECT_ROOT.resolve("src/test/resources/coding-tasks");
    private static final Path REAL_TASKS = PROJECT_ROOT.resolve("coding-tasks");

    private static final String CORRECT = "```python\nresult = 0\nfor value in values:\n    result += value\nreturn result\n```";
    private static final String WRONG = "```python\nreturn len(values)\n```";

    @TempDir
    Path runsRoot;

    @Test
    void rejectsFileAccessBeforeAnyCaseIsRun() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum", "```python\nreturn open('unused')\n```");
        assertThat(result.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(result.attempts()).hasSize(1);
        assertThat(Files.exists(runDir(result).resolve("attempt-1/judge/run/raw.tsv"))).isFalse();
    }

    @Test
    void passesOnFirstTry() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum", CORRECT);

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(result.repairVerified()).isFalse();
        assertThat(result.attempts().get(0).toolchainVersion()).startsWith("Python 3");
    }

    @Test
    void keepsRelativeIndentationWhenTheWholeBodyIsIndented() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum",
                "```python\n        result = 0\n        for value in values:\n            result += value\n        return result\n```");

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(Files.readString(runDir(result).resolve("attempt-1/solution.py")))
                .contains("\n    for value in values:\n        result += value\n    return result\n");
    }

    @Test
    void acceptsBodyWrappedInTheExactDeclaration() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum",
                "```python\ndef total(values: list[int]) -> int:\n    return sum(values)\n```");

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(result.attempts().get(0).unwrappedFromDeclaration()).isTrue();
    }

    @Test
    void acceptsTheWholeFileEchoedBackWhenOnlyTheBodyDiffers() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum",
                "```python\ndef total(values: list[int]) -> int:\n    # OLCA_BODY_BEGIN\n    return sum(values)\n    # OLCA_BODY_END\n```");

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(result.attempts().get(0).unwrappedFromDeclaration()).isTrue();
    }

    @Test
    void deliversRuntimeErrorAndRejudgesTheFix() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum",
                "```python\nreturn values[0] + undefined_name\n```", CORRECT);

        assertThat(result.status()).isEqualTo(Status.PASS_AFTER_FIX);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("TESTS_FAILED", "PASSED");
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt")))
                .contains("실행 중 예외: IndexError", "실행 중 예외: NameError");
        assertThat(Files.readString(runDir(result).resolve("answer.diff"))).contains("+    return result");
    }

    @Test
    void deliversSyntaxErrorAndFailsAfterOneRetry() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum", "```python\nreturn sum(values\n```", WRONG);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(result.attempts()).extracting(CodingRunResult.Attempt::outcome)
                .containsExactly("COMPILE_ERROR", "TESTS_FAILED");
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt"))).contains("SyntaxError", "solution.py");
    }

    @Test
    void stopsWhenTheAnswerChangesTheDeclaration() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum",
                "```python\ndef total(numbers):\n    return sum(numbers)\n```", CORRECT);

        assertThat(result.status()).isEqualTo(Status.RULE_VIOLATION);
        assertThat(result.attempts()).hasSize(1);
    }

    @Test
    void codeAfterTheBodyCannotLeaveTheFunction() throws Exception {
        CodingRunResult result = run(TEST_TASKS, "python-sum",
                "```python\nreturn sum(values)\n\ndef helper():\n    return 1\n\nCONSTANT = 3\n```");

        assertThat(result.status()).isEqualTo(Status.PASS_FIRST_TRY);
        assertThat(Files.readString(runDir(result).resolve("attempt-1/solution.py")))
                .contains("\n    def helper():\n", "\n    CONSTANT = 3\n");
    }

    @Test
    void realTaskReturningABooleanIsJudged() throws Exception {
        String alwaysTrue = "```python\nreturn True\n```";
        CodingRunResult result = run(REAL_TASKS, "python-is-sorted", alwaysTrue, alwaysTrue);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains("입력: [2, 1]", "기대값: false", "실제값: true");
    }

    @Test
    void realTaskReportsWrongOrderWithInputExpectedAndActual() throws Exception {
        String sorted = "```python\nreturn sorted(set(values))\n```";
        CodingRunResult result = run(REAL_TASKS, "python-dedupe-first-occurrence", sorted, sorted);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        String feedback = Files.readString(runDir(result).resolve("feedback-1.txt"));
        assertThat(feedback).contains("입력: [3, 1, 2]", "기대값: [3, 1, 2]", "실제값: [1, 2, 3]");
        assertThat(feedback).doesNotContain("1000000");
        assertThat(Files.readString(runDir(result).resolve("attempt-1/prompt.txt")))
                .contains("```python").doesNotContain("[3, 1, 3, 2, 1]").doesNotContain("judge");
    }

    @Test
    void realTaskRejectsAnswersThatMutateTheInput() throws Exception {
        String mutating = "```python\nvalues.clear()\nreturn values\n```";
        CodingRunResult result = run(REAL_TASKS, "python-dedupe-first-occurrence", mutating, mutating);

        assertThat(result.status()).isEqualTo(Status.FAIL_AFTER_RETRY);
        assertThat(Files.readString(runDir(result).resolve("feedback-1.txt"))).contains("입력 목록이 호출 후에 바뀌었습니다");
    }

    private CodingRunResult run(Path tasksRoot, String taskId, String... responses) throws Exception {
        Map<Integer, String> byAttempt = new HashMap<>();
        for (int i = 0; i < responses.length; i++) {
            byAttempt.put(i + 1, responses[i]);
        }
        AnswerProvider none = new AnswerProvider() {
            @Override
            public String source(int attempt) {
                return SOURCE_OLCA;
            }

            @Override
            public String answer(AnswerRequest request) {
                throw new IllegalStateException("no answer prepared for attempt " + request.attempt());
            }
        };
        return new CodingRunner(tasksRoot, runsRoot, new JudgeRunner(PROJECT_ROOT, "local", 120), "local")
                .run(taskId, new InjectedAnswerProvider(byAttempt, none));
    }

    private Path runDir(CodingRunResult result) {
        return Path.of(result.runDirectory());
    }
}
