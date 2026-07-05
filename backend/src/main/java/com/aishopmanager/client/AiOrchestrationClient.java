package com.aishopmanager.client;

import com.aishopmanager.dto.request.PromptRequest;
import com.aishopmanager.dto.response.PromptInterpretationDto;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class AiOrchestrationClient {

    private final RestClient restClient;

    public AiOrchestrationClient(
            RestClient.Builder restClientBuilder,
            @Value("${ai-service.base-url:http://localhost:8000}") String baseUrl) {
        this.restClient = restClientBuilder.baseUrl(baseUrl).build();
    }

    public PromptInterpretationDto interpret(PromptRequest request) {
        return restClient.post()
                .uri("/v1/prompt/interpret")
                .body(request)
                .retrieve()
                .body(PromptInterpretationDto.class);
    }
}
