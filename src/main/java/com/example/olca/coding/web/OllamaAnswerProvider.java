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
        return client.prompt()
                .options(OllamaChatOptions.builder()
                        .numPredict(MAX_ANSWER_TOKENS)
                        .temperature(0.0))
                .system(request.systemPrompt())
                .user(request.userPrompt())
                .call()
                .content();
    }
}
