package com.example.olca.coding.web;

import com.example.olca.coding.core.CodingRunResult;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import reactor.core.publisher.Mono;

@RestController
@RequestMapping("/api/coding")
@RequiredArgsConstructor
public class CodingRunController {

    private final CodingRunService codingRunService;

    @PostMapping("/runs")
    public Mono<CodingRunResult> run(@RequestBody CodingRunRequest request) {
        return codingRunService.run(request);
    }
}
