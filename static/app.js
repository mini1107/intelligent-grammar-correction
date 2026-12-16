const input = document.getElementById("inputText");
const checkBtn = document.getElementById("checkBtn");
const clearBtn = document.getElementById("clearBtn");
const output = document.getElementById("output");
const statusEl = document.getElementById("status");

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;"
  })[c]);
}

function renderResults(results) {
  output.innerHTML = "";
  results.forEach((item, index) => {
    const card = document.createElement("article");
    card.className = "result";
    card.innerHTML = `
      <h3>Sentence ${index + 1} <span class="pill">${escapeHtml(item.error_category)}</span></h3>
      <div class="row"><span class="k">Original sentence</span><span class="original">${escapeHtml(item.original)}</span></div>
      <div class="row"><span class="k">Detected error</span>${escapeHtml(item.detected_error || "None")}</div>
      <div class="row"><span class="k">Corrected sentence</span><span class="corrected">${escapeHtml(item.corrected)}</span></div>
      <div class="row"><span class="k">Explanation / suggestion</span>${escapeHtml(item.explanation)}</div>`;
    output.appendChild(card);
  });
}

checkBtn.addEventListener("click", async () => {
  const text = input.value.trim();
  output.innerHTML = "";
  if (!text) { statusEl.textContent = "Please enter text first."; return; }
  checkBtn.disabled = true;
  statusEl.textContent = "Checking grammar…";
  try {
    const response = await fetch("/correct", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The server returned an error.");
    renderResults(data.results || []);
    statusEl.textContent = data.model_loaded
      ? "Completed using the pretrained model."
      : "Completed in rule-based fallback mode (T5 model not loaded).";
  } catch (error) {
    output.innerHTML = `<p class="error">${escapeHtml(error.message)}. Ensure the Flask server is running.</p>`;
    statusEl.textContent = "Request failed.";
  } finally {
    checkBtn.disabled = false;
  }
});

clearBtn.addEventListener("click", () => {
  input.value = "";
  output.innerHTML = "";
  statusEl.textContent = "";
  input.focus();
});
