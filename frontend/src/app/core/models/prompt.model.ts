export interface PromptRequest {
  prompt: string;
  shopId?: string;
  locale?: string;
}

export interface PromptResult {
  status: 'SUCCESS' | 'PENDING' | 'CLARIFY';
  message: string;
  intent?: string;
  data?: Record<string, unknown>;
}
