package com.example.olca.coding;

import com.example.olca.coding.core.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;
import java.util.TreeMap;
import tools.jackson.databind.ObjectMapper;

import static org.assertj.core.api.Assertions.*;

class CodingMemoryTest {
    @TempDir Path temp;

    private CodingMemory catalog(String rows) throws Exception {
        Path path = temp.resolve(CodingMemory.FILE);
        Files.createDirectories(path.getParent());
        Files.writeString(path, rows);
        return new CodingMemory(temp, null);
    }

    @Test void tokenAndLanguageAreNotSubstrings() throws Exception {
        var memory = catalog("s\tjava\tactive\tstream\tcollect\tsource\t주의\n");
        assertThat(memory.select("java", "collection").prefix()).isEmpty();
        assertThat(memory.select("python", "collect").prefix()).isEmpty();
        assertThat(memory.select("java", "COLLECT").prefix()).contains("주의");
    }

    @Test void threeWordCueMatchesAndLongerCuesAreRejected() throws Exception {
        var memory = new CodingMemory(Path.of("."), null);
        assertThat(memory.select("java", "서로 다른 값 중에서").trace().hits())
                .extracting(CodingMemory.Hit::id).containsExactly("java-distinct");
        assertThatThrownBy(() -> catalog("a\tany\tactive\ttopic\tone two three four\tsrc\t주의\n"))
                .hasMessageContaining("1~3단어");
    }

    @Test void budgetTopicAndRetirement() throws Exception {
        var memory = catalog("a\tany\tactive\tfirst\t목록\tsrc\t첫째\n"
                + "b\tany\tactive\tfirst\t목록\tsrc\t같은주제\n"
                + "c\tany\tretired\tother\t빈 목록\tsrc\t철회\n"
                + "d\tjava\tactive\tsecond\t빈 목록\tsrc\t둘째\n"
                + "e\tany\tactive\tthird\t목록\tsrc\t셋째\n");
        var selected = memory.select("java", "빈 목록이면");
        assertThat(selected.trace().hits()).extracting(CodingMemory.Hit::id).containsExactly("d", "a");
        assertThat(selected.prefix()).doesNotContain("같은주제", "철회", "셋째");
        assertThat(selected.trace().characters()).isLessThanOrEqualTo(240);
    }

    private static List<String> ids(CodingMemory memory, String language, String requirement) {
        return memory.select(language, requirement).trace().hits().stream().map(CodingMemory.Hit::id).toList();
    }

    @Test void frequencyIsDifferentFromCardinalityOrCountingMatches() throws Exception {
        var memory = new CodingMemory(Path.of("."), null);
        assertThat(ids(memory, "java", "서로 다른 값의 개수. 여러 번 나와도 한 번만 센다."))
                .containsExactly("java-distinct");
        assertThat(ids(memory, "java", "처음 등장한 원소만 남겨 순서를 유지한다."))
                .contains("java-distinct").doesNotContain("java-count");
        for (String language : List.of("java", "python")) {
            assertThat(ids(memory, language, "기준보다 큰 원소의 개수. 나온 횟수만큼 센다."))
                    .containsExactly("bounds");
            assertThat(ids(memory, language, "각 값의 등장 횟수를 기록한다."))
                    .containsExactly(language + "-count");
            assertThat(ids(memory, language, "전체 길이의 절반보다 많이 나온 값을 찾는다."))
                    .containsExactlyInAnyOrder("bounds", language + "-count");
            assertThat(ids(memory, language, "원소 개수가 홀수이면 마지막 항목을 남긴다.")).isEmpty();
        }
    }

    @Test void inputGuaranteesAndEmptyReturnValuesAreNotInstructionsToReadAnElement() throws Exception {
        var memory = new CodingMemory(Path.of("."), null);
        assertThat(ids(memory, "java", "각 원소는 0 이상이다. 결과가 없으면 빈 배열을 반환한다.")).isEmpty();
        assertThat(ids(memory, "python", "두 위치를 반환한다. 쌍이 없으면 빈 목록을 반환한다."))
                .contains("positions").doesNotContain("empty-range");
        assertThat(ids(memory, "java", "빈 목록이면 0을 반환한다. 누적 합을 구한다.")).isEmpty();
        assertThat(ids(memory, "python", "빈 배열이면 중단한다. 아니면 길이로 나눈 나머지를 쓴다."))
                .contains("empty-range");
        assertThat(ids(memory, "java", "입력은 0 이상인 정수만 주어진다.")).isEmpty();
        assertThat(ids(memory, "java", "0 이상인 정수만 선택한다.")).containsExactly("bounds");
        assertThat(ids(memory, "java", "서로 다른 값이 3개 이상 들어 있다."))
                .doesNotContain("bounds");
    }

    @Test void weakMatchesCannotDisplaceDirectConstraints() throws Exception {
        var memory = new CodingMemory(Path.of("."), null);
        var selection = memory.select("python", "이웃한 원소가 앞의 값보다 작은지 순서대로 본다. 없으면 빈 목록을 반환한다.");
        assertThat(selection.trace().hits()).extracting(CodingMemory.Hit::id)
                .containsExactlyInAnyOrder("python-pairs", "bounds");
        assertThat(selection.trace().decisions()).extracting(CodingMemory.Decision::outcome)
                .contains("selected", "filtered", "limit");
        assertThat(selection.trace().decisions()).extracting(CodingMemory.Decision::signal)
                .contains("EMPTY_OUTPUT", "COMPARE");
        assertThat(selection.trace().characters()).isLessThanOrEqualTo(240);
    }

    @Test void cuesDoNotJoinAcrossSentences() throws Exception {
        var memory = catalog("t\tany\tactive\tgeneral\talpha beta\tref\t문구\n");
        assertThat(ids(memory, "python", "alpha. beta")).isEmpty();
        assertThat(ids(memory, "python", "Alpha beta")).containsExactly("t");
    }

    @Test void reviewPublicRequirementsWithoutRunningAnswers() throws Exception {
        var memory = new CodingMemory(Path.of("."), null);
        var report = new TreeMap<String, CodingMemory.Trace>();
        try (var directories = Files.list(Path.of("coding-tasks-v2"))) {
            for (Path task : directories.filter(Files::isDirectory).sorted().toList()) {
                var properties = new Properties();
                try (var reader = Files.newBufferedReader(task.resolve("task.properties"))) {
                    properties.load(reader);
                }
                String language = properties.getProperty("language");
                assertThat(language).isIn("java", "python");
                String requirement = Files.readString(task.resolve("task.md")).strip();
                var selected = memory.select(language, requirement);
                var trace = selected.trace();
                assertThat(trace.hits()).hasSizeLessThanOrEqualTo(2);
                assertThat(trace.hits()).extracting(CodingMemory.Hit::topic).doesNotHaveDuplicates();
                assertThat(trace.characters()).isEqualTo(selected.prefix().length()).isLessThanOrEqualTo(240);
                assertThat(trace.decisions().stream().filter(d -> d.outcome().equals("selected"))
                        .map(CodingMemory.Decision::id).toList())
                        .isEqualTo(trace.hits().stream().map(CodingMemory.Hit::id).toList());
                report.put(task.getFileName().toString(), trace);
            }
        }
        assertThat(report).isNotEmpty();
        Path output = Path.of("build/reports/coding-memory/retrieval.json");
        Files.createDirectories(output.getParent());
        Files.writeString(output, new ObjectMapper().writerWithDefaultPrettyPrinter().writeValueAsString(report));
    }

    @Test void rejectedBeforeUse() throws Exception {
        String row = "a\tjava\tactive\ttopic\t단어\tsrc\t근거\n";
        assertThatThrownBy(() -> catalog(row + row)).isInstanceOf(IllegalArgumentException.class);
        catalog(row);
        assertThatThrownBy(() -> new CodingMemory(temp, "wrong")).hasMessageContaining("SHA-256");
    }

    @Test void distributionCatalogUsesPolicyAndAvoidsUnrelatedTopics() throws Exception {
        var memory = new CodingMemory(Path.of("."), null);
        var java = memory.select("java", "왼쪽으로 k칸 돌린 새 목록. 빈 목록이면");
        assertThat(java.trace().hits()).extracting(CodingMemory.Hit::id)
                .containsExactly("java-rotate", "empty-range");
        assertThat(memory.select("python", "연달아").prefix()).contains("외부 모듈");
        assertThat(memory.select("python", "문장을 출력한다").prefix()).isEmpty();
    }

    @Test void samePromptForCandidatesAndNoCaseFilesRequired() throws Exception {
        Path taskDir = Files.createDirectory(temp.resolve("dummy"));
        Files.writeString(taskDir.resolve("task.properties"),
                "language=java\nanswerFile=Solution.java\nmethodName=demo\nsignature=demo()\n");
        Files.writeString(taskDir.resolve("task.md"), "목록을 확인한다.");
        Files.writeString(taskDir.resolve("Solution.java"), "OLCA_BODY_BEGIN\nOLCA_BODY_END");
        var memory = catalog("a\tjava\tactive\tfirst\t목록\tsrc\t순서 확인\n");
        var runner = new CodingRunner(temp, temp.resolve("runs"), new JudgeRunner(temp, "local", 5), "local")
                .withCandidates(3);
        List<String> prompts = new ArrayList<>();
        var stub = new AnswerProvider() {
            public String source(int attempt) { return SOURCE_INJECTED; }
            public String answer(AnswerRequest request) throws AnswerAborted {
                prompts.add(request.userPrompt());
                throw new AnswerAborted("fixture");
            }
        };
        var off = runner.run("dummy", stub);
        String original = PromptFactory.firstPrompt(CodingTask.load(temp, "dummy"));
        assertThat(prompts).hasSize(3).containsOnly(original);
        assertThat(Path.of(off.runDirectory(), "memory.json")).doesNotExist();
        prompts.clear();
        var on = runner.run("dummy", stub, RunProgressListener.NONE, memory);
        assertThat(prompts).hasSize(3).containsOnly(prompts.getFirst());
        assertThat(prompts.getFirst()).contains("순서 확인").endsWith(original);
        assertThat(Files.readString(Path.of(on.runDirectory(), "memory.json")))
                .contains("sha256", "lookupNanos", "src").doesNotContain("순서 확인", "목록을 확인한다.");
    }
}
