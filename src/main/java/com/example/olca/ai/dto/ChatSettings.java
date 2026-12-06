package com.example.olca.ai.dto;

import lombok.Builder;

@Builder
public record ChatSettings(
        int maxPastMessages,
        int minWordLength
) {
}
