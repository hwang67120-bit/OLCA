package com.example.olca.coding.web;

import com.example.olca.coding.core.CodingRunArchive;
import com.example.olca.coding.core.CodingRunResult;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import reactor.core.publisher.Mono;

import java.util.List;

@RestController
@RequestMapping("/api/coding")
@RequiredArgsConstructor
public class CodingRunController {

    private final CodingRunService codingRunService;
    private final CodingRunMonitor monitor;

    @PostMapping("/runs")
    public Mono<CodingRunResult> run(@RequestBody CodingRunRequest request) {
        return codingRunService.run(request);
    }

    /** 앱의 과제 선택 목록. */
    @GetMapping("/tasks")
    public Mono<List<CodingRunArchive.TaskSummary>> tasks() {
        return codingRunService.tasks();
    }

    /** 끝난 실행의 결과와 시도별 답안, 실패 내용, 수정 차이. 앱의 결과 화면이 읽는다. */
    @GetMapping("/runs/{runId}")
    public Mono<ResponseEntity<CodingRunArchive.RunDetail>> detail(@PathVariable String runId) {
        return codingRunService.detail(runId)
                .map(ResponseEntity::ok)
                .defaultIfEmpty(ResponseEntity.notFound().build())
                .onErrorReturn(IllegalArgumentException.class, ResponseEntity.badRequest().build());
    }

    /**
     * 바탕화면 펫(scripts/pet/olca_pet.py)이 주기적으로 읽는다. since 이후에 생긴 이벤트만 돌려준다.
     */
    @GetMapping("/progress")
    public CodingRunMonitor.Snapshot progress(@RequestParam(defaultValue = "0") long since) {
        return monitor.since(since);
    }
}
