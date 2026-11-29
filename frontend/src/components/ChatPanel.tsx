import type { Task, AgentMessage } from "../types";
import { useState, type FormEvent } from "react";
import { sendChatMessage } from "../api/chat";

interface ChatPanelProps {
  onTaskCreated: (task: Task) => void;
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

function cleanMessage(content: string): string {
  return content.replace(/\\?\*\\?\*/g, "");
}

/**
 * TODO: chat with the AI agent.
 * - Keep the conversation history in state (user messages + agent replies)
 * - Send the message with sendChatMessage() and show a "pensando..." state
 * - Show the agent's reply
 * - If the response contains created_task, call onTaskCreated(task)
 * - Handle errors (e.g. LLM unavailable) with a friendly message
 */

export default function ChatPanel({ onTaskCreated }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [messageHistory, setMessageHistory] = useState<AgentMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading) return;

    setMessages((current) => [...current, { role: "user", content: message }]);
    setInput("");
    setLoading(true);

    try {
      const response = await sendChatMessage(message, messageHistory);

      setMessageHistory(response.message_history);

      setMessages((current) => [
        ...current,
        { role: "assistant", content: response.reply },
      ]);

      if (response.created_task) {
        onTaskCreated(response.created_task);
      }
    } catch (error) {
      const errorMessage =
        error instanceof Error
          ? error.message
          : "Não foi possível comunicar com o assistente.";

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: `Desculpe, ocorreu um erro: ${errorMessage}. Tente novamente.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <aside className="card chat-panel">
      <div className="panel-heading">
        <div className="panel-icon chat-icon">✦</div>

        <div>
          <h2>Assistente IA</h2>
          <p className="muted">Seu apoio inteligente na gestão de tarefas</p>
        </div>
      </div>

      <div className="chat-introduction">
        <p>
          Olá! Posso ajudar você a organizar suas atividades e cadastrar tarefas
          por meio de comandos em linguagem natural.
        </p>

        <div className="chat-example">
          <strong>Exemplo de solicitação</strong>
          <p>
            "Cadastre uma tarefa urgente chamada Revisar relatório financeiro
            para o departamento Comercial."
          </p>
        </div>
      </div>

      <div className="chat-messages" aria-live="polite">
        {messages.length === 0 && (
          <p className="chat-empty muted">
            Sua conversa com o assistente aparecerá aqui.
          </p>
        )}

        {messages.map((message, index) => (
          <div key={index} className={`chat-message ${message.role}`}>
            <strong>
              {message.role === "user" ? "Você" : "Assistente IA"}
            </strong>
            <p>{cleanMessage(message.content)}</p>
          </div>
        ))}

        {loading && (
          <p className="muted chat-loading" role="status">
            Assistente IA está pensando...
          </p>
        )}
      </div>

      <form onSubmit={handleSubmit} className="chat-form">
        <input
          type="text"
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Digite sua mensagem..."
          disabled={loading}
          aria-label="Mensagem para o assistente"
        />

        <button
          className="button-primary chat-send"
          type="submit"
          disabled={loading || !input.trim()}
        >
          {loading ? "Enviando..." : "Enviar"}
        </button>
      </form>
    </aside>
  );
}
