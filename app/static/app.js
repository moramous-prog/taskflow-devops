const state = {
  filter: "all",
  search: "",
  tasks: [],
};

const PRIORITY_LABELS = {
  low: "Basse",
  medium: "Moyenne",
  high: "Haute",
};

const els = {
  form: document.getElementById("task-form"),
  title: document.getElementById("title"),
  description: document.getElementById("description"),
  priority: document.getElementById("priority"),
  dueDate: document.getElementById("due_date"),
  formError: document.getElementById("form-error"),
  search: document.getElementById("search"),
  list: document.getElementById("task-list"),
  empty: document.getElementById("empty-state"),
  filters: document.querySelectorAll(".filter"),
  statTotal: document.getElementById("stat-total"),
  statTodo: document.getElementById("stat-todo"),
  statDone: document.getElementById("stat-done"),
  statRate: document.getElementById("stat-rate"),
  toast: document.getElementById("toast"),
};

let toastTimer = null;
let searchTimer = null;

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (response.status === 204) {
    return null;
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = data && data.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(", ")
      : detail;
    throw new Error(message || `Erreur HTTP ${response.status}`);
  }
  return data;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatDate(isoDate) {
  if (!isoDate) {
    return "";
  }
  const [year, month, day] = isoDate.split("-");
  return `${day}/${month}/${year}`;
}

function showToast(message, isError = false) {
  els.toast.textContent = message;
  els.toast.classList.toggle("error", isError);
  els.toast.hidden = false;
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => {
    els.toast.hidden = true;
  }, 2800);
}

function showFormError(message) {
  els.formError.textContent = message;
  els.formError.hidden = false;
}

function renderStats(stats) {
  els.statTotal.textContent = stats.total;
  els.statTodo.textContent = stats.todo;
  els.statDone.textContent = stats.done;
  els.statRate.textContent = `${String(stats.completion_rate).replace(".", ",")} %`;
}

function renderTasks() {
  if (state.tasks.length === 0) {
    els.list.innerHTML = "";
    els.empty.hidden = false;
    return;
  }
  els.empty.hidden = true;
  els.list.innerHTML = state.tasks
    .map((task) => {
      const isDone = task.status === "done";
      const description = task.description
        ? `<p class="task-desc">${escapeHtml(task.description)}</p>`
        : "";
      const dueDate = task.due_date
        ? `<span class="meta-item">📅 ${formatDate(task.due_date)}</span>`
        : "";
      return `
        <li class="task ${isDone ? "done" : ""}" data-id="${task.id}">
          <button type="button" class="check" data-action="toggle"
            aria-label="${isDone ? "Rouvrir la tâche" : "Marquer comme terminée"}"
            title="${isDone ? "Rouvrir la tâche" : "Marquer comme terminée"}">${isDone ? "✓" : ""}</button>
          <div class="task-body">
            <div class="task-top">
              <h3 class="task-title">${escapeHtml(task.title)}</h3>
              <span class="badge priority-${task.priority}">${PRIORITY_LABELS[task.priority] ?? task.priority}</span>
            </div>
            ${description}
            <div class="task-meta">
              ${dueDate}
              <span class="meta-item">#${task.id}</span>
            </div>
          </div>
          <button type="button" class="delete" data-action="delete"
            aria-label="Supprimer la tâche" title="Supprimer">🗑</button>
        </li>`;
    })
    .join("");
}

async function refresh() {
  try {
    const params = new URLSearchParams();
    if (state.filter !== "all") {
      params.set("status", state.filter);
    }
    if (state.search.trim()) {
      params.set("search", state.search.trim());
    }
    const query = params.toString();
    const [list, stats] = await Promise.all([
      api(`/api/tasks${query ? `?${query}` : ""}`),
      api("/api/stats"),
    ]);
    state.tasks = list.items;
    renderStats(stats);
    renderTasks();
  } catch (error) {
    showToast(error.message, true);
  }
}

els.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  els.formError.hidden = true;

  const title = els.title.value.trim();
  if (!title) {
    showFormError("Le titre est obligatoire.");
    els.title.focus();
    return;
  }

  const payload = {
    title,
    priority: els.priority.value,
  };
  const description = els.description.value.trim();
  if (description) {
    payload.description = description;
  }
  if (els.dueDate.value) {
    payload.due_date = els.dueDate.value;
  }

  try {
    await api("/api/tasks", { method: "POST", body: JSON.stringify(payload) });
    els.form.reset();
    els.priority.value = "medium";
    showToast("Tâche ajoutée ✓");
    await refresh();
  } catch (error) {
    showFormError(error.message);
  }
});

els.list.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) {
    return;
  }
  const item = button.closest(".task");
  const taskId = Number(item.dataset.id);
  const task = state.tasks.find((candidate) => candidate.id === taskId);
  if (!task) {
    return;
  }

  try {
    if (button.dataset.action === "toggle") {
      const newStatus = task.status === "done" ? "todo" : "done";
      await api(`/api/tasks/${taskId}`, {
        method: "PATCH",
        body: JSON.stringify({ status: newStatus }),
      });
      showToast(newStatus === "done" ? "Tâche terminée ✓" : "Tâche rouverte");
    } else if (button.dataset.action === "delete") {
      await api(`/api/tasks/${taskId}`, { method: "DELETE" });
      showToast("Tâche supprimée");
    }
    await refresh();
  } catch (error) {
    showToast(error.message, true);
  }
});

els.filters.forEach((button) => {
  button.addEventListener("click", () => {
    state.filter = button.dataset.filter;
    els.filters.forEach((candidate) => candidate.classList.toggle("active", candidate === button));
    refresh();
  });
});

els.search.addEventListener("input", () => {
  window.clearTimeout(searchTimer);
  searchTimer = window.setTimeout(() => {
    state.search = els.search.value;
    refresh();
  }, 250);
});

refresh();
