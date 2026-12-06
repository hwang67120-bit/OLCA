package com.example.olca.coding.web;

import com.example.olca.coding.core.AnswerProvider;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.ollama.api.OllamaChatOptions;
import org.springframework.stereotype.Component;

/**
 * OLCA가 쓰는 Ollama 모델에 답안 본문을 요청한다.
 * 대화용 전역 설정(짧은 응답 길이, TTS용 프롬프트)과 섞이지 않게 호출별 옵션을 쓴다.
 */
@Component
public class OllamaAnswerProvider implements AnswerProvider {

    private static final int MAX_ANSWER_TOKENS = 1024;
    private static final int MAX_KEYWORD_TOKENS = 96;

    private final ChatClient client;

    public OllamaAnswerProvider(ChatClient.Builder builder) {
        this.client = builder.build();
    }

    @Override
    public String source(int attempt) {
        return SOURCE_OLCA;
    }

    @Override
    public String answer(AnswerRequest request) {
        return ask(request.systemPrompt(), request.userPrompt(), MAX_ANSWER_TOKENS);
    }

    /** 근거 검색어를 정할 때 쓴다. 답안과 같은 모델, 같은 온도다. */
    public String keywords(String systemPrompt, String userPrompt) {
        return ask(systemPrompt, userPrompt, MAX_KEYWORD_TOKENS);
    }

    private String ask(String systemPrompt, String userPrompt, int maxTokens) {
        return client.prompt()
                .options(OllamaChatOptions.builder()
                        .numPredict(maxTokens)
                        .temperature(0.0)
                        .seed(42))
                .system(systemPrompt)
                .user(userPrompt)
                .call()
                .content();
    }
}
