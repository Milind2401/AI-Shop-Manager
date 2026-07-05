package com.aishopmanager.handler.inventory;

import com.aishopmanager.dto.response.PromptInterpretationDto;
import com.aishopmanager.dto.response.PromptResultDto;
import com.aishopmanager.handler.IntentHandler;
import org.springframework.stereotype.Component;

@Component
public class InventoryIntentHandler implements IntentHandler {

    @Override
    public boolean supports(String intent) {
        return intent != null && intent.startsWith("INVENTORY.");
    }

    @Override
    public PromptResultDto handle(PromptInterpretationDto interpretation) {
        // TODO: validate entities and update inventory in PostgreSQL
        return PromptResultDto.pending("Inventory handler not implemented yet.");
    }
}
