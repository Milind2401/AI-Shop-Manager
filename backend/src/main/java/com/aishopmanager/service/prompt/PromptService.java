package com.aishopmanager.service.prompt;

import com.aishopmanager.client.AiOrchestrationClient;
import com.aishopmanager.dto.request.PromptRequest;
import com.aishopmanager.dto.response.PromptResultDto;
import org.springframework.stereotype.Service;

@Service
public class PromptService {

    private final AiOrchestrationClient aiClient;
    private final IntentRouter intentRouter;

    public PromptService(AiOrchestrationClient aiClient, IntentRouter intentRouter) {
        this.aiClient = aiClient;
        this.intentRouter = intentRouter;
    }

    public PromptResultDto process(PromptRequest request) {
        var interpretation = aiClient.interpret(request);
        return intentRouter.route(interpretation);
    }
}
