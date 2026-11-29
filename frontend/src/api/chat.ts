import { apiFetch } from "./client";
import type { AgentMessage, ChatResponse } from "../types";

/**
 * TODO: call POST /v1/chat with { message } using apiFetch().
 */
export async function sendChatMessage(
  message: string,
  messageHistory: AgentMessage[] = [],
): Promise<ChatResponse> {
  return apiFetch<ChatResponse>("/v1/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      message_history: messageHistory,
    }),
  });
}
