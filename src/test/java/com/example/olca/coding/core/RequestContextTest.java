package com.example.olca.coding.core;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class RequestContextTest {
    @TempDir Path tmp;

    private CodingMemory withMode(String name) throws Exception {
        Files.createDirectories(tmp.resolve("memory"));
        Files.writeString(tmp.resolve(CodingMemory.FILE), "# request-mode=" + name + "\n"
                + Files.readString(Path.of("memory/coding-constraints.tsv")) + "\n"
                + Files.readString(Path.of("memory/format-experience.tsv")));
        return new CodingMemory(tmp, null);
    }

    @Test void unknownModeFailsClosed() {
        assertThatThrownBy(() -> withMode("OTHER")).isInstanceOf(IllegalArgumentException.class);
    }

    @Test void unrecognizedInputIsNotGuessed() {
        var t = new CodingTask("test", tmp, "python", "", "", "unknown", "입력 목록을 변경해도 된다.", "");
        assertThat(RequestContext.fields(t)).isEmpty();
    }

    @Test void explicitFieldsComeFromPublicText() {
        var t = new CodingTask("test", tmp, "java", "", "", "public static int read(int x)",
                "- 목록은 비어 있지 않다.\n- 입력 목록은 변경하지 않는다.", "");
        assertThat(RequestContext.fields(t)).containsExactly("입력 int x","반환형 int","입력 변경 금지","빈 입력 없음");
    }

    @Test void triggersOnlyChangeReselection() throws Exception {
        String text = "왼쪽으로 돌린 목록을 반환한다. 빈 목록이면 빈 목록을 반환한다. 순서를 유지한다.";
        var fixed = withMode("STRUCTURED");
        var dynamic = withMode("RESELECT");
        assertThat(fixed.select("java",text, RequestContext.Trigger.FORMAT).trace().hits()).hasSize(2);
        assertThat(dynamic.select("java",text, RequestContext.Trigger.FORMAT).trace().hits()).isEmpty();
        assertThat(dynamic.select("java",text, RequestContext.Trigger.COMPILE).trace().hits())
                .extracting(CodingMemory.Hit::id).containsExactly("java-rotate","java-order");
        assertThat(dynamic.select("java","순서를 유지한다.", RequestContext.Trigger.PUBLIC_FAILURE)
                .trace().hits()).isEmpty();
    }

    @Test void formattingReminderHasIndependentRuleEvidence() {
        for (String language : List.of("java","python")) {
            String frame = "OLCA_BODY_BEGIN\nOLCA_BODY_END";
            var sample = new CodingTask("fixture", tmp, language, "", "fixture", "fixture()", "", frame);
            assertThat(PromptFactory.firstPrompt(sample)).contains("두 표시 줄", "코드 블록 하나");
            assertThat(AnswerExtractor.extract("unrelated\nOLCA_BODY_BEGIN\nplaceholder\nOLCA_BODY_END", sample))
                    .isInstanceOf(AnswerExtractor.FormatError.class);
            assertThat(AnswerExtractor.extract("placeholder", sample)).isInstanceOf(AnswerExtractor.Body.class);
            assertThat(PromptFactory.systemPrompt(sample)).contains(language.equals("java") ? "클래스 선언" : "들여쓰기");
        }
    }

    @Test void failureLookupCannotBeTriggeredByTaskText() throws Exception {
        var direct = withMode("EXPERIENCE");
        var related = withMode("RELATIONS");
        for (String lang : List.of("java","python")) {
            for (var trigger : RequestContext.Trigger.values()) {
                var plain = direct.select(lang, "format body-only", trigger).trace().hits();
                var linked = related.select(lang, "format body-only", trigger).trace().hits();
                if (trigger == RequestContext.Trigger.FORMAT) {
                    assertThat(plain).extracting(CodingMemory.Hit::id).containsExactly("body-only");
                    assertThat(linked).extracting(CodingMemory.Hit::id).containsExactly("body-only",lang+"-body");
                } else {
                    assertThat(plain).isEmpty();
                    assertThat(linked).isEmpty();
                }
            }
        }
    }

    @Test void retiredExperienceDisablesItsEdges() throws Exception {
        withMode("RELATIONS");
        Path path = tmp.resolve(CodingMemory.FILE);
        Files.writeString(path, Files.readString(path).replace("body-only\tany\tactive","body-only\tany\tretired"));
        var m = new CodingMemory(tmp,null);
        assertThat(m.select("java","순서",RequestContext.Trigger.FORMAT).trace().hits()).isEmpty();
    }

    @Test void sameFirstRequestAndBoundedAlternatives() throws Exception {
        var fixed = withMode("STRUCTURED");
        var dynamic = withMode("RESELECT");
        var related = withMode("RELATIONS");
        var root = Path.of("coding-tasks-v2");
        try (var dirs = Files.list(root)) {
            List<Path> tasks = dirs.filter(Files::isDirectory).toList();
            assertThat(tasks).hasSize(50);
            for (var dir : tasks) {
                var task = CodingTask.load(root, dir.getFileName().toString());
                var initial = fixed.select(task.language(),task.requirement());
                var first = RequestContext.prepare(fixed.mode(),task,initial,RequestContext.Trigger.FIRST);
                assertThat(first.trace().fields()).hasSizeGreaterThanOrEqualTo(2);
                for (var event : RequestContext.Trigger.values()) {
                    var hits = dynamic.select(task.language(),task.requirement(),event);
                    var context = RequestContext.prepare(dynamic.mode(),task,hits,event);
                    var graph = related.select(task.language(),task.requirement(),event);
                    var linked = RequestContext.prepare(related.mode(),task,graph,event);
                    if (event != RequestContext.Trigger.FORMAT) {
                        assertThat(linked.prefix()).isEqualTo(context.prefix());
                    }
                    assertThat(linked.prefix()).hasSizeLessThanOrEqualTo(240);
                    assertThat(context.trace().ids()).hasSizeLessThanOrEqualTo(2);
                    assertThat(context.prefix()).hasSizeLessThanOrEqualTo(240);
                    if (event == RequestContext.Trigger.FIRST || event == RequestContext.Trigger.UNCHANGED) {
                        assertThat(context.prefix()).isEqualTo(first.prefix());
                    }
                }
            }
        }
    }
}
