import { useCallback, useEffect, useState } from "react";
import { getCurrentUser } from "../api/auth";
import { listTasks } from "../api/tasks";
import { ApiError } from "../api/client";
import ChatPanel from "../components/ChatPanel";
import TaskAssistantPanel from "../components/TaskAssistantPanel";
import TaskForm from "../components/TaskForm";
import TaskList from "../components/TaskList";
import type { Task, User } from "../types";

interface TasksPageProps {
  onLogout: () => void;
}

/**
 * Main page: task list + creation form + AI chat.
 *
 * TODO:
 * - Load the user's tasks from the API when the page opens (listTasks)
 * - Keep the tasks in state and handle loading / error states
 * - Refresh (or update) the list when:
 *     * a task is created through the form
 *     * a task is updated/deleted in the list
 *     * the AI chat creates a task (ChatResponse.created_task)
 * - If the API returns 401 (expired token), log the user out
 * - Keep the task selected for AI help in state and show TaskAssistantPanel
 */

export default function TasksPage({ onLogout }: TasksPageProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [assistedTask, setAssistedTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchInitialTasks() {
      try {
        const result = await listTasks();

        if (!cancelled) {
          setTasks(result);
        }
      } catch (err) {
        if (cancelled) return;

        if (err instanceof ApiError && err.status === 401) {
          onLogout();
          return;
        }

        setError("Não foi possível carregar suas tarefas. Tente novamente.");
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void fetchInitialTasks();

    return () => {
      cancelled = true;
    };
  }, [onLogout]);

  useEffect(() => {
    let cancelled = false;

    async function fetchUser() {
      try {
        const user = await getCurrentUser();

        if (!cancelled) {
          setCurrentUser(user);
        }
      } catch (err) {
        if (cancelled) return;

        if (err instanceof ApiError && err.status === 401) {
          onLogout();
        }
      }
    }

    void fetchUser();

    return () => {
      cancelled = true;
    };
  }, [onLogout]);

  const loadTasks = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await listTasks();
      setTasks(result);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        onLogout();
        return;
      }

      setError("Não foi possível carregar suas tarefas. Tente novamente.");
    } finally {
      setLoading(false);
    }
  }, [onLogout]);

  function handleTaskCreated(task: Task) {
    setTasks((current) => [task, ...current]);
  }

  function handleAssist(task: Task) {
    setAssistedTask(task);
  }

  return (
    <main className="container tasks-page">
      <header className="app-header">
        <div className="brand">
          <div className="brand-icon" aria-hidden="true">
            ✓
          </div>

          <div>
            <h1>Minhas Tarefas</h1>
            <p className="muted">Gestão ágil com inteligência integrada</p>
          </div>
        </div>

        <div className="header-actions">
          {currentUser && (
            <span className="user-name">{currentUser.full_name}</span>
          )}

          <button className="button-secondary" type="button" onClick={onLogout}>
            Sair
          </button>
        </div>
      </header>

      <section className="top-grid">
        <TaskForm onCreated={handleTaskCreated} />
        <ChatPanel onTaskCreated={handleTaskCreated} />
      </section>

      <section className="card task-list-section">
        <div className="section-heading">
          <h2>Tarefas</h2>
          <span className="muted">Fluxo operacional consolidado</span>
        </div>

        {loading ? (
          <p className="muted" role="status">
            Carregando tarefas...
          </p>
        ) : error ? (
          <div>
            <p role="alert" className="error">
              {error}
            </p>

            <button type="button" onClick={() => void loadTasks()}>
              Tentar novamente
            </button>
          </div>
        ) : (
          <TaskList
            tasks={tasks}
            onChanged={() => void loadTasks()}
            onAssist={handleAssist}
          />
        )}
      </section>

      {assistedTask && (
        <TaskAssistantPanel
          task={assistedTask}
          onClose={() => setAssistedTask(null)}
        />
      )}
    </main>
  );
}