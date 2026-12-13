package com.example.olca.coding.cli;

import com.example.olca.coding.core.AnswerProvider;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.Test;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.assertj.core.api.Assertions.*;

class LiveAnswerTest {
    @Test
    void receivesBeforeCompletionAndKeepsMetadata() throws Exception {
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        var seen = new CountDownLatch(1);
        var early = new AtomicBoolean();
        server.createContext("/api/chat", exchange -> {
            try (exchange) {
                exchange.sendResponseHeaders(200, 0);
                var output = exchange.getResponseBody();
                output.write("{\"message\":{\"content\":\"첫\"},\"done\":false}\n".getBytes(StandardCharsets.UTF_8));
                output.flush();
                try {
                    early.set(seen.await(4, TimeUnit.SECONDS));
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
                output.write(("{\"message\":{\"content\":\" 줄\\n\"},\"done\":true,"
                        + "\"done_reason\":\"stop\",\"eval_count\":2}\n").getBytes(StandardCharsets.UTF_8));
            }
        });
        server.start();
        try {
            var model = new OllamaHttpModel("http://127.0.0.1:" + server.getAddress().getPort(),
                    "test", Duration.ofSeconds(10));
            var received = new StringBuilder();
            model.onAnswerChunk((number, delta) -> {
                assertThat(number).isEqualTo(2);
                received.append(delta);
                seen.countDown();
            });
            assertThat(model.answer(new AnswerProvider.AnswerRequest(2, "", ""))).isEqualTo("첫 줄\n");
            assertThat(early).isTrue();
            assertThat(received.toString()).isEqualTo("첫 줄\n");
            assertThat(model.sentRequests().getFirst().get("response").toString()).contains("evalCount=2", "doneReason=stop");
        } finally {
            server.stop(0);
        }
    }
}
