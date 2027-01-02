package com.example.olca.coding.cli;

import com.example.olca.coding.core.CodingMemory;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.JudgeRunner;
import com.example.olca.coding.core.RunProgressListener;
import tools.jackson.databind.ObjectMapper;

import java.io.FileDescriptor;
import java.io.FileOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;

/**
 * 명령줄에서 과제 하나를 실행한다. 측정 도구(run_matrix)가 실행마다 이 진입점을 부른다.
 *
 * 진행 상황은 표준 오류로, 최종 결과(result.json과 같은 내용 한 줄)는 표준 출력으로 낸다.
 * 종료 코드: 0 = 실행이 끝나 결과가 기록됨(통과 여부와 무관), 2 = 인자 오류, 1 = 그 밖의 오류.
 */
public final class CodingRunCli {

    private static final String USAGE = """
            사용법: codingRun --task <과제 id> [옵션]
              --model <이름>          Ollama 모델 (기본: 환경 변수 OLLAMA_MODEL)
              --ollama-url <주소>     기본: 환경 변수 OLLAMA_BASE_URL 또는 http://localhost:11434
              --runtime docker|local  판정 환경 (기본 docker. local은 격리되지 않는 개발용)
              --first-only            첫 답 한 번만 평가 (재시도·후보 선택 없음)
              --retries <n>           판정 실패 뒤 실패 내용을 주고 다시 받을 횟수 (기본 1)
              --candidates <k>        같은 첫 요청으로 답안을 최대 k개 받아 공개 사례를 모두 통과한 첫 답을 낸다.
                                      실패 내용은 전달하지 않는다. 후보마다 시드를 1씩 올린다. 0보다 큰 --temperature가 필요하고
                                      --retries와 함께 쓸 수 없다
              --fresh-model           모델 요청마다 모델을 내렸다가 다시 올린 뒤 보낸다. 직전 요청에 따라 응답이
                                      달라지는 영향을 없앤다(느려진다)
              --seed <정수>           모델 요청에 넣을 시드 (기본 42). 실제로 보낸 값은 model-requests.json에 남는다
              --temperature <실수>    모델 요청의 온도 (기본 0). 0이면 시드를 바꿔도 응답이 같다
              --policy-version <1|2>  허용 연산 정책의 판 (기본 2). 1은 Python 답안의 raise를 막는다
              --root <폴더>           저장소 루트 (기본: 현재 폴더)
              --tasks-dir, --runs-dir <폴더>
                                      기본: <루트>/coding-tasks-v2, coding-runs
              --memory                memory/coding.tsv에서 제약과 주의 사항 검색 (기본 꺼짐)
              --memory-sha256 <해시>  사용할 기억 파일 검증 (--memory와 함께)
              --dev-events            LIVE 전용. 진행 및 생성 중인 응답을 표준 출력으로 전달
              --quiet                 진행 상황을 내지 않음
            """;

    private CodingRunCli() {
    }

    public static void main(String[] args) {
        // 터미널 설정과 무관하게 UTF-8로 낸다. 결과를 읽는 실험 스크립트가 인코딩을 추측하지 않게 한다.
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), true, StandardCharsets.UTF_8);
        PrintStream err = new PrintStream(new FileOutputStream(FileDescriptor.err), true, StandardCharsets.UTF_8);
        System.exit(run(args, out, err));
    }

    public static int run(String[] args, PrintStream out, PrintStream err) {
        Map<String, String> options = new HashMap<>();
        try {
            for (int index = 0; index < args.length; index++) {
                String name = args[index];
                switch (name) {
                    case "--quiet", "--fresh-model", "--memory", "--dev-events", "--first-only" -> options.put(name, "true");
                    case "--task", "--model", "--seed", "--temperature", "--retries", "--candidates", "--ollama-url",
                         "--runtime", "--policy-version", "--root", "--tasks-dir", "--runs-dir", "--memory-sha256" -> {
                        if (++index >= args.length) {
                            throw new IllegalArgumentException(name + " 뒤에 값이 필요합니다.");
                        }
                        options.put(name, args[index]);
                    }
                    default -> throw new IllegalArgumentException("알 수 없는 옵션: " + name);
                }
            }
            if (!options.containsKey("--task")) {
                throw new IllegalArgumentException("--task가 필요합니다.");
            }
            String runtime = options.getOrDefault("--runtime", "docker");
            if (!runtime.equals("docker") && !runtime.equals("local")) {
                throw new IllegalArgumentException("--runtime은 docker 또는 local이어야 합니다.");
            }

            int seed;
            try {
                seed = Integer.parseInt(options.getOrDefault("--seed", String.valueOf(OllamaHttpModel.DEFAULT_SEED)));
            } catch (NumberFormatException e) {
                throw new IllegalArgumentException("--seed는 정수여야 합니다.");
            }
            double temperature;
            try {
                temperature = Double.parseDouble(options.getOrDefault("--temperature", "0"));
            } catch (NumberFormatException e) {
                throw new IllegalArgumentException("--temperature는 숫자여야 합니다.");
            }
            if (!(temperature >= 0 && temperature <= 2)) {
                throw new IllegalArgumentException("--temperature는 0 이상 2 이하여야 합니다.");
            }

            String model = options.getOrDefault("--model", System.getenv("OLLAMA_MODEL"));
            if (model == null || model.isBlank()) {
                throw new IllegalArgumentException("--model 또는 환경 변수 OLLAMA_MODEL이 필요합니다.");
            }

            Path root = Path.of(options.getOrDefault("--root", "")).toAbsolutePath().normalize();
            String ollamaUrl = options.getOrDefault("--ollama-url",
                    System.getenv().getOrDefault("OLLAMA_BASE_URL", "http://localhost:11434"));
            OllamaHttpModel ollama = new OllamaHttpModel(ollamaUrl, model, Duration.ofMinutes(10), seed,
                    options.containsKey("--fresh-model"), temperature);
            CodingRunner runner = new CodingRunner(
                    directory(options, "--tasks-dir", root, "coding-tasks-v2"),
                    directory(options, "--runs-dir", root, "coding-runs"),
                    new JudgeRunner(root, runtime, 600).withPolicyVersion(options.getOrDefault("--policy-version", "2")),
                    runtime);

            if (options.containsKey("--first-only")) {
                if (options.containsKey("--retries") || options.containsKey("--candidates")) {
                    throw new IllegalArgumentException("--first-only는 --retries 또는 --candidates와 함께 쓸 수 없습니다.");
                }
                runner = runner.firstOnly();
            }
            if (options.containsKey("--retries")) {
                int retries;
                try {
                    retries = Integer.parseInt(options.get("--retries"));
                } catch (NumberFormatException e) {
                    throw new IllegalArgumentException("--retries는 1 이상의 정수여야 합니다.");
                }
                runner = runner.withRetries(retries);
            }
            if (options.containsKey("--candidates")) {
                int candidates;
                try {
                    candidates = Integer.parseInt(options.get("--candidates"));
                } catch (NumberFormatException e) {
                    throw new IllegalArgumentException("--candidates는 2 이상의 정수여야 합니다.");
                }
                if (temperature == 0) {
                    throw new IllegalArgumentException("--candidates에는 0보다 큰 --temperature가 필요합니다. 온도 0에서는 후보가 모두 같은 답입니다.");
                }
                runner = runner.withCandidates(candidates);
                ollama.seedPerAttempt();
            }
            RunProgressListener listener = options.containsKey("--quiet") ? RunProgressListener.NONE
                    : (runId, taskId, phase, attempt, message) ->
                    err.println("[" + phase + (attempt > 0 ? " " + attempt + "차" : "") + "] " + message);
            if (!options.containsKey("--memory") && options.containsKey("--memory-sha256")) {
                throw new IllegalArgumentException("--memory-sha256에는 --memory가 필요합니다.");
            }
            CodingMemory memory = options.containsKey("--memory")
                    ? new CodingMemory(root, options.get("--memory-sha256")) : null;
            ObjectMapper mapper = new ObjectMapper();
            if (options.containsKey("--dev-events")) {
                ollama.onAnswerChunk((attempt, text) -> out.println("@live " + mapper.writeValueAsString(
                        Map.of("type", "chunk", "attempt", attempt, "text", text))));
                listener = (id, task, phase, attempt, message) -> out.println("@live " + mapper.writeValueAsString(
                        Map.of("type", "phase", "runId", id, "phase", phase, "attempt", attempt,
                                "message", message == null ? "" : message)));
            }
            CodingRunResult result = runner.run(options.get("--task"), ollama, listener, memory);
            // 설정이 아니라 실제로 나간 요청의 옵션을 남긴다.
            Files.writeString(Path.of(result.runDirectory(), "model-requests.json"),
                    mapper.writerWithDefaultPrettyPrinter().writeValueAsString(Map.of(
                            "ollamaUrl", ollamaUrl, "requests", ollama.sentRequests())) + "\n",
                    StandardCharsets.UTF_8);
            out.println(mapper.writeValueAsString(result));
            return 0;
        } catch (IllegalArgumentException e) {
            err.println(e.getMessage());
            err.print(USAGE);
            return 2;
        } catch (Exception e) {
            err.println("실행하지 못했습니다: " + e);
            return 1;
        }
    }

    private static Path directory(Map<String, String> options, String name, Path root, String fallback) {
        return options.containsKey(name) ? Path.of(options.get(name)).toAbsolutePath().normalize()
                : root.resolve(fallback);
    }
}
