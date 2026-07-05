package com.aishopmanager.controller;

import com.aishopmanager.dto.request.PromptRequest;
import com.aishopmanager.dto.response.PromptResultDto;
import com.aishopmanager.service.prompt.PromptService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/prompt")
public class PromptController {

    private final PromptService promptService;

    public PromptController(PromptService promptService) {
        this.promptService = promptService;
    }

    @PostMapping
    public PromptResultDto submit(@Valid @RequestBody PromptRequest request) {
        return promptService.process(request);
    }
}
