package com.example.olca.coding.core;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import static com.example.olca.coding.core.MemoryDecisionEngine.Action.*;
import static com.example.olca.coding.core.RequestContext.Trigger.*;
import static org.assertj.core.api.Assertions.*;

class MemoryDecisionEngineTest {
    @TempDir Path root;

    private CodingMemory catalog() throws Exception {
        Files.createDirectories(root.resolve("memory"));
        Files.writeString(root.resolve(CodingMemory.FILE), "# request-mode=DECIDE\n"
                + Files.readString(Path.of("memory/coding-constraints.tsv")).stripTrailing() + "\n"
                + Files.readString(Path.of("memory/format-experience.tsv")));
        return new CodingMemory(root, null);
    }

    private CodingTask task(String lang, String text) {
        String signature = lang.equals("java") ? "public static int f(List<Integer> input)"
                : "def f(values: list[int]) -> int:";
        return new CodingTask("test", root, lang, "", "f", signature, text, "");
    }

    @Test void ambiguousOrderCanUseNoMemory() throws Exception {
        var selected = catalog().select(task("python", "순서를 확인한다."));
        assertThat(selected.prefix()).isEmpty();
        assertThat(selected.review().rulings()).singleElement().extracting(MemoryDecisionEngine.Ruling::action)
                .isEqualTo(DEFER);
    }

    @Test void repeatedPositionsOverrideDistinctAdvice() throws Exception {
        var s = catalog().select(task("java", "두 위치를 찾는다. 중복 제거 후 서로 다른 값을 확인한다."));
        assertThat(s.trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("positions");
        assertThat(s.review().rulings()).anyMatch(d -> d.id().equals("java-distinct") && d.action() == EXCLUDE);
    }

    @Test void formatIsTriggeredOnlyByAnObservedFailure() throws Exception {
        var policy = catalog();
        var t = task("python", "format body-only 이웃한 값");
        assertThat(policy.select(t).trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("python-pairs");
        assertThat(policy.select(t, FORMAT).trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("body-only");
        assertThat(policy.select(t, COMPILE).prefix()).isEmpty();
    }

    @Test void generalAdviceIsNotRepeatedAfterPublicFailure() throws Exception {
        var policy = catalog();
        var t = task("python", "남은 값의 순서는 유지한다.");
        assertThat(policy.select(t).trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("python-order");
        assertThat(policy.select(t, PUBLIC_FAILURE).prefix()).isEmpty();
    }

    @Test void rejectUnknownAndWrongLanguageEvenWithHighScores() {
        var f = RequirementAnalyzer.analyze("python", "def f(x) -> int:", "가장 많이 나온 값");
        for (String id : new String[]{"java-count","external"}) {
            var result = MemoryDecisionEngine.assess(id, id.equals("external") ? "python" : "java",
                    "count", MemoryRelevance.Signal.FREQUENCY, f, FIRST);
            assertThat(result.action()).isEqualTo(EXCLUDE);
        }
    }

    @Test void doNotInferFromAnExampleOrAProhibition() throws Exception {
        var policy = catalog();
        assertThat(policy.select(task("java", "예시: 왼쪽으로 k칸 돌린 목록")).prefix()).isEmpty();
        assertThat(policy.select(task("java", "회전을 하지 않는다.")).prefix()).isEmpty();
    }

    @Test void lengthBudgetAccountsForDeclaration() throws Exception {
        var policy = catalog();
        var t = new CodingTask("fixture",root,"java","","f",
                "public static int f(int " + "x".repeat(175) + ")", "가장 많이 나온 값", "");
        var s = policy.select(t);
        assertThat(s.prefix()).isEmpty();
        assertThat(s.review().rulings()).anyMatch(r -> r.action()==DEFER && r.reason().equals("budget"));
        assertThat(RequestContext.prepare(policy.mode(), t, s, FIRST).prefix()).hasSizeLessThanOrEqualTo(240);
    }

    @Test void noDuplicateInformation() throws Exception {
        var policy = catalog();
        var s = policy.select(task("java", "서로 다른 두 위치에서 값이 같더라도 위치가 다르면 쓸 수 있다."));
        assertThat(s.trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("positions");
        assertThat(s.review().rulings()).anyMatch(d -> d.id().equals("java-order")
                && d.action()==EXCLUDE && d.reason().equals("redundant"));
    }

    @Test void negativeCuesAreNotSentAsInstructions() throws Exception {
        var policy = catalog();
        var t = task("java", "빈도와 무관하게 중복을 제거하지 않는다.");
        var result = policy.select(t);
        assertThat(result.prefix()).isEmpty();
        assertThat(result.review().rulings()).isNotEmpty().noneMatch(d -> d.action()==USE);
        var separate = policy.select(task("java", "빈도와 무관하게 서로 다른 값의 수를 반환한다."));
        assertThat(separate.trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("java-distinct");
    }

    @Test void runnerWritesActualDecisionsWithoutModelOrJudge() throws Exception {
        var policy = catalog();
        var dir = Files.createDirectory(root.resolve("fixture"));
        Files.writeString(dir.resolve("task.properties"),
                "language=java\nanswerFile=frame.txt\nmethodName=f\nsignature=public static int f(int x)\n");
        Files.writeString(dir.resolve("task.md"), "가장 많이 나온 값을 반환한다.");
        Files.writeString(dir.resolve("frame.txt"), "OLCA_BODY_BEGIN\nOLCA_BODY_END");
        var runner = new CodingRunner(root, root.resolve("runs"), new JudgeRunner(root,"local",1),"local")
                .withCandidates(3);
        var prompts = new ArrayList<String>();
        var fake = new AnswerProvider() {
            public String source(int n) { return SOURCE_INJECTED; }
            public String answer(AnswerRequest r) throws AnswerAborted {
                prompts.add(r.userPrompt());
                throw new AnswerAborted("fixture");
            }
        };
        var result = runner.run("fixture", fake, RunProgressListener.NONE, policy);
        assertThat(prompts).hasSize(3).allMatch(p -> p.contains("Map") && !p.contains("FREQUENCY"));
        for (int i = 1; i <= 3; i++) {
            var file = Path.of(result.runDirectory(), "attempt-" + i, "memory-decision.json");
            assertThat(Files.readString(file)).contains("java-count","USE","FREQUENCY");
        }
    }
}
