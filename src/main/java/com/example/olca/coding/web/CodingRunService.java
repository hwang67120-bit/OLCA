package com.example.olca.coding.web;

import com.example.olca.coding.core.AnswerProvider;
import com.example.olca.coding.core.CodingRunArchive;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.EvidenceFinder;
import com.example.olca.coding.core.EvidencePolicy;
import com.example.olca.coding.core.InjectedAnswerProvider;
import com.example.olca.coding.core.JudgeRunner;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@Service
public class CodingRunService {

    private static final long JUDGE_TIMEOUT_SECONDS = 600;

    private final OllamaAnswerProvider ollamaAnswerProvider;
    private final CodingRunner codingRunner;
    private final CodingRunMonitor monitor;
    private final CodingRunArchive archive;

    public CodingRunService(
            OllamaAnswerProvider ollamaAnswerProvider,
            CodingRunMonitor monitor,
            @Value("${olca.coding.runtime:docker}") String runtime
    ) {
        Path projectRoot = Path.of(System.getProperty("user.dir")).toAbsolutePath().normalize();
        this.ollamaAnswerProvider = ollamaAnswerProvider;
        this.monitor = monitor;
        this.archive = new CodingRunArchive(projectRoot.resolve("coding-tasks"), projectRoot.resolve("coding-runs"));
        this.codingRunner = new CodingRunner(
                projectRoot.resolve("coding-tasks"),
                projectRoot.resolve("coding-runs"),
                new JudgeRunner(projectRoot, runtime, JUDGE_TIMEOUT_SECONDS),
                runtime,
                new EvidenceFinder(projectRoot.resolve("coding-evidence"), ollamaAnswerProvider::keywords,
                        EvidencePolicy.load(projectRoot.resolve("scripts/coding")))
        );
    }

    public Mono<List<CodingRunArchive.TaskSummary>> tasks() {
        return Mono.fromCallable(archive::tasks).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<CodingRunArchive.RunDetail> detail(String runId) {
        return Mono.fromCallable(() -> Optional.ofNullable(archive.detail(runId)))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(Mono::justOrEmpty);
    }

    public Mono<CodingRunResult> run(CodingRunRequest request) {
        return Mono.fromCallable(() -> {
                    Map<Integer, String> injected = request.injectedAnswers() == null
                            ? Map.of()
                            : request.injectedAnswers();
                    if (injected.keySet().stream().anyMatch(attempt -> attempt != 1 && attempt != 2)) {
                        throw new IllegalArgumentException("injectedAnswers keys must be 1 or 2");
                    }
                    AnswerProvider provider = injected.isEmpty()
                            ? ollamaAnswerProvider
                            : new InjectedAnswerProvider(injected, ollamaAnswerProvider);
                    return codingRunner.run(request.taskId(), provider, monitor);
                })
                .subscribeOn(Schedulers.boundedElastic());
    }
}
