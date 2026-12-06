package com.example.olca.coding.web;

import com.example.olca.coding.core.RunProgressListener;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;

/**
 * 최근 실행 진행 상황을 메모리에 보관해 화면(펫)이 주기적으로 읽어 가게 한다.
 * 서버를 다시 띄우면 비워진다. 판정 근거는 coding-runs 폴더의 증적이다.
 */
@Component
public class CodingRunMonitor implements RunProgressListener {

    private static final int MAX_EVENTS = 300;

    public record ProgressEvent(long seq, String time, String runId, String taskId, Phase phase, int attempt,
                                String message) {
    }

    public record Snapshot(long latestSeq, List<ProgressEvent> events) {
    }

    private final Deque<ProgressEvent> events = new ArrayDeque<>();
    private long nextSeq = 1;

    @Override
    public synchronized void onProgress(String runId, String taskId, Phase phase, int attempt, String message) {
        events.addLast(new ProgressEvent(nextSeq++, Instant.now().toString(), runId, taskId, phase, attempt, message));
        while (events.size() > MAX_EVENTS) {
            events.removeFirst();
        }
    }

    public synchronized Snapshot since(long seq) {
        return new Snapshot(nextSeq - 1, events.stream().filter(event -> event.seq() > seq).toList());
    }
}
