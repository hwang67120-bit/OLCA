package com.example.olca.coding.core;

import java.io.StringReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Properties;
import tools.jackson.databind.ObjectMapper;

/** Emits a single summary for each public specification. Does not read cases or answer files. */
public final class MemoryAudit {
    public static void main(String[] args) throws Exception {
        var mapper = new ObjectMapper();
        Path tasks = Path.of("coding-tasks-v2");
        boolean decide = args[0].equals("10");
        var previous = new CodingMemory(Path.of("."), null);
        Path isolated = Path.of(args[1]);
        if (decide) {
            Files.createDirectories(isolated.resolve("memory"));
            Files.writeString(isolated.resolve(CodingMemory.FILE), "# request-mode=DECIDE\n"
                    + Files.readString(Path.of("memory/coding-constraints.tsv")).stripTrailing()
                    + "\n" + Files.readString(Path.of("memory/format-experience.tsv")));
        }
        var policy = decide ? new CodingMemory(isolated, null) : null;
        CodingMemory reselect = null;
        if (decide) {
            Path control = isolated.resolve("control");
            Files.createDirectories(control.resolve("memory"));
            Files.writeString(control.resolve(CodingMemory.FILE), "# request-mode=RESELECT\n"
                    + Files.readString(Path.of("memory/coding-constraints.tsv")));
            reselect = new CodingMemory(control, null);
        }
        try (var dirs = Files.list(tasks)) {
            for (var dir : dirs.filter(Files::isDirectory).sorted().toList()) {
                var props = new Properties();
                props.load(new StringReader(Files.readString(dir.resolve("task.properties"))));
                String language = props.getProperty("language");
                String signature = props.getProperty("signature");
                String requirement = Files.readString(dir.resolve("task.md")).strip();
                var facts = RequirementAnalyzer.analyze(language, signature, requirement);
                var row = new LinkedHashMap<String,Object>();
                row.put("task", dir.getFileName().toString());
                row.put("facts", facts);
                if (decide) {
                    var task = new CodingTask(dir.getFileName().toString(), dir, language, "",
                            props.getProperty("methodName"), signature, requirement, "");
                    var baseline = previous.select(task);
                    var six = reselect.select(task);
                    var sixPrepared = RequestContext.prepare(reselect.mode(), task, six, RequestContext.Trigger.FIRST);
                    var selected = policy.select(task);
                    var prepared = RequestContext.prepare(policy.mode(), task, selected, RequestContext.Trigger.FIRST);
                    row.put("before", baseline.trace().hits().stream().map(CodingMemory.Hit::id).toList());
                    row.put("controlIds", sixPrepared.trace().ids());
                    row.put("controlChars", sixPrepared.trace().characters());
                    row.put("controlCatalog", six.trace().sha256());
                    row.put("sameFields", sixPrepared.trace().fields().equals(prepared.trace().fields()));
                    row.put("samePrefix", sixPrepared.prefix().equals(prepared.prefix()));
                    row.put("selected", prepared.trace().ids());
                    row.put("decisions", selected.review().rulings());
                    row.put("candidateCount", selected.trace().decisions().size());
                    row.put("memoryChars", selected.trace().characters());
                    row.put("totalChars", prepared.trace().characters());
                    row.put("catalog", selected.trace().sha256());
                    row.put("sameFacts", selected.review().facts().equals(facts));
                    row.put("sameCandidates", selected.trace().decisions().stream().map(CodingMemory.Decision::id).toList()
                            .equals(baseline.trace().decisions().stream().map(CodingMemory.Decision::id).toList()));
                }
                System.out.println(mapper.writeValueAsString(row));
                System.out.flush();
            }
        }
    }
}
