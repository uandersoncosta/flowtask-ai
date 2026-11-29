/**
 * TODO: call POST /v1/auth/login with apiFetch<TokenResponse>() and save
 * the token with tokenStorage.set(access_token).
 *
 * If your backend uses OAuth2PasswordRequestForm (form data), send:
 *   body: new URLSearchParams({ username: email, password })
 * If it uses a JSON body, send:
 *   body: JSON.stringify({ email, password })
 */

import { apiFetch, tokenStorage } from "./client";
import type { User } from "../types";

interface TokenResponse {
  access_token: string;
  token_type: string;
}

export async function login(email: string, password: string): Promise<void> {
  const formData = new URLSearchParams({
    username: email,
    password,
  });

  const response = await apiFetch<TokenResponse>("/v1/auth/login", {
    method: "POST",
    body: formData,
  });

  tokenStorage.set(response.access_token);
}

export async function getCurrentUser(): Promise<User> {
  return apiFetch<User>("/v1/auth/me");
}

export function logout(): void {
  tokenStorage.clear();
}

export function isAuthenticated(): boolean {
  return tokenStorage.get() !== null;
}