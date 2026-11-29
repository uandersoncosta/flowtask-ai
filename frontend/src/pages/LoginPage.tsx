import { useState, type FormEvent } from "react";
import { login } from "../api/auth";
import { ApiError } from "../api/client";

interface LoginPageProps {
  onLogin: () => void;
}

/**
 * TODO:
 * - Call login(email, password) on submit
 * - Show a loading state while the request is in progress
 * - Show an error message on invalid credentials (ApiError with status 401)
 * - Call onLogin() on success
 */
export default function LoginPage({ onLogin }: LoginPageProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await login(email.trim(), password);
      onLogin();
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setError("E-mail ou senha inválidos. Verifique suas credenciais.");
      } else {
        setError(
          err instanceof Error
            ? err.message
            : "Não foi possível realizar o login. Tente novamente.",
        );
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container narrow">
      <h1>Entrar</h1>

      <form onSubmit={handleSubmit} className="stack">
        <label htmlFor="login-email">E-mail</label>
        <input
          id="login-email"
          type="email"
          placeholder="E-mail"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          autoComplete="email"
          required
          disabled={loading}
        />

        <label htmlFor="login-password">Senha</label>
        <input
          id="login-password"
          type="password"
          placeholder="Senha"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          autoComplete="current-password"
          required
          disabled={loading}
        />

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        <button type="submit" disabled={loading}>
          {loading ? "Entrando..." : "Entrar"}
        </button>
      </form>
    </main>
  );
}