package com.example.olca.coding.web;

import com.example.olca.coding.core.AnswerProvider;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.InjectedAnswerProvider;
import com.example.olca.coding.core.JudgeRunner;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.nio.file.Path;
import java.util.Map;

@Service
public class CodingRunService {

    private static final long JUDGE_TIMEOUT_SECONDS = 600;

    private final OllamaAnswerProvider ollamaAnswerProvider;
    private final CodingRunner codingRunner;
    private final CodingRunMonitor monitor;

    public CodingRunService(
            OllamaAnswerProvider ollamaAnswerProvider,
            CodingRunMonitor monitor,
            @Value("${olca.coding.runtime:docker}") String runtime
    ) {
        Path projectRoot = Path.of(System.getProperty("user.dir")).toAbsolutePath().normalize();
        this.ollamaAnswerProvider = ollamaAnswerProvider;
        this.monitor = monitor;
        this.codingRunner = new CodingRunner(
                projectRoot.resolve("coding-tasks"),
                projectRoot.resolve("coding-runs"),
                new JudgeRunner(projectRoot, runtime, JUDGE_TIMEOUT_SECONDS),
                runtime
        );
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
