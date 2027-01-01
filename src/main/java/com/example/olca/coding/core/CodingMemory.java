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
    public record Trace(String sha256, List<Hit> hits, int characters, long lookupNanos) {}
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
    private static final List<String> PARTICLES = List.of("이면", "이랑", "하고", "에서", "으로", "에게", "한테",
            "랑", "로", "은", "는", "이", "가", "을", "를", "와", "과", "도");

    private static Set<String> keys(String text) {
        Set<String> result = new HashSet<>();
        String prev = "", prev2 = "";
        for (String word : text.toLowerCase(Locale.ROOT).split("[^a-z0-9가-힣]+")) {
            if (word.isEmpty()) continue;
            String stem = word;
            for (String particle : PARTICLES) {
                int length = word.length() - particle.length();
                if (length >= 2 && word.endsWith(particle)) {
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
        Map<Note, Integer> scores = new HashMap<>();
        for (String key : keys(requirement)) {
            for (Note note : byCue.getOrDefault(key, List.of())) {
                if (note.language.equals(language) || note.language.equals("any")) {
                    scores.merge(note, key.contains(" ") ? 2 : 1, Integer::sum);
                }
            }
        }
        List<Note> ranked = scores.keySet().stream().sorted(Comparator
                .comparingInt((Note n) -> scores.get(n) + (n.language.equals(language) ? 2 : 0))
                .reversed().thenComparing(Note::id)).toList();
        StringBuilder prefix = new StringBuilder();
        List<Hit> hits = new ArrayList<>();
        Set<String> topics = new HashSet<>();
        for (Note n : ranked) {
            if (!topics.add(n.topic)) continue;
            if (hits.isEmpty()) prefix.append("[참고 사항 · 과제 요구사항 우선]\n");
            prefix.append("- ").append(n.text).append('\n');
            hits.add(new Hit(n.id, n.topic, n.source, scores.get(n) + (n.language.equals(language) ? 2 : 0)));
            if (hits.size() == MAX_NOTES) break;
        }
        if (!hits.isEmpty()) prefix.append('\n');
        if (prefix.length() > MAX_CHARS) throw new IllegalStateException("기억 문맥 길이 초과");
        return new Selection(prefix.toString(), new Trace(digest, List.copyOf(hits),
                prefix.length(), System.nanoTime() - start));
    }
}
