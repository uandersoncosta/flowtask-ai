import { useEffect, useState } from "react";
import { getTaskAssistance } from "../api/tasks";
import type { Task, TaskAssistance } from "../types";

interface TaskAssistantPanelProps {
  task: Task;
  onClose: () => void;
}

const complexityLabels = {
  low: "Baixa",
  medium: "Média",
  high: "Alta",
};

const priorityLabels = {
  low: "Baixa",
  medium: "Média",
  high: "Alta",
  urgent: "Urgente",
};

/**
 * TODO: show the AI evaluation of a task and the plan to execute it.
 * - Call getTaskAssistance(task.id) when the panel opens (or when task changes)
 * - Show a loading state: the LLM may take a few seconds
 * - Render the TaskAssistance fields: summary, complexity, estimated hours,
 *   suggested priority (+ reason), ordered steps, risks and clarifying questions
 * - Handle errors (e.g. 503 when the LLM is unavailable) with a friendly message
 * - (Optional) a "Gerar novamente" button and checkboxes to mark steps as done
 *
 * It can be a modal, a drawer or an inline section — your choice.
 */

export default function TaskAssistantPanel({
  task,
  onClose,
}: TaskAssistantPanelProps) {
  const [assistance, setAssistance] = useState<TaskAssistance | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadCount, setReloadCount] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<number[]>([]);

  useEffect(() => {
    let cancelled = false;

    async function loadAssistance() {
      setLoading(true);
      setError(null);
      setAssistance(null);
      setCompletedSteps([]);

      try {
        const result = await getTaskAssistance(task.id);

        if (!cancelled) {
          setAssistance(result);
        }
      } catch {
        if (!cancelled) {
          setError(
            "Não foi possível gerar a análise da tarefa. Verifique sua conexão e tente novamente.",
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void loadAssistance();

    return () => {
      cancelled = true;
    };
  }, [task.id, reloadCount]);

  function toggleStep(index: number) {
    setCompletedSteps((current) =>
      current.includes(index)
        ? current.filter((step) => step !== index)
        : [...current, index],
    );
  }

  return (
    <section className="card assistant-result">
      <header className="assistant-result-header">
        <div className="panel-heading">
          <div className="panel-icon chat-icon">✦</div>

          <div>
            <h2>Análise inteligente da tarefa</h2>
            <p className="muted">{task.title}</p>
          </div>
        </div>

        <button
          className="button-secondary assistant-close"
          type="button"
          onClick={onClose}
        >
          Fechar
        </button>
      </header>

      {loading && (
        <div className="assistant-feedback" role="status">
          <p className="muted">
            A IA está analisando a tarefa. Aguarde alguns instantes...
          </p>
        </div>
      )}

      {error && (
        <div className="assistant-feedback" role="alert">
          <p className="error">{error}</p>

          <button
            className="button-primary"
            type="button"
            onClick={() => setReloadCount((count) => count + 1)}
          >
            Tentar novamente
          </button>
        </div>
      )}

      {assistance && (
        <div className="assistant-content">
          <section className="assistant-summary">
            <h3>Resumo da tarefa</h3>
            <p>{assistance.summary}</p>
          </section>

          <section className="assistant-metrics">
            <div className="metric-card">
              <span className="muted">Complexidade</span>
              <strong>{complexityLabels[assistance.complexity]}</strong>
            </div>

            <div className="metric-card">
              <span className="muted">Tempo estimado</span>
              <strong>{assistance.estimated_hours} horas</strong>
            </div>

            <div className="metric-card">
              <span className="muted">Prioridade sugerida</span>
              <strong>{priorityLabels[assistance.suggested_priority]}</strong>
            </div>
          </section>

          <section className="assistant-section">
            <h3>Justificativa da prioridade</h3>
            <p>{assistance.priority_reason}</p>
          </section>

          <section className="assistant-section">
            <div className="section-heading">
              <h3>Plano de execução</h3>
              <span className="muted">
                {completedSteps.length} de {assistance.steps.length} concluídas
              </span>
            </div>

            {assistance.steps.length > 0 ? (
              <ul className="assistant-steps">
                {assistance.steps.map((step, index) => (
                  <li key={`${task.id}-step-${index}`}>
                    <label className="assistant-step">
                      <input
                        type="checkbox"
                        checked={completedSteps.includes(index)}
                        onChange={() => toggleStep(index)}
                      />
                      <span>{step}</span>
                    </label>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="muted">Nenhuma etapa sugerida.</p>
            )}
          </section>

          <div className="assistant-details-grid">
            <section className="assistant-section">
              <h3>Riscos identificados</h3>

              {assistance.risks.length > 0 ? (
                <ul>
                  {assistance.risks.map((risk, index) => (
                    <li key={`${task.id}-risk-${index}`}>{risk}</li>
                  ))}
                </ul>
              ) : (
                <p className="muted">Nenhum risco identificado.</p>
              )}
            </section>

            <section className="assistant-section">
              <h3>Perguntas para esclarecimento</h3>

              {assistance.clarifying_questions.length > 0 ? (
                <ul>
                  {assistance.clarifying_questions.map((question, index) => (
                    <li key={`${task.id}-question-${index}`}>{question}</li>
                  ))}
                </ul>
              ) : (
                <p className="muted">Nenhuma pergunta adicional.</p>
              )}
            </section>
          </div>

          <button
            className="button-secondary regenerate-button"
            type="button"
            onClick={() => setReloadCount((count) => count + 1)}
            disabled={loading}
          >
            Gerar novamente
          </button>
        </div>
      )}
    </section>
  );
}