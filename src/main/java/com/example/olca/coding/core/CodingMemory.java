package com.example.olca.coding.core;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;

/** Reviewed local knowledge only. No cases, prior answers, model calls or write-back. */
public final class CodingMemory {
    public static final String FILE = "memory/coding.tsv";
    private static final int MAX_NOTES = 2;
    private static final int MAX_CHARS = 240;
    private record Note(String id, String language, String topic, String source, String text) {}
    public record Hit(String id, String topic, String source, int score) {}
    public record Decision(String id, List<String> cues, String signal, int score, String outcome) {}
    public record Trace(String sha256, List<Hit> hits, int characters, long lookupNanos,
                        String retrievalVersion, List<Decision> decisions) {}
    private record Candidate(Note note, List<String> cues, MemoryRelevance.Signal signal, int score) {}
    public record Selection(String prefix, Trace trace) {}

    private final String digest;
    private final Map<String, List<Note>> byCue = new HashMap<>();

    public CodingMemory(Path root, String expectedDigest) throws IOException {
        byte[] bytes = Files.readAllBytes(root.resolve(FILE));
        try {
            digest = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException(ex);
        }
        if (expectedDigest != null && !digest.equals(expectedDigest)) {
            throw new IllegalArgumentException("기억 파일 SHA-256이 실행 조건과 다릅니다.");
        }
        Set<String> ids = new HashSet<>();
        for (String line : new String(bytes, StandardCharsets.UTF_8).lines().toList()) {
            if (line.isBlank() || line.startsWith("#")) continue;
            String[] f = line.split("\t", -1);
            if (f.length != 7 || Arrays.stream(f).anyMatch(String::isBlank)
                    || !ids.add(f[0]) || !Set.of("java", "python", "any").contains(f[1])
                    || !Set.of("active", "retired").contains(f[2]) || f[6].length() > 100) {
                throw new IllegalArgumentException("기억 항목 형식 또는 ID 중복을 확인하세요: " + f[0]);
            }
            if ("retired".equals(f[2])) continue;
            Note note = new Note(f[0], f[1], f[3], f[5], f[6]);
            for (String cue : f[4].split("\\|", -1)) {
                String key = cue.strip().toLowerCase(Locale.ROOT);
                if (!key.matches("[a-z0-9가-힣]+( [a-z0-9가-힣]+){0,2}")) {
                    throw new IllegalArgumentException("검색어는 1~3단어여야 합니다: " + f[0]);
                }
                byCue.computeIfAbsent(key, ignored -> new ArrayList<>()).add(note);
            }
        }
    }

    // 6ca8988 KnowledgeSearchText.keywordVariants: retain the original and the
    // particle-free Korean word. Whole tokens keep "collect" out of "collection".
    private static final List<String> PARTICLES = List.of("이면", "대로", "이랑", "하고", "에서", "으로", "에게", "한테",
            "랑", "로", "의", "은", "는", "이", "가", "을", "를", "와", "과", "도");

    private static Set<String> keys(String text) {
        Set<String> result = new HashSet<>();
        String prev = "", prev2 = "";
        for (String word : text.toLowerCase(Locale.ROOT).split("[^a-z0-9가-힣]+")) {
            if (word.isEmpty()) continue;
            if (word.endsWith("보다")) result.add("보다");
            String stem = word;
            for (String particle : PARTICLES) {
                int length = word.length() - particle.length();
                if (word.endsWith(particle) && (length >= 2 || (length == 1 && word.startsWith("값")))) {
                    stem = word.substring(0, length);
                    break;
                }
            }
            result.add(word);
            result.add(stem);
            if (!prev.isEmpty()) {
                result.add(prev + " " + word);
                result.add(prev + " " + stem);
            }
            if (!prev2.isEmpty()) {
                result.add(prev2 + " " + prev + " " + word);
                result.add(prev2 + " " + prev + " " + stem);
            }
            prev2 = prev;
            prev = word;
        }
        return result;
    }

    public Selection select(String language, String requirement) {
        long start = System.nanoTime();
        MemoryRelevance relevance = new MemoryRelevance(requirement);
        Map<Note, Set<String>> matches = new HashMap<>();
        // 문장 경계를 넘어선 조합은 검색어로 만들지 않는다.
        for (String sentence : requirement.split("[.!?\n]+")) {
            for (String key : keys(sentence)) {
                for (Note note : byCue.getOrDefault(key, List.of())) {
                    if (note.language.equals(language) || note.language.equals("any")) {
                        matches.computeIfAbsent(note, ignored -> new TreeSet<>()).add(key);
                    }
                }
            }
        }

        List<Candidate> ranked = new ArrayList<>();
        matches.forEach((note, cues) -> {
            var signal = relevance.classify(note.topic);
            // 여러 약한 단어의 합이 강한 단서 하나를 넘지 않게 한다.
            int specificity = cues.stream().mapToInt(c -> c.split(" ").length).max().orElseThrow();
            int score = signal.priority == 0 ? 0
                    : 10 * signal.priority + specificity + (note.language.equals(language) ? 2 : 0);
            ranked.add(new Candidate(note, List.copyOf(cues), signal, score));
        });
        ranked.sort(Comparator.comparingInt(Candidate::score).reversed().thenComparing(c -> c.note.id));

        StringBuilder prefix = new StringBuilder();
        List<Hit> hits = new ArrayList<>();
        List<Decision> decisions = new ArrayList<>();
        Set<String> topics = new HashSet<>();
        for (Candidate candidate : ranked) {
            Note note = candidate.note;
            String outcome;
            if (candidate.score == 0) {
                outcome = "filtered";
            } else if (topics.contains(note.topic)) {
                outcome = "same-topic";
            } else if (hits.size() >= MAX_NOTES) {
                outcome = "limit";
            } else {
                topics.add(note.topic);
                outcome = "selected";
                if (hits.isEmpty()) prefix.append("[참고 사항 · 과제 요구사항 우선]\n");
                prefix.append("- ").append(note.text).append('\n');
                hits.add(new Hit(note.id, note.topic, note.source, candidate.score));
            }
            decisions.add(new Decision(note.id, candidate.cues, candidate.signal.name(), candidate.score, outcome));
        }
        if (!hits.isEmpty()) prefix.append('\n');
        if (prefix.length() > MAX_CHARS) throw new IllegalStateException("기억 문맥 길이 초과");
        return new Selection(prefix.toString(), new Trace(digest, List.copyOf(hits),
                prefix.length(), System.nanoTime() - start, "context-v2", List.copyOf(decisions)));
    }
}
