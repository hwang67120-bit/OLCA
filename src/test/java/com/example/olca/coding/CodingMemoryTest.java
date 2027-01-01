package com.example.olca.coding;

import com.example.olca.coding.core.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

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
