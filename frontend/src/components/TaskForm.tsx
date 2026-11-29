import { useState, type FormEvent } from "react";
import { createTask } from "../api/tasks";
import { ApiError } from "../api/client";
import type { Task, TaskCreate, TaskPriority } from "../types";

interface TaskFormProps {
  onCreated: (task: Task) => void;
}

/**
 * TODO: form to create a task.
 * - Fields: title, description (optional), priority (select), department
 * - Call createTask() on submit, then onCreated(task) and clear the form
 * - Show validation errors returned by the API (422)
 */

export default function TaskForm({ onCreated }: TaskFormProps) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState<TaskPriority>("medium");
  const [department, setDepartment] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    const data: TaskCreate = {
      title: title.trim(),
      description: description.trim() || null,
      priority,
      department: department.trim(),
    };

    if (data.title.length < 3) {
      setError("O título deve ter pelo menos 3 caracteres.");
      return;
    }

    if (data.title.length > 200) {
      setError("O título deve ter no máximo 200 caracteres.");
      return;
    }

    if (!data.department) {
      setError("Informe o departamento responsável.");
      return;
    }

    setLoading(true);

    try {
      const task = await createTask(data);

      onCreated(task);

      setTitle("");
      setDescription("");
      setPriority("medium");
      setDepartment("");
    } catch (err) {
      if (err instanceof ApiError && err.status === 422) {
        setError(
          "Os dados informados são inválidos. Confira os campos e tente novamente.",
        );
      } else {
        setError(
          err instanceof Error
            ? err.message
            : "Não foi possível cadastrar a tarefa. Tente novamente.",
        );
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card task-form-card">
      <div className="panel-heading">
        <div className="panel-icon">+</div>

        <div>
          <h2>Nova tarefa</h2>
          <p className="muted">
            Adicione uma nova demanda ao seu fluxo de trabalho
          </p>
        </div>
      </div>

      <form className="task-form" onSubmit={handleSubmit}>
        <div className="form-field">
          <label htmlFor="task-title">Título</label>
          <input
            id="task-title"
            type="text"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Digite o título da tarefa"
            minLength={3}
            maxLength={200}
            required
            disabled={loading}
          />
        </div>

        <div className="form-field">
          <label htmlFor="task-description">
            Descrição <span className="muted">(opcional)</span>
          </label>
          <textarea
            id="task-description"
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Descreva os detalhes da tarefa"
            disabled={loading}
          />
        </div>

        <div className="form-fields-row">
          <div className="form-field">
            <label htmlFor="task-priority">Prioridade</label>
            <select
              id="task-priority"
              value={priority}
              onChange={(event) =>
                setPriority(event.target.value as TaskPriority)
              }
              disabled={loading}
            >
              <option value="low">Baixa</option>
              <option value="medium">Média</option>
              <option value="high">Alta</option>
              <option value="urgent">Urgente</option>
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="task-department">Departamento</label>
            <input
              id="task-department"
              type="text"
              value={department}
              onChange={(event) => setDepartment(event.target.value)}
              placeholder="Ex.: Comercial"
              maxLength={100}
              required
              disabled={loading}
            />
          </div>
        </div>

        {error && (
          <p className="error form-error" role="alert">
            {error}
          </p>
        )}

        <button className="button-primary" type="submit" disabled={loading}>
          {loading ? "Cadastrando..." : "+  Cadastrar tarefa"}
        </button>
      </form>
    </section>
  );
}