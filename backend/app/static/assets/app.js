const API = "/api/v1";
const PAGE_SIZE = 20;
const state = { token: null, editingId: null, offset: 0, total: 0 };

const $ = (selector) => document.querySelector(selector);
const authPanel = $("#auth-panel");
const plannerPanel = $("#planner-panel");
const authForm = $("#auth-form");
const taskForm = $("#task-form");
const taskList = $("#task-list");

function showMessage(target, message, isError = false) {
  target.textContent = message;
  target.classList.toggle("error", isError);
  target.hidden = !message;
}

function showAuthenticatedUser(user) {
  authPanel.hidden = true;
  plannerPanel.hidden = false;
  $("#logout-button").hidden = false;
  $("#account-label").textContent = `${user.email} · ${user.role}`;
  loadTasks();
}

function showSignedOut() {
  state.token = null;
  state.editingId = null;
  plannerPanel.hidden = true;
  authPanel.hidden = false;
  $("#logout-button").hidden = true;
  taskForm.reset();
  taskList.replaceChildren();
}

async function request(path, options = {}) {
  const headers = new Headers(options.headers ?? {});
  if (state.token) headers.set("Authorization", `Bearer ${state.token}`);
  let body = options.body;
  if (body !== undefined && !(body instanceof URLSearchParams)) {
    headers.set("Content-Type", "application/json");
    body = JSON.stringify(body);
  } else if (body instanceof URLSearchParams) {
    headers.set("Content-Type", "application/x-www-form-urlencoded");
  }
  const response = await fetch(`${API}${path}`, { ...options, headers, body });
  if (response.status === 401 && state.token) {
    showSignedOut();
    showMessage($("#auth-message"), "Сеанс завершён. Войдите снова.", true);
  }
  if (response.status === 204) return null;
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof payload.detail === "string" ? payload.detail : "Проверьте данные и повторите запрос.";
    throw new Error(detail);
  }
  return payload;
}

async function finishLogin(email, password) {
  const form = new URLSearchParams({ username: email, password });
  const token = await request("/auth/token", { method: "POST", body: form });
  state.token = token.access_token;
  const user = await request("/auth/me");
  showAuthenticatedUser(user);
}

$("#auth-mode-button").addEventListener("click", () => {
  const isLogin = authForm.dataset.mode === "login";
  authForm.dataset.mode = isLogin ? "register" : "login";
  $("#auth-title").textContent = isLogin ? "Создать аккаунт" : "Войти в планировщик";
  $("#auth-submit").textContent = isLogin ? "Зарегистрироваться" : "Войти";
  $("#auth-mode-button").textContent = isLogin ? "Войти" : "Зарегистрироваться";
  $("#auth-switch-copy").textContent = isLogin ? "Уже есть аккаунт?" : "Нет аккаунта?";
  $("#auth-password").autocomplete = isLogin ? "current-password" : "new-password";
  showMessage($("#auth-message"), "");
});

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = $("#auth-submit");
  button.disabled = true;
  const formData = new FormData(authForm);
  const email = String(formData.get("email")).trim();
  const password = String(formData.get("password"));
  try {
    if (authForm.dataset.mode === "register") {
      await request("/auth/register", { method: "POST", body: { email, password } });
    }
    await finishLogin(email, password);
    showMessage($("#task-message"), "Вы вошли в аккаунт.");
  } catch (error) {
    showMessage($("#auth-message"), error.message, true);
  } finally {
    button.disabled = false;
  }
});

function dateForInput(value) {
  if (!value) return "";
  const date = new Date(value);
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

function clearEditor() {
  state.editingId = null;
  taskForm.reset();
  $("#form-title").textContent = "Новая задача";
  $("#task-submit").textContent = "Добавить задачу";
  $("#cancel-edit").hidden = true;
}

taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = $("#task-submit");
  button.disabled = true;
  const data = new FormData(taskForm);
  const dueValue = String(data.get("due_at") ?? "");
  const payload = {
    title: String(data.get("title")).trim(),
    description: String(data.get("description")).trim() || null,
    due_at: dueValue ? new Date(dueValue).toISOString() : null,
    priority: data.get("priority"),
    tags: String(data.get("tags")).split(",").map((tag) => tag.trim()).filter(Boolean),
  };
  try {
    if (state.editingId) {
      await request(`/tasks/${state.editingId}`, { method: "PATCH", body: payload });
      showMessage($("#task-message"), "Изменения сохранены.");
    } else {
      await request("/tasks", { method: "POST", body: payload });
      showMessage($("#task-message"), "Задача добавлена.");
      state.offset = 0;
    }
    clearEditor();
    await loadTasks();
  } catch (error) {
    showMessage($("#task-message"), error.message, true);
  } finally {
    button.disabled = false;
  }
});

$("#cancel-edit").addEventListener("click", clearEditor);
$("#logout-button").addEventListener("click", () => {
  showSignedOut();
  showMessage($("#auth-message"), "Вы вышли из аккаунта.");
});

function appendText(parent, tagName, className, text) {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  element.textContent = text;
  parent.append(element);
  return element;
}

function editTask(task) {
  state.editingId = task.id;
  $("#form-title").textContent = "Редактировать задачу";
  $("#task-submit").textContent = "Сохранить изменения";
  $("#cancel-edit").hidden = false;
  $("#task-title").value = task.title;
  $("#task-description").value = task.description ?? "";
  $("#task-due").value = dateForInput(task.due_at);
  $("#task-priority").value = task.priority;
  $("#task-tags").value = task.tags.map((tag) => tag.name).join(", ");
  $("#task-title").focus();
}

function renderTasks(tasks) {
  taskList.replaceChildren();
  $("#empty-state").hidden = tasks.length !== 0;
  for (const task of tasks) {
    const item = document.createElement("li");
    item.className = "task-item";
    const main = document.createElement("div");
    main.className = "task-main";
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = task.status === "done";
    checkbox.setAttribute("aria-label", `Отметить задачу «${task.title}» выполненной`);
    checkbox.addEventListener("change", async () => {
      const status = checkbox.checked ? "done" : "todo";
      try {
        await request(`/tasks/${task.id}`, { method: "PATCH", body: { status } });
        await loadTasks();
      } catch (error) {
        checkbox.checked = !checkbox.checked;
        showMessage($("#task-message"), error.message, true);
      }
    });
    const content = document.createElement("div");
    content.className = "task-content";
    const title = appendText(content, "h4", "task-title", task.title);
    if (task.status === "done") title.classList.add("done");
    const statusLabel = { todo: "К выполнению", in_progress: "В процессе", done: "Выполнено" }[task.status];
    const priorityLabel = { low: "Низкий", normal: "Обычный", high: "Высокий" }[task.priority];
    appendText(content, "p", "task-meta", `${statusLabel} · Приоритет: ${priorityLabel}${task.due_at ? ` · Срок: ${new Date(task.due_at).toLocaleString("ru-RU")}` : ""}`);
    if (task.description) appendText(content, "p", "task-description", task.description);
    if (task.tags.length) {
      const tags = document.createElement("div");
      tags.className = "tag-list";
      tags.setAttribute("aria-label", "Метки");
      for (const tag of task.tags) appendText(tags, "span", "tag", tag.name);
      content.append(tags);
    }
    main.append(checkbox, content);
    item.append(main);
    const actions = document.createElement("div");
    actions.className = "task-actions";
    const edit = appendText(actions, "button", "button button-quiet", "Изменить");
    edit.type = "button";
    edit.addEventListener("click", () => editTask(task));
    const remove = appendText(actions, "button", "button button-quiet", "Удалить");
    remove.type = "button";
    remove.addEventListener("click", async () => {
      if (!window.confirm(`Удалить задачу «${task.title}»?`)) return;
      try {
        await request(`/tasks/${task.id}`, { method: "DELETE" });
        if (state.offset > 0 && state.offset >= state.total - 1) state.offset -= PAGE_SIZE;
        showMessage($("#task-message"), "Задача удалена.");
        await loadTasks();
      } catch (error) {
        showMessage($("#task-message"), error.message, true);
      }
    });
    item.append(actions);
    taskList.append(item);
  }
}

async function loadTasks() {
  const params = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(state.offset) });
  for (const name of ["status", "priority", "search"]) {
    const value = $(`#filter-${name}`).value.trim();
    if (value) params.set(name, value);
  }
  try {
    const page = await request(`/tasks?${params.toString()}`);
    state.total = page.total;
    renderTasks(page.items);
    $("#task-count").textContent = `Задач: ${page.total}`;
    const currentPage = page.total === 0 ? 0 : Math.floor(page.offset / page.limit) + 1;
    const pageCount = Math.ceil(page.total / page.limit);
    $("#page-label").textContent = pageCount ? `Страница ${currentPage} из ${pageCount}` : "Нет страниц";
    $("#previous-page").disabled = page.offset === 0;
    $("#next-page").disabled = page.offset + page.limit >= page.total;
  } catch (error) {
    if (state.token) showMessage($("#task-message"), error.message, true);
  }
}

$("#filter-form").addEventListener("submit", (event) => {
  event.preventDefault();
  state.offset = 0;
  loadTasks();
});
$("#previous-page").addEventListener("click", () => {
  state.offset = Math.max(0, state.offset - PAGE_SIZE);
  loadTasks();
});
$("#next-page").addEventListener("click", () => {
  if (state.offset + PAGE_SIZE < state.total) state.offset += PAGE_SIZE;
  loadTasks();
});
