package com.aishopmanager.dto.request;

import jakarta.validation.constraints.NotBlank;

public record PromptRequest(
        @NotBlank String prompt,
        String shopId,
        String locale
) {}
