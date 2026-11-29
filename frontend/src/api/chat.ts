import { apiFetch } from "./client";
import type { ChatResponse } from "../types";

/**
 * TODO: call POST /v1/chat with { message } using apiFetch().
 */
export async function sendChatMessage(message: string): Promise<ChatResponse> {
  return apiFetch<ChatResponse>("/v1/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}
