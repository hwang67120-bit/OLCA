package com.example.olca.coding.web;

import com.example.olca.coding.core.CodingRunResult;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import reactor.core.publisher.Mono;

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

    /**
     * 바탕화면 펫(scripts/pet/olca_pet.py)이 주기적으로 읽는다. since 이후에 생긴 이벤트만 돌려준다.
     */
    @GetMapping("/progress")
    public CodingRunMonitor.Snapshot progress(@RequestParam(defaultValue = "0") long since) {
        return monitor.since(since);
    }
}
