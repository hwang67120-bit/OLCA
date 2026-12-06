package com.example.olca.chat.service;

import com.example.olca.chat.domain.ChatMessage;
import com.example.olca.chat.domain.ChatTag;
import com.example.olca.tag.domain.Tag;
import com.example.olca.chat.repository.ChatTagRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class ChatTagService {

    private final ChatTagRepository chatTagRepository;

    @Transactional
    public void link(ChatMessage chatMessage, Tag tag) {
        ChatTag chatTag = ChatTag.builder()
                .chatMessage(chatMessage)
                .tag(tag)
                .build();
        chatTagRepository.save(chatTag);
    }

    @Transactional
    public void linkMultiple(ChatMessage chatMessage, List<Tag> tags) {
        for (Tag tag : tags) {
            ChatTag chatTag = ChatTag.builder()
                    .chatMessage(chatMessage)
                    .tag(tag)
                    .build();
            chatTagRepository.save(chatTag);
        }
    }

    public List<ChatMessage> findByTag(Tag tag) {
        return chatTagRepository.findByTag(tag)
                .stream()
                .map(ChatTag::getChatMessage)
                .distinct()
                .toList();
    }

    @Transactional
    public void deleteByMessage(ChatMessage chatMessage) {
        chatTagRepository.deleteByChatMessage(chatMessage);
    }
}
