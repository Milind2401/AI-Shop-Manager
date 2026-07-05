package com.aishopmanager.handler.sales;

import com.aishopmanager.dto.response.PromptInterpretationDto;
import com.aishopmanager.dto.response.PromptResultDto;
import com.aishopmanager.handler.IntentHandler;
import org.springframework.stereotype.Component;

@Component
public class SalesIntentHandler implements IntentHandler {

    @Override
    public boolean supports(String intent) {
        return intent != null && intent.startsWith("SALES.");
    }

    @Override
    public PromptResultDto handle(PromptInterpretationDto interpretation) {
        return PromptResultDto.pending("Sales handler not implemented yet.");
    }
}
