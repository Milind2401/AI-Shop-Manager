package com.aishopmanager.dto.response;

import java.util.Map;

public record PromptResultDto(
        String status,
        String message,
        String intent,
        Map<String, Object> data
) {
    public static PromptResultDto success(String message, String intent, Map<String, Object> data) {
        return new PromptResultDto("SUCCESS", message, intent, data);
    }

    public static PromptResultDto pending(String message) {
        return new PromptResultDto("PENDING", message, null, null);
    }

    public static PromptResultDto clarify(String question) {
        return new PromptResultDto("CLARIFY", question, null, null);
    }
}
