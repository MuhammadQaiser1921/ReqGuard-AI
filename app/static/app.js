const newChatBtn = document.getElementById("newChatBtn");
const sidebarToggle = document.getElementById("sidebarToggle");
const clearHistoryBtn = document.getElementById("clearHistoryBtn");
const textInput = document.getElementById("textInput");
const submitBtn = document.getElementById("submitBtn");
const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const fileChips = document.getElementById("fileChips");
const dropZone = document.getElementById("dropZone");
const errorBox = document.getElementById("errorBox");
const historyList = document.getElementById("historyList");
const historyCount = document.getElementById("historyCount");
const activeChatLabel = document.getElementById("activeChatLabel");
const downloadPdfBtn = document.getElementById("downloadPdfBtn");
const inputPreview = document.getElementById("inputPreview");
const inputSourceLabel = document.getElementById("inputSourceLabel");

const summaryText = document.getElementById("summaryText");
const statStatements = document.getElementById("statStatements");
const statAmbiguities = document.getElementById("statAmbiguities");
const statConflicts = document.getElementById("statConflicts");

const ambiguityTable = document.getElementById("ambiguityTable");
const conflictTable = document.getElementById("conflictTable");
const statementTable = document.getElementById("statementTable");
const rewriteTable = document.getElementById("rewriteTable");

const SIDEBAR_KEY = "reqguard-sidebar-collapsed";
let chatHistory = [];
let activeChatId = null;
let selectedFiles = [];
const submitDefaultLabel = submitBtn.textContent;

function setSubmitting(isSubmitting) {
  submitBtn.disabled = isSubmitting;
  submitBtn.classList.toggle("is-loading", isSubmitting);
  submitBtn.setAttribute("aria-busy", isSubmitting ? "true" : "false");
  submitBtn.textContent = isSubmitting ? "..." : submitDefaultLabel;
}

function setSidebarCollapsed(collapsed) {
  document.body.classList.toggle("sidebar-collapsed", collapsed);
  sidebarToggle.textContent = collapsed ? "›" : "‹";
  sidebarToggle.setAttribute("aria-label", collapsed ? "Open sidebar" : "Close sidebar");
  localStorage.setItem(SIDEBAR_KEY, collapsed ? "1" : "0");
}

function initializeSidebarState() {
  const stored = localStorage.getItem(SIDEBAR_KEY);
  if (stored === "1") {
    setSidebarCollapsed(true);
    return;
  }

  if (stored === null && window.matchMedia("(max-width: 980px)").matches) {
    setSidebarCollapsed(true);
  }
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function severityBadge(level) {
  const val = (level || "medium").toLowerCase();
  return `<span class="badge ${val}">${val}</span>`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function emptyTable(message) {
  return `<p>${message}</p>`;
}

function normalizeStoredChat(chat) {
  return {
    id: chat.id,
    createdAt: chat.created_at,
    text: chat.input_text || "",
    domain: chat.domain || null,
    fileLabel: Array.isArray(chat.uploaded_files) ? _fileLabelFrom(chat.uploaded_files.map((name) => ({ name }))) : null,
    summary: chat.report?.summary || "",
    stats: chat.report?.stats || { statement_count: 0, ambiguity_count: 0, conflict_count: 0 },
    statements: chat.report?.statements || [],
    ambiguities: chat.report?.ambiguities || [],
    conflicts: chat.report?.conflicts || [],
    improved_requirements: chat.report?.improved_requirements || [],
  };
}

async function refreshHistoryFromServer() {
  const response = await fetch("/chats?limit=20");
  if (!response.ok) {
    throw new Error("Unable to load chat history.");
  }
  const payload = await response.json();
  chatHistory = Array.isArray(payload) ? payload.map(normalizeStoredChat) : [];
}

async function fetchChatById(chatId) {
  const response = await fetch(`/chats/${encodeURIComponent(chatId)}`);
  if (!response.ok) {
    return null;
  }
  return normalizeStoredChat(await response.json());
}

function formatTime(value) {
  return new Intl.DateTimeFormat(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    month: "short",
    day: "numeric",
  }).format(new Date(value));
}

function shorten(value, limit) {
  const text = String(value ?? "").trim();
  if (text.length <= limit) {
    return text;
  }
  return `${text.slice(0, limit - 1)}…`;
}

function getInputPreview(text, fileNameValue) {
  const source = String(text || "").trim();
  if (fileNameValue) {
    if (source) {
      return `${source}\n[PDF: ${fileNameValue}]`;
    }
    return `[PDF: ${fileNameValue}]`;
  }
  return source || "No text input";
}

function getChatTitle(entry) {
  const fileLabel = entry.fileLabel || entry.fileName;
  const base = fileLabel ? `PDF: ${fileLabel}` : shorten(entry.text, 42);
  return base || `Chat ${entry.id}`;
}

function resetResults() {
  activeChatId = null;
  activeChatLabel.textContent = "Draft";
  downloadPdfBtn.disabled = true;
  inputPreview.textContent = "No analysis yet.";
  inputSourceLabel.textContent = "Text input";
  summaryText.textContent = "No analysis yet.";
  statStatements.textContent = "0";
  statAmbiguities.textContent = "0";
  statConflicts.textContent = "0";
  statementTable.innerHTML = emptyTable("No statements extracted yet.");
  ambiguityTable.innerHTML = emptyTable("No ambiguity issues detected.");
  conflictTable.innerHTML = emptyTable("No conflicts detected.");
  rewriteTable.innerHTML = emptyTable("No rewritten requirements available.");
  renderHistory();
}

function renderEntry(entry) {
  const fileLabel = entry.fileLabel || entry.fileName;
  activeChatId = entry.id;
  downloadPdfBtn.disabled = false;
  activeChatLabel.textContent = formatTime(entry.createdAt);
  inputPreview.textContent = getInputPreview(entry.text, fileLabel);
  inputSourceLabel.textContent = fileLabel ? `PDF: ${fileLabel}` : "Text input";
  summaryText.textContent = entry.summary || "No summary returned.";
  statStatements.textContent = String(entry.stats.statement_count);
  statAmbiguities.textContent = String(entry.stats.ambiguity_count);
  statConflicts.textContent = String(entry.stats.conflict_count);
  buildStatementTable(entry.statements);
  buildAmbiguityTable(entry.ambiguities);
  buildConflictTable(entry.conflicts);
  buildRewriteTable(entry.improved_requirements);
  renderHistory();
}

function buildStatementTable(rows) {
  if (!rows || rows.length === 0) {
    statementTable.innerHTML = emptyTable("No statements extracted yet.");
    return;
  }

  const body = rows
    .map(
      (item) => `
      <tr>
        <td>${item.id}</td>
        <td>${escapeHtml(item.text)}</td>
        <td>${escapeHtml(item.requirement_type || "unknown")}</td>
      </tr>`,
    )
    .join("");

  statementTable.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Statement ID</th>
          <th>Original Requirement</th>
          <th>Type</th>
        </tr>
      </thead>
      <tbody>${body}</tbody>
    </table>`;
}

function renderHistory() {
  historyCount.textContent = String(chatHistory.length);

  if (!chatHistory.length) {
    historyList.innerHTML = '<p class="empty-state">No chats yet. Run an analysis to save the first one.</p>';
    return;
  }

  historyList.innerHTML = chatHistory
    .map((entry) => {
      const active = entry.id === activeChatId ? "active" : "";
      return `
        <div class="history-item ${active}" data-chat-id="${entry.id}">
          <button class="history-select" type="button">
            <span class="history-title">${escapeHtml(getChatTitle(entry))}</span>
            <span class="history-meta">${formatTime(entry.createdAt)}</span>
            <span class="history-snippet">${escapeHtml(shorten(entry.summary || entry.text || "", 100))}</span>
          </button>
          <button class="history-delete" type="button">Delete</button>
        </div>`;
    })
    .join("");

  historyList.querySelectorAll(".history-select").forEach((button) => {
    button.addEventListener("click", () => {
      const chatId = button.closest(".history-item")?.getAttribute("data-chat-id");
      const entry = chatHistory.find((item) => item.id === chatId);
      if (entry) {
        renderEntry(entry);
      }
    });
  });

  historyList.querySelectorAll(".history-delete").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        const chatId = button.closest(".history-item")?.getAttribute("data-chat-id");
        if (!chatId) {
          return;
        }
        const response = await fetch(`/chats/${encodeURIComponent(chatId)}`, { method: "DELETE" });
        if (!response.ok && response.status !== 404) {
          showError("Unable to delete chat right now.");
          return;
        }
        chatHistory = chatHistory.filter((item) => item.id !== chatId);
        if (activeChatId === chatId) {
          activeChatId = null;
          if (chatHistory.length > 0) {
            renderEntry(chatHistory[0]);
            return;
          }
        }
        renderHistory();
      } catch (_err) {
        showError("Unable to delete chat right now.");
      }
    });
  });
}

function buildAmbiguityTable(rows) {
  if (!rows || rows.length === 0) {
    ambiguityTable.innerHTML = emptyTable("No ambiguity issues detected.");
    return;
  }

  const body = rows
    .map(
      (item) => `
      <tr>
        <td>${item.statement_id}</td>
        <td>${escapeHtml(item.term)}</td>
        <td>${escapeHtml(item.issue_type)}</td>
        <td>${severityBadge(item.severity)}</td>
        <td>${escapeHtml(item.explanation)}</td>
      </tr>`,
    )
    .join("");

  ambiguityTable.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Stmt</th>
          <th>Term</th>
          <th>Type</th>
          <th>Severity</th>
          <th>Explanation</th>
        </tr>
      </thead>
      <tbody>${body}</tbody>
    </table>`;
}

function buildConflictTable(rows) {
  if (!rows || rows.length === 0) {
    conflictTable.innerHTML = emptyTable("No conflicts detected.");
    return;
  }

  const body = rows
    .map(
      (item) => `
      <tr>
        <td>${item.statement_a_id}</td>
        <td>${item.statement_b_id}</td>
        <td>${escapeHtml(item.conflict_type)}</td>
        <td>${severityBadge(item.severity)}</td>
        <td>${escapeHtml(item.explanation)}</td>
      </tr>`,
    )
    .join("");

  conflictTable.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Stmt A</th>
          <th>Stmt B</th>
          <th>Type</th>
          <th>Severity</th>
          <th>Explanation</th>
        </tr>
      </thead>
      <tbody>${body}</tbody>
    </table>`;
}

function buildRewriteTable(rows) {
  if (!rows || rows.length === 0) {
    rewriteTable.innerHTML = emptyTable("No rewritten requirements available.");
    return;
  }

  const body = rows
    .map(
      (item) => `
      <tr>
        <td>${item.id}</td>
        <td>${escapeHtml(item.text)}</td>
        <td>${escapeHtml(item.summary || "")}</td>
        <td>${Array.isArray(item.suggestions) ? escapeHtml(item.suggestions.join("; ")) : ""}</td>
      </tr>`,
    )
    .join("");

  rewriteTable.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Statement ID</th>
          <th>Improved Requirement</th>
          <th>Improvement Summary</th>
          <th>Suggestions</th>
        </tr>
      </thead>
      <tbody>${body}</tbody>
    </table>`;
}

function _fileKey(file) {
  return `${file.name}::${file.size}::${file.lastModified}`;
}

function _syncInputFiles() {
  const dataTransfer = new DataTransfer();
  selectedFiles.forEach((file) => dataTransfer.items.add(file));
  fileInput.files = dataTransfer.files;
}

function _fileLabelFrom(files) {
  if (!files.length) {
    return null;
  }
  if (files.length === 1) {
    return files[0].name;
  }
  return `${files[0].name} +${files.length - 1} more`;
}

function renderSelectedFiles() {
  const label = _fileLabelFrom(selectedFiles);
  fileName.textContent = label || "No file selected";

  if (!selectedFiles.length) {
    fileChips.innerHTML = "";
    return;
  }

  fileChips.innerHTML = selectedFiles
    .map(
      (file, index) =>
        `<span class="file-chip">${escapeHtml(file.name)}<button type="button" class="file-chip-remove" data-remove-index="${index}" aria-label="Remove ${escapeHtml(file.name)}">x</button></span>`,
    )
    .join("");

  fileChips.querySelectorAll(".file-chip-remove").forEach((button) => {
    button.addEventListener("click", () => {
      const index = Number(button.getAttribute("data-remove-index"));
      if (Number.isInteger(index)) {
        selectedFiles.splice(index, 1);
        _syncInputFiles();
        renderSelectedFiles();
      }
    });
  });
}

function clearSelectedFiles() {
  selectedFiles = [];
  _syncInputFiles();
  renderSelectedFiles();
}

function addFiles(files) {
  const incoming = Array.from(files || []);
  if (!incoming.length) {
    return;
  }

  clearError();
  const existing = new Set(selectedFiles.map(_fileKey));

  for (const file of incoming) {
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      showError(`Only PDF files are supported. Ignored: ${file.name}`);
      continue;
    }

    const key = _fileKey(file);
    if (!existing.has(key)) {
      selectedFiles.push(file);
      existing.add(key);
    }
  }

  _syncInputFiles();
  renderSelectedFiles();
}

async function runAnalysis() {
  clearError();

  const text = textInput.value.trim();
  const domain = "";
  const files = selectedFiles;

  if (!activeChatId && text.length < 20 && !files.length) {
    showError("Please provide requirement text or upload a PDF.");
    return;
  }

  if (activeChatId && text.length === 0 && !files.length) {
    showError("Please add more requirement details or upload a PDF to continue this chat.");
    return;
  }

  dropZone.disabled = true;
  setSubmitting(true);
  textInput.disabled = true;

  try {
    const body = new FormData();
    if (text) {
      body.append("text", text);
    }
    if (domain) {
      body.append("domain", domain);
    }
    if (activeChatId) {
      body.append("chat_id", activeChatId);
    }
    for (const file of files) {
      body.append("files", file);
    }

    const response = await fetch("/analyze", {
      method: "POST",
      body,
    });

    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      const detail = data?.detail || `Request failed with status ${response.status}`;
      throw new Error(detail);
    }

    const data = await response.json();
    const chatId = response.headers.get("X-Chat-Id") || (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()));
    const updated = await fetchChatById(chatId);
    if (updated) {
      chatHistory = [updated, ...chatHistory.filter((item) => item.id !== updated.id)].slice(0, 20);
      renderEntry(updated);
    } else {
      const entry = {
        id: chatId,
        createdAt: new Date().toISOString(),
        text: text || "",
        domain: domain || null,
        fileLabel: _fileLabelFrom(files),
        summary: data.summary,
        stats: data.stats,
        statements: data.statements,
        ambiguities: data.ambiguities,
        conflicts: data.conflicts,
        improved_requirements: data.improved_requirements,
      };
      chatHistory = [entry, ...chatHistory.filter((item) => item.id !== entry.id)].slice(0, 20);
      renderEntry(entry);
    }

    textInput.value = "";
    clearSelectedFiles();
  } catch (err) {
    showError(err.message || "Unexpected error occurred.");
  } finally {
    dropZone.disabled = false;
    setSubmitting(false);
    textInput.disabled = false;
  }
}

fileInput.addEventListener("change", () => {
  addFiles(fileInput.files);
});

dropZone.addEventListener("click", () => fileInput.click());

dropZone.addEventListener("keydown", (event) => {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    fileInput.click();
  }
});

dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropZone.classList.add("drag-active");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("drag-active");
});

dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("drag-active");
  addFiles(event.dataTransfer.files);
});

newChatBtn.addEventListener("click", () => {
  textInput.value = "";
  clearSelectedFiles();
  clearError();
  resetResults();
  if (window.matchMedia("(max-width: 980px)").matches) {
    setSidebarCollapsed(true);
  }
});

clearHistoryBtn.addEventListener("click", () => {
  fetch("/chats", { method: "DELETE" })
    .then((response) => {
      if (!response.ok) {
        throw new Error("Unable to clear history right now.");
      }
      chatHistory = [];
      activeChatId = null;
      renderHistory();
      resetResults();
    })
    .catch((err) => showError(err.message || "Unable to clear history right now."));
});

sidebarToggle.addEventListener("click", () => {
  const collapsed = document.body.classList.contains("sidebar-collapsed");
  setSidebarCollapsed(!collapsed);
});

submitBtn.addEventListener("click", runAnalysis);

downloadPdfBtn.addEventListener("click", () => {
  if (!activeChatId) {
    showError("Run an analysis first, then download the report PDF.");
    return;
  }
  window.open(`/chats/${encodeURIComponent(activeChatId)}/report.pdf`, "_blank", "noopener");
});

textInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    runAnalysis();
  }
});

initializeSidebarState();
renderSelectedFiles();
refreshHistoryFromServer()
  .then(() => {
    if (chatHistory.length > 0) {
      renderEntry(chatHistory[0]);
      return;
    }
    renderHistory();
    resetResults();
  })
  .catch(() => {
    chatHistory = [];
    renderHistory();
    resetResults();
  });
