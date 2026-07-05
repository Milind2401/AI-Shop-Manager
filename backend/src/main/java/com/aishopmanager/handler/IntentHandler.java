package com.aishopmanager.handler;

import com.aishopmanager.dto.response.PromptInterpretationDto;
import com.aishopmanager.dto.response.PromptResultDto;

/**
 * Handles a specific intent namespace (e.g. INVENTORY.*, SALES.*).
 * Registered with {@link com.aishopmanager.service.prompt.IntentRouter}.
 */
public interface IntentHandler {

    boolean supports(String intent);

    PromptResultDto handle(PromptInterpretationDto interpretation);
}
