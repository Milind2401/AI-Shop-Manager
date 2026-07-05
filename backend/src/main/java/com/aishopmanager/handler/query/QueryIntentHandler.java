package com.aishopmanager.handler.query;

import com.aishopmanager.dto.response.PromptInterpretationDto;
import com.aishopmanager.dto.response.PromptResultDto;
import com.aishopmanager.handler.IntentHandler;
import org.springframework.stereotype.Component;

@Component
public class QueryIntentHandler implements IntentHandler {

    @Override
    public boolean supports(String intent) {
        return intent != null && intent.endsWith(".QUERY");
    }

    @Override
    public PromptResultDto handle(PromptInterpretationDto interpretation) {
        return PromptResultDto.pending("Query handler not implemented yet.");
    }
}
