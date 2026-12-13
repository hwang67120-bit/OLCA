package com.example.olca.coding.cli;

import com.example.olca.coding.core.AnswerProvider;
import com.example.olca.coding.core.CodingRunResult;
import com.example.olca.coding.core.CodingRunner;
import com.example.olca.coding.core.EvidenceFinder;
import com.example.olca.coding.core.EvidencePolicy;
import com.example.olca.coding.core.InjectedAnswerProvider;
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
 * 서버를 띄우지 않고 과제 하나를 실행한다. 판정, 실패 전달, 재시도, 증적은 서버로 실행할 때와 같은 코드다.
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
              --no-evidence           공식 문서 근거 없이 과제 글만으로 답안을 요청
              --self-check            제출 전에 답안을 직접 실행해 보고 문제가 나오면 스스로 고친다(공개 사례 기준).
                                      공식 판정 뒤의 재시도는 없다
              --self-check-fixes <n>  자체 검증에서 스스로 고칠 수 있는 최대 횟수 (기본 3)
              --self-check-mode basic|guided|diagnose
                                      basic(기본): 실행 결과를 주고 다시 받기만 한다
                                      guided: 나아졌는지 비교해 알려 주고 나빠진 수정은 버린다. 예외가 난 줄을 알려 주고
                                              공개 사례의 값을 그대로 적은 본문은 실행하지 않는다
                                      diagnose: guided에 더해, 고치기 전에 원인을 먼저 쓰게 한다
              --retries <n>           기존 흐름에서 판정 실패 뒤 다시 받을 횟수 (기본 1). 자체 검증과 함께 쓸 수 없다
              --fix-from <실행 폴더>  1차 답안을 받지 않고 그 실행의 attempt-1/body.txt와 feedback-1.txt에서 출발해
                                      한 번만 고치게 한다. --self-check-mode guided|diagnose와 함께 쓴다
              --fresh-model           모델 요청마다 모델을 내렸다가 다시 올린 뒤 보낸다. 직전 요청에 따라 응답이
                                      달라지는 영향을 없앤다(느려진다)
              --candidates <k>        같은 첫 요청으로 답안을 최대 k개 받아 공개 사례를 모두 통과한 첫 답을 낸다.
                                      실패 내용은 전달하지 않는다. 후보마다 시드를 1씩 올린다. 0보다 큰 --temperature가 필요하다
              --reason-first          코드 앞에 풀이를 말로 먼저 쓰게 한다. 요청의 글만 달라지고 답을 꺼내는 방식과 판정은 같다.
              --show-examples         공개 사례의 입력과 기대값을 첫 요청부터 넣는다. 비공개 사례는 넣지 않고 판정은 같다.
                                      --retries, --candidates와 함께 쓸 수 있고 --self-check, --fix-from과는 쓸 수 없다
              --seed <정수>           모델 요청에 넣을 시드 (기본 42). 실제로 보낸 값은 model-requests.json에 남는다
              --temperature <실수>    모델 요청의 온도 (기본 0). 0이면 시드를 바꿔도 응답이 같다. 서로 다른 답안을 모을 때만 올린다
              --policy-version <1|2>  허용 연산 정책의 판 (기본 1). 2는 Python 답안의 raise를 추가로 허용
              --inject-1 <파일>       1차 답안을 모델 대신 이 파일의 응답으로 대체 (검증용)
              --inject-2 <파일>       2차 답안을 대체
              --root <폴더>           저장소 루트 (기본: 현재 폴더)
              --tasks-dir, --runs-dir, --evidence-dir <폴더>
                                      기본: <루트>/coding-tasks, coding-runs, coding-evidence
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
                    case "--no-evidence", "--quiet", "--self-check", "--fresh-model", "--reason-first", "--show-examples" ->
                            options.put(name, "true");
                    case "--task", "--model", "--seed", "--temperature", "--self-check-fixes", "--self-check-mode", "--fix-from", "--retries", "--candidates", "--ollama-url", "--runtime", "--policy-version", "--inject-1", "--inject-2", "--root",
                         "--tasks-dir", "--runs-dir", "--evidence-dir" -> {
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

            Map<Integer, String> injected = new HashMap<>();
            for (int attempt = 1; attempt <= 2; attempt++) {
                String file = options.get("--inject-" + attempt);
                if (file != null) {
                    injected.put(attempt, Files.readString(Path.of(file), StandardCharsets.UTF_8));
                }
            }
            String model = options.getOrDefault("--model", System.getenv("OLLAMA_MODEL"));
            boolean needsModel = injected.size() < 2 || !options.containsKey("--no-evidence");
            if (needsModel && (model == null || model.isBlank())) {
                throw new IllegalArgumentException("--model 또는 환경 변수 OLLAMA_MODEL이 필요합니다.");
            }

            Path root = Path.of(options.getOrDefault("--root", "")).toAbsolutePath().normalize();
            String ollamaUrl = options.getOrDefault("--ollama-url",
                    System.getenv().getOrDefault("OLLAMA_BASE_URL", "http://localhost:11434"));
            OllamaHttpModel ollama = new OllamaHttpModel(ollamaUrl, model == null ? "" : model,
                    Duration.ofMinutes(10), seed, options.containsKey("--fresh-model"), temperature);
            AnswerProvider provider = injected.isEmpty() ? ollama : new InjectedAnswerProvider(injected, ollama);
            EvidenceFinder evidence = options.containsKey("--no-evidence") ? null
                    : new EvidenceFinder(directory(options, "--evidence-dir", root, "coding-evidence"),
                    ollama::keywords, EvidencePolicy.load(root.resolve("scripts/coding")));
            CodingRunner runner = new CodingRunner(
                    directory(options, "--tasks-dir", root, "coding-tasks"),
                    directory(options, "--runs-dir", root, "coding-runs"),
                    new JudgeRunner(root, runtime, 600).withPolicyVersion(options.getOrDefault("--policy-version", "1")),
                    runtime, evidence);
            if (options.containsKey("--self-check")) {
                try {
                    runner = runner.withSelfCheck(Integer.parseInt(options.getOrDefault("--self-check-fixes", "3")),
                            CodingRunner.SelfCheckMode.valueOf(
                                    options.getOrDefault("--self-check-mode", "basic").toUpperCase()));
                } catch (NumberFormatException e) {
                    throw new IllegalArgumentException("--self-check-fixes는 1 이상의 정수여야 합니다.");
                } catch (IllegalArgumentException e) {
                    throw new IllegalArgumentException("--self-check-mode는 basic, guided, diagnose 중 하나여야 합니다.");
                }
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
                if (options.containsKey("--fix-from") || !injected.isEmpty()) {
                    throw new IllegalArgumentException("--candidates는 --fix-from, --inject-1, --inject-2와 함께 쓸 수 없습니다.");
                }
                if (temperature == 0) {
                    throw new IllegalArgumentException("--candidates에는 0보다 큰 --temperature가 필요합니다. 온도 0에서는 후보가 모두 같은 답입니다.");
                }
                runner = runner.withCandidates(candidates);
                ollama.seedPerAttempt();
            }
            if (options.containsKey("--reason-first")) {
                if (options.containsKey("--self-check") || options.containsKey("--fix-from")) {
                    throw new IllegalArgumentException("--reason-first는 --self-check, --fix-from과 함께 쓸 수 없습니다.");
                }
                runner = runner.withReasoningFirst();
            }
            if (options.containsKey("--show-examples")) {
                if (options.containsKey("--self-check") || options.containsKey("--fix-from")) {
                    throw new IllegalArgumentException("--show-examples는 --self-check, --fix-from과 함께 쓸 수 없습니다.");
                }
                runner = runner.withPublicExamples();
            }
            if (options.containsKey("--fix-from")) {
                CodingRunner.SelfCheckMode mode;
                try {
                    mode = CodingRunner.SelfCheckMode.valueOf(options.getOrDefault("--self-check-mode", "").toUpperCase());
                } catch (IllegalArgumentException e) {
                    throw new IllegalArgumentException("--fix-from에는 --self-check-mode guided 또는 diagnose가 필요합니다.");
                }
                runner = runner.withFixedStart(
                        CodingRunner.FixedStart.load(Path.of(options.get("--fix-from")).toAbsolutePath().normalize()),
                        mode);
            }

            RunProgressListener listener = options.containsKey("--quiet") ? RunProgressListener.NONE
                    : (runId, taskId, phase, attempt, message) ->
                    err.println("[" + phase + (attempt > 0 ? " " + attempt + "차" : "") + "] " + message);
            CodingRunResult result = runner.run(options.get("--task"), provider, listener);
            ObjectMapper mapper = new ObjectMapper();
            // 설정이 아니라 실제로 나간 요청의 옵션을 남긴다. 주입 답안만 쓴 실행이면 목록이 비어 있다.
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
