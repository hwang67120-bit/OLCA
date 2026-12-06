package com.example.olca.coding.core;

import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * 과제에 맞는 근거(공식 문서에서 정제한 예제 코드)를 찾는다.
 * 근거 자료는 scripts/evidence/build-evidence.sh가 만든 coding-evidence/&lt;언어&gt;.jsonl이며,
 * 기존 지식 검색(47개 평가셋 대상)과는 저장소도 검색 방식도 따로다.
 *
 * 과제 글은 한국어이고 문서는 영어라서, 먼저 모델에게 찾을 만한 영어 이름을 물어 검색어로 쓴다.
 * 모델은 검색어만 정하고, 무엇이 근거로 뽑히는지는 여기서 점수로 정한다.
 */
public class EvidenceFinder {

    /** 검색어를 정하는 모델 호출. 답안 요청과 같은 모델을 쓴다. */
    public interface KeywordModel {
        String ask(String systemPrompt, String userPrompt) throws Exception;
    }

    public record Evidence(String id, String sourceUrl, String sourceTitle, String heading, String context,
                           String code, String verified, double score) {
    }

    /** 점수로는 뽑혔지만 답안에 허용되지 않은 연산을 보여 줘서 뺀 예제. */
    public record Skipped(String id, String sourceUrl, double score, List<String> disallowed) {
    }

    public record Found(String keywordResponse, List<String> terms, List<Evidence> items, List<Skipped> skipped,
                        String note) {
        public Found(String keywordResponse, List<String> terms, List<Evidence> items, String note) {
            this(keywordResponse, terms, items, List.of(), note);
        }
    }

    static final int MAX_ITEMS = 3;
    private static final int MAX_TERMS = 12;
    private static final int MIN_MATCHED_TERMS = 2;
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();
    private static final Pattern WORD = Pattern.compile("[A-Za-z][A-Za-z0-9]*");
    private static final Pattern CAMEL = Pattern.compile("(?<=[a-z0-9])(?=[A-Z])");
    private static final Set<String> STOP_WORDS = Set.of("the", "a", "an", "of", "to", "and", "or", "in", "for",
            "with", "is", "java", "python", "util", "keywords", "keyword", "none");

    private final Path evidenceRoot;
    private final KeywordModel model;
    private final EvidencePolicy policy;

    /** 걸러내기 없이 점수만으로 뽑는다. */
    public EvidenceFinder(Path evidenceRoot, KeywordModel model) {
        this(evidenceRoot, model, null);
    }

    /** policy가 있으면 답안에 허용되지 않은 연산을 보여 주는 예제를 빼고 그다음 순위에서 채운다. */
    public EvidenceFinder(Path evidenceRoot, KeywordModel model, EvidencePolicy policy) {
        this.evidenceRoot = evidenceRoot.toAbsolutePath().normalize();
        this.model = model;
        this.policy = policy;
    }

    public Found find(CodingTask task) {
        Path store = evidenceRoot.resolve(task.language() + ".jsonl");
        if (!Files.isRegularFile(store)) {
            return new Found(null, List.of(), List.of(), "근거 자료가 없습니다: " + store.getFileName());
        }
        String response;
        try {
            response = model.ask(keywordSystemPrompt(task), task.requirement() + "\n\n" + task.signature());
        } catch (Exception e) {
            return new Found(null, List.of(), List.of(), "검색어를 받아 오지 못했습니다: " + e);
        }
        List<String> terms = terms(response);
        if (terms.isEmpty()) {
            return new Found(response, terms, List.of(), "모델 응답에서 검색어를 찾지 못했습니다.");
        }
        try {
            List<Evidence> items = new ArrayList<>();
            List<Skipped> skipped = new ArrayList<>();
            for (Evidence candidate : search(store, terms)) {
                if (items.size() == MAX_ITEMS) {
                    break;
                }
                List<String> disallowed = policy == null ? List.of() : policy.disallowed(task.language(), candidate.code());
                if (disallowed.isEmpty()) {
                    items.add(candidate);
                } else {
                    skipped.add(new Skipped(candidate.id(), candidate.sourceUrl(), candidate.score(), disallowed));
                }
            }
            String note = !items.isEmpty() ? null : skipped.isEmpty() ? "검색어에 맞는 근거가 없습니다."
                    : "검색어에 맞는 근거가 모두 답안에 허용되지 않은 연산을 보여 줘서 뺐습니다.";
            return new Found(response, terms, List.copyOf(items), List.copyOf(skipped), note);
        } catch (IOException | RuntimeException e) {
            return new Found(response, terms, List.of(), "근거 자료를 읽지 못했습니다: " + e);
        }
    }

    static String keywordSystemPrompt(CodingTask task) {
        return """
                당신은 %s 공식 문서에서 찾아볼 검색어를 정합니다.
                주어진 과제를 푸는 데 쓸 만한 표준 라이브러리의 클래스, 함수, 메서드, 개념 이름을 영어로 최대 8개 고르세요.
                쉼표로 구분한 한 줄로만 답하고, 코드나 설명은 쓰지 마세요.
                """.formatted(task.language());
    }

    static List<String> terms(String response) {
        Set<String> terms = new LinkedHashSet<>();
        Matcher matcher = WORD.matcher(response == null ? "" : response);
        while (matcher.find() && terms.size() < MAX_TERMS) {
            for (String token : tokens(matcher.group())) {
                if (token.length() > 1 && !STOP_WORDS.contains(token) && terms.size() < MAX_TERMS) {
                    terms.add(token);
                }
            }
        }
        return List.copyOf(terms);
    }

    /** 이름 전체와, 대소문자 경계로 나눈 조각을 모두 소문자로 돌려준다. LinkedHashSet → linkedhashset, linked, hash, set */
    private static List<String> tokens(String word) {
        List<String> tokens = new ArrayList<>();
        tokens.add(word.toLowerCase());
        String[] parts = CAMEL.split(word);
        if (parts.length > 1) {
            for (String part : parts) {
                tokens.add(part.toLowerCase());
            }
        }
        return tokens;
    }

    private static List<Evidence> search(Path store, List<String> terms) throws IOException {
        List<JsonNode> documents = new ArrayList<>();
        List<Map<String, Integer>> counts = new ArrayList<>();
        Map<String, Integer> documentFrequency = new HashMap<>();
        for (String line : Files.readAllLines(store, StandardCharsets.UTF_8)) {
            if (line.isBlank()) {
                continue;
            }
            JsonNode document = OBJECT_MAPPER.readTree(line);
            Map<String, Integer> count = new HashMap<>();
            String text = document.path("heading").asString() + " " + document.path("context").asString()
                    + " " + document.path("code").asString();
            Matcher matcher = WORD.matcher(text);
            while (matcher.find()) {
                for (String token : tokens(matcher.group())) {
                    count.merge(token, 1, Integer::sum);
                }
            }
            count.keySet().forEach(token -> documentFrequency.merge(token, 1, Integer::sum));
            documents.add(document);
            counts.add(count);
        }

        List<Evidence> scored = new ArrayList<>();
        for (int index = 0; index < documents.size(); index++) {
            Map<String, Integer> count = counts.get(index);
            int length = count.values().stream().mapToInt(Integer::intValue).sum();
            double score = 0;
            int matched = 0;
            for (String term : terms) {
                int frequency = count.getOrDefault(term, 0);
                if (frequency == 0) {
                    continue;
                }
                matched++;
                double idf = Math.log(1 + (documents.size() - documentFrequency.get(term) + 0.5)
                        / (documentFrequency.get(term) + 0.5));
                // 같은 낱말이 여러 번 나와도 점수는 완만하게 늘고, 긴 조각이 유리해지지 않게 길이로 누른다.
                score += idf * frequency * 2.2 / (frequency + 1.2 * (0.25 + 0.75 * length / 60.0));
            }
            if (matched >= Math.min(MIN_MATCHED_TERMS, terms.size())) {
                JsonNode document = documents.get(index);
                scored.add(new Evidence(document.path("id").asString(), document.path("sourceUrl").asString(),
                        document.path("sourceTitle").asString(), document.path("heading").asString(),
                        document.path("context").asString(), document.path("code").asString(),
                        document.path("verified").asString(), Math.round(score * 1000) / 1000.0));
            }
        }
        scored.sort(Comparator.comparingDouble(Evidence::score).reversed().thenComparing(Evidence::id));
        return List.copyOf(scored);
    }
}
