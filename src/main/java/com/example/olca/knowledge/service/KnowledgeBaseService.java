package com.example.olca.knowledge.service;

import com.example.olca.ai.service.EmbeddingService;
import com.example.olca.global.trace.TraceLog;
import com.example.olca.knowledge.domain.KnowledgeBase;
import com.example.olca.knowledge.domain.KnowledgeMetadata;
import com.example.olca.knowledge.dto.response.KnowledgeVectorSearchResponse;
import com.example.olca.knowledge.repository.KnowledgeBaseRepository;
import com.example.olca.knowledge.search.KnowledgeReranker;
import com.example.olca.knowledge.search.KnowledgeSearchCandidate;
import com.example.olca.knowledge.dto.response.KnowledgeBaseResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.util.List;
import java.util.function.Function;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class KnowledgeBaseService {

    private static final double MIN_VECTOR_SIMILARITY = 0.85;

    private final KnowledgeBaseRepository knowledgeBaseRepository;
    private final EmbeddingService embeddingService;
    private final QueryExpansionService queryExpansionService;
    private final KnowledgeReranker knowledgeReranker;

    @Transactional
    public Mono<KnowledgeBaseResponse> saveWithEmbedding(
            String topic,
            String content,
            List<String> keywords,
            KnowledgeMetadata metadata
    ) {
        List<String> safeKeywords = keywords == null ? List.of() : keywords;
        KnowledgeMetadata safeMetadata = metadata == null ? KnowledgeMetadata.empty() : metadata;

        return Mono.fromCallable(() ->
                        embeddingService.embed(topic + " " + content)
                )
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(embedding ->
                        knowledgeBaseRepository.findLatestByTopic(topic)
                                .map(existing -> existing.getVersion() + 1)
                                .defaultIfEmpty(1)
                                .flatMap(version -> knowledgeBaseRepository.save(
                                        KnowledgeBase.builder()
                                                .topic(topic)
                                                .content(content)
                                                .keywords(safeKeywords)
                                                .embedding(embedding)
                                                .metadata(safeMetadata)
                                                .version(version)
                                                .build()
                                ))
                )
                .map(KnowledgeBaseResponse::from);
    }

    @TraceLog("KnowledgeBaseService.vectorSearch")
    public Mono<List<KnowledgeBase>> vectorSearch(String question, int topN) {
        return rankedCandidates(question, topN, "VECTOR_SEARCH")
                .map(candidates -> candidates.stream()
                        .map(KnowledgeSearchCandidate::knowledgeBase)
                        .toList())
                .doOnSuccess(results ->
                        log.info("[VECTOR_SEARCH] minSimilarity={} resultCount={} topics={}",
                                MIN_VECTOR_SIMILARITY,
                                results.size(),
                                results.stream().map(KnowledgeBase::getTopic).toList())
                );
    }

    @TraceLog("KnowledgeBaseService.vectorSearchWithScore")
    public Mono<List<KnowledgeVectorSearchResponse>> vectorSearchWithScore(String question, int topN) {
        return rankedCandidates(question, topN, "VECTOR_SEARCH_DEBUG")
                .map(candidates -> candidates.stream()
                        .map(candidate -> new KnowledgeVectorSearchResponse(
                                candidate.knowledgeBase().getId(),
                                candidate.knowledgeBase().getTopic(),
                                candidate.knowledgeBase().getContent(),
                                candidate.knowledgeBase().getKeywords(),
                                candidate.knowledgeBase().getMetadata(),
                                candidate.knowledgeBase().getVersion(),
                                candidate.vectorScore(),
                                candidate.finalScore(),
                                candidate.matchedKeywords(),
                                candidate.reasons()
                        ))
                        .toList())
                .doOnSuccess(results ->
                        log.info("[VECTOR_SEARCH_DEBUG] resultCount={} topics={}",
                                results.size(),
                                results.stream().map(KnowledgeVectorSearchResponse::topic).toList())
                );
    }

    private Mono<List<KnowledgeSearchCandidate>> rankedCandidates(String question, int topN, String logTag) {
        return Mono.fromCallable(() -> {
                    String expandedQuestion = queryExpansionService.expand(question);
                    log.info("[{}] expandedQuestionLength={} topN={}", logTag, expandedQuestion.length(), topN);
                    return embeddingService.embed(expandedQuestion);
                })
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(questionVector ->
                        knowledgeBaseRepository.findAll()
                                .filter(kb -> kb.getEmbedding() != null && !kb.getEmbedding().isEmpty())
                                .collectList()
                                .map(all -> knowledgeReranker.rank(question, questionVector, latestDocuments(all), topN))
                );
    }

    public Flux<KnowledgeBaseResponse> textSearch(String searchText) {
        return knowledgeBaseRepository.textSearch(searchText)
                .map(KnowledgeBaseResponse::from);
    }

    public Flux<KnowledgeBaseResponse> searchByKeywords(List<String> keywords) {
        return knowledgeBaseRepository.searchByKeywords(keywords)
                .map(KnowledgeBaseResponse::from);
    }

    public Mono<KnowledgeBaseResponse> findLatestByTopic(String topic) {
        return knowledgeBaseRepository.findLatestByTopic(topic)
                .map(KnowledgeBaseResponse::from);
    }

    public Flux<KnowledgeBaseResponse> findAll() {
        return knowledgeBaseRepository.findAll()
                .map(KnowledgeBaseResponse::from);
    }

    private List<KnowledgeBase> latestDocuments(List<KnowledgeBase> documents) {
        return documents.stream()
                .collect(Collectors.toMap(
                        KnowledgeBase::getTopic,
                        Function.identity(),
                        (a, b) -> a.getVersion() >= b.getVersion() ? a : b
                ))
                .values()
                .stream()
                .toList();
    }
}