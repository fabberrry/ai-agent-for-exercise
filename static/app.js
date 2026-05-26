const form = document.querySelector("#coachForm");
const messageInput = document.querySelector("#message");
const submitButton = document.querySelector("#submitButton");
const statusEl = document.querySelector("#status");
const resultTitle = document.querySelector("#resultTitle");
const summaryEl = document.querySelector("#summary");
const exerciseList = document.querySelector("#exerciseList");
const jsonOutput = document.querySelector("#jsonOutput");
const clearButton = document.querySelector("#clearButton");

const state = {
  history: [],
  seen_exercises: [],
  excluded_exercises: [],
};

function setStatus(message, isError = false) {
  statusEl.textContent = message;
  statusEl.classList.toggle("error", isError);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function listItems(items) {
  if (!Array.isArray(items) || items.length === 0) {
    return "";
  }

  return `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

function renderResponse(data) {
  const response = data.response;
  state.history = data.history || [];
  state.seen_exercises = data.seen_exercises || [];
  state.excluded_exercises = data.excluded_exercises || [];

  const titleParts = [
    response.request_type?.replaceAll("_", " "),
    response.focus || response.target,
  ].filter(Boolean);

  resultTitle.textContent = titleParts.length ? titleParts.join(" - ") : "Coach response";
  summaryEl.className = "summary";
  summaryEl.textContent = response.reasoning || "Generated workout response.";

  const exercises = response.exercises || [];
  exerciseList.innerHTML = exercises
    .map((exercise) => {
      return `
        <article class="exercise-card">
          <h3>${escapeHtml(exercise.name || "Exercise")}</h3>
          <div class="meta-row">
            ${exercise.muscle_group ? `<span class="pill">${escapeHtml(exercise.muscle_group)}</span>` : ""}
            ${exercise.equipment ? `<span class="pill">${escapeHtml(exercise.equipment)}</span>` : ""}
            ${exercise.sets ? `<span class="pill">${escapeHtml(exercise.sets)} sets</span>` : ""}
            ${exercise.reps ? `<span class="pill">${escapeHtml(exercise.reps)} reps</span>` : ""}
            ${exercise.rest ? `<span class="pill">${escapeHtml(exercise.rest)} rest</span>` : ""}
          </div>
          ${exercise.why_selected ? `<p>${escapeHtml(exercise.why_selected)}</p>` : ""}
          ${listItems(exercise.instructions)}
          ${listItems(exercise.form_tips)}
        </article>
      `;
    })
    .join("");

  jsonOutput.textContent = JSON.stringify(response, null, 2);
}

async function submitPrompt(message) {
  submitButton.disabled = true;
  setStatus("Generating your workout JSON...");

  try {
    const res = await fetch("/api/coach", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        history: state.history,
        seen_exercises: state.seen_exercises,
        excluded_exercises: state.excluded_exercises,
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Request failed");
    }

    renderResponse(data);
    setStatus("Ready for your next prompt.");
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    submitButton.disabled = false;
    messageInput.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  submitPrompt(message || "Give me the full workout route for today.");
});

document.querySelectorAll("[data-prompt]").forEach((button) => {
  button.addEventListener("click", () => {
    messageInput.value = button.dataset.prompt;
    submitPrompt(button.dataset.prompt);
  });
});

clearButton.addEventListener("click", () => {
  state.history = [];
  state.seen_exercises = [];
  state.excluded_exercises = [];
  messageInput.value = "";
  resultTitle.textContent = "Waiting for your request";
  summaryEl.className = "summary-empty";
  summaryEl.textContent = "Type a request above to generate a personalized JSON workout response.";
  exerciseList.innerHTML = "";
  jsonOutput.textContent = "{}";
  setStatus("");
  messageInput.focus();
});
