package com.aishopmanager.dto.response;

import java.util.List;
import java.util.Map;

public record PromptInterpretationDto(
        String intent,
        double confidence,
        Map<String, Object> entities,
        List<String> missingFields,
        String clarificationQuestion,
        boolean requiresConfirmation
) {}
