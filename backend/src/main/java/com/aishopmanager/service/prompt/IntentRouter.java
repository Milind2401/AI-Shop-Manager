package com.aishopmanager.service.prompt;

import com.aishopmanager.dto.response.PromptInterpretationDto;
import com.aishopmanager.dto.response.PromptResultDto;
import com.aishopmanager.handler.IntentHandler;
import java.util.List;
import org.springframework.stereotype.Component;

@Component
public class IntentRouter {

    private final List<IntentHandler> handlers;

    public IntentRouter(List<IntentHandler> handlers) {
        this.handlers = handlers;
    }

    public PromptResultDto route(PromptInterpretationDto interpretation) {
        if ("CLARIFY".equals(interpretation.intent())) {
            return PromptResultDto.clarify(interpretation.clarificationQuestion());
        }
        if ("UNKNOWN".equals(interpretation.intent())) {
            return PromptResultDto.pending("Could not understand the request.");
        }

        return handlers.stream()
                .filter(h -> h.supports(interpretation.intent()))
                .findFirst()
                .map(h -> h.handle(interpretation))
                .orElse(PromptResultDto.pending("No handler for intent: " + interpretation.intent()));
    }
}
