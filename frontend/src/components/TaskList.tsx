import { useState } from "react";
import { deleteTask, updateTask } from "../api/tasks";
import type { Task, TaskStatus } from "../types";

interface TaskListProps {
  tasks: Task[];
  onChanged: () => void;
  onAssist: (task: Task) => void;
}

type StatusFilter = "all" | TaskStatus;

const statusLabels: Record<TaskStatus, string> = {
  pending: "Pendente",
  in_progress: "Em andamento",
  completed: "Concluída",
};

const priorityLabels = {
  low: "Baixa",
  medium: "Média",
  high: "Alta",
  urgent: "Urgente",
};

/**
 * TODO: render the user's tasks.
 * - Show title, priority, status and department
 * - Allow changing the status (e.g. a select or a "concluir" button) -> updateTask()
 * - Allow deleting a task -> deleteTask()
 * - Call onChanged() after any change so the page can refresh the list
 * - A "Pedir ajuda à IA" button on each task -> onAssist(task)
 * - Show an empty state when there are no tasks
 * - (Optional) filters by status/priority
 */

export default function TaskList({
  tasks,
  onChanged,
  onAssist,
}: TaskListProps) {
  const [busyTaskId, setBusyTaskId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");

  const filteredTasks =
    statusFilter === "all"
      ? tasks
      : tasks.filter((task) => task.status === statusFilter);

  async function handleStatusChange(task: Task, status: TaskStatus) {
    setBusyTaskId(task.id);
    setError(null);

    try {
      await updateTask(task.id, { status });
      onChanged();
    } catch {
      setError(`Não foi possível atualizar a tarefa "${task.title}".`);
    } finally {
      setBusyTaskId(null);
    }
  }

  async function handleDelete(task: Task) {
    const confirmed = window.confirm(
      `Deseja realmente excluir a tarefa "${task.title}"?`,
    );

    if (!confirmed) return;

    setBusyTaskId(task.id);
    setError(null);

    try {
      await deleteTask(task.id);
      onChanged();
    } catch {
      setError(`Não foi possível excluir a tarefa "${task.title}".`);
    } finally {
      setBusyTaskId(null);
    }
  }

  return (
    <div className="task-list-content">
      <div className="task-filter">
        <label htmlFor="task-status-filter">Filtrar por status</label>

        <select
          id="task-status-filter"
          value={statusFilter}
          onChange={(event) =>
            setStatusFilter(event.target.value as StatusFilter)
          }
        >
          <option value="all">Todas as tarefas</option>
          <option value="pending">Pendentes</option>
          <option value="in_progress">Em andamento</option>
          <option value="completed">Concluídas</option>
        </select>
      </div>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {tasks.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">✓</div>
          <h3>Nenhuma tarefa cadastrada</h3>
          <p className="muted">
            Suas tarefas aparecerão aqui assim que forem cadastradas.
          </p>
        </div>
      ) : filteredTasks.length === 0 ? (
        <div className="empty-state">
          <h3>Nenhuma tarefa encontrada</h3>
          <p className="muted">Não existem tarefas com o status selecionado.</p>
        </div>
      ) : (
        <div className="task-list">
          {filteredTasks.map((task) => {
            const isBusy = busyTaskId === task.id;

            return (
              <article className="task-item" key={task.id}>
                <div className="task-main">
                  <div className="task-title-row">
                    <h3>{task.title}</h3>

                    <span className={`status-badge status-${task.status}`}>
                      {statusLabels[task.status]}
                    </span>
                  </div>

                  {task.description && (
                    <p className="task-description">{task.description}</p>
                  )}

                  <div className="task-metadata">
                    <span>
                      <strong>Departamento:</strong> {task.department}
                    </span>

                    <span>
                      <strong>Prioridade:</strong>{" "}
                      <span className={`priority-${task.priority}`}>
                        {priorityLabels[task.priority]}
                      </span>
                    </span>
                  </div>
                </div>

                <div className="task-actions">
                  <label htmlFor={`status-${task.id}`}>Alterar status</label>

                  <select
                    id={`status-${task.id}`}
                    value={task.status}
                    disabled={isBusy}
                    onChange={(event) =>
                      handleStatusChange(task, event.target.value as TaskStatus)
                    }
                  >
                    <option value="pending">Pendente</option>
                    <option value="in_progress">Em andamento</option>
                    <option value="completed">Concluída</option>
                  </select>

                  <button
                    className="button-primary"
                    type="button"
                    onClick={() => onAssist(task)}
                    disabled={isBusy}
                  >
                    Analisar com IA
                  </button>

                  <button
                    className="button-danger"
                    type="button"
                    onClick={() => void handleDelete(task)}
                    disabled={isBusy}
                  >
                    {isBusy ? "Aguarde..." : "Excluir"}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}