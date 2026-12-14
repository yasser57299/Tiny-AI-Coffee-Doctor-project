"use strict";

const descriptions = new Map([
  ["Healthy", "A Healthy prediction does not rule out disease. Symptoms can be subtle or outside the photographed area."],
  ["Miner", "The model favors leaf miner damage. Larvae feed inside the leaf, leaving irregular brown patches."],
  ["Rust", "The model favors coffee leaf rust. Leaves can show yellow spots above and orange powdery patches underneath."],
  ["Cercospora", "The model favors Cercospora leaf spot. Round brown lesions can have pale centers and darker rims."],
  ["Phoma", "The model favors Phoma leaf spot. Dark, irregular patches may develop along leaf edges or tips."]
]);
const allowedTypes = new Set(["image/jpeg", "image/png", "image/webp"]);
const get = id => document.getElementById(id);
const fileInput = get("file");
let activeFile = null;
let imageUrl = null;
let request = null;
let version = 0;
let dragDepth = 0;
let allowSeverity = false;
const scoreFormat = new Intl.NumberFormat("en", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });

function resetState() {
  version += 1;
  if (request) request.abort();
  request = null;
  activeFile = null;
  allowSeverity = false;
  get("photo").removeAttribute("src");
  if (imageUrl) URL.revokeObjectURL(imageUrl);
  imageUrl = null;
  fileInput.value = "";
  get("empty").hidden = false;
  for (const id of ["actions", "preview", "results", "severity"]) get(id).hidden = true;
  for (const id of ["filename", "status", "error", "severity-status", "severity-error"]) get(id).textContent = "";
  get("analyze").disabled = false;
  get("estimate").disabled = false;
  dragDepth = 0;
  get("drop").classList.remove("dragover");
}

async function selectFile(files) {
  if (!files.length) return;
  const file = files[0];
  const count = files.length;
  resetState();
  const selectedVersion = version;
  try {
    if (count !== 1) throw new Error("Choose one leaf photo at a time.");
    if (!allowedTypes.has(file.type) && (file.type || !/\.(jpe?g|png|webp)$/i.test(file.name))) {
      throw new Error("Choose a JPEG, PNG or WebP image.");
    }
    if (!file.size || file.size > 16 * 1024 * 1024) throw new Error("Choose a nonempty image of 16 MiB or less.");
    get("status").textContent = "Opening your photo…";
    imageUrl = URL.createObjectURL(file);
    const photo = get("photo");
    photo.src = imageUrl;
    try {
      await photo.decode();
    } catch {
      throw new Error("This photo could not be opened. Choose another JPEG, PNG or WebP image.");
    }
    if (selectedVersion !== version) return;
    if (Math.min(photo.naturalWidth, photo.naturalHeight) < 32 || photo.naturalWidth * photo.naturalHeight > 40000000) {
      throw new Error("Use a photo at least 32 pixels on each side and up to 40 megapixels.");
    }
    activeFile = file;
    get("filename").textContent = file.name + " · " + photo.naturalWidth + " × " + photo.naturalHeight + " px";
    get("empty").hidden = true;
    get("preview").hidden = false;
    get("actions").hidden = false;
    get("status").textContent = "Check that the photo shows one coffee leaf before analysis.";
    get("analyze").focus();
  } catch (error) {
    if (selectedVersion !== version) return;
    resetState();
    get("error").textContent = error.message;
    get("choose").focus();
  }
}

async function postImage(path, signal) {
  let response;
  try {
    response = await fetch(path, {
      method: "POST", body: activeFile,
      headers: { "Content-Type": activeFile.type || "application/octet-stream" }, signal
    });
  } catch (error) {
    if (signal.aborted) throw error;
    throw new Error("Could not reach the demo server. Check that it is running, then try again.");
  }
  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error("The demo server returned an unreadable response. Try again.");
  }
  if (!response.ok) throw new Error(data?.error || "The demo server could not process this photo. Try another image.");
  return data;
}

function validScore(value) {
  return Number.isFinite(value) && value >= 0 && value <= 1;
}

function renderResult(data) {
  const labels = Array.from(descriptions.keys());
  if (!data || !descriptions.has(data.label) || !validScore(data.score) ||
      !labels.every(label => validScore(data.scores?.[label]))) {
    throw new Error("The model returned incomplete scores. Try the analysis again.");
  }
  get("top-label").textContent = data.label;
  get("top-score").textContent = scoreFormat.format(data.score);
  get("description").textContent = descriptions.get(data.label);
  const list = get("scores");
  list.replaceChildren();
  labels.sort((a, b) => data.scores[b] - data.scores[a]);
  for (const label of labels) {
    const item = document.createElement("li");
    const heading = document.createElement("div");
    heading.className = "score-heading";
    const name = document.createElement("span");
    name.textContent = label;
    const score = document.createElement("span");
    score.textContent = scoreFormat.format(data.scores[label]);
    heading.append(name, score);
    const bar = document.createElement("progress");
    bar.setAttribute("aria-hidden", "true");
    bar.max = 1;
    bar.value = data.scores[label];
    item.append(heading, bar);
    list.append(item);
  }
  allowSeverity = data.label === "Rust" && data.severity_available === true;
  get("severity").hidden = !allowSeverity;
  get("results").hidden = false;
  get("result-title").focus();
}

async function runAnalysis(severity) {
  if (!activeFile || request || (severity && !allowSeverity)) return;
  const currentVersion = version;
  const button = get(severity ? "estimate" : "analyze");
  const status = get(severity ? "severity-status" : "status");
  const errorText = get(severity ? "severity-error" : "error");
  button.disabled = true;
  errorText.textContent = "";
  status.textContent = severity ? "Estimating rust severity…" : "Analyzing your leaf photo…";
  request = new AbortController();
  const controller = request;
  const timeout = setTimeout(() => controller.abort(), 60000);
  let succeeded = false;
  try {
    const data = await postImage(severity ? "/api/severity" : "/api/predict", controller.signal);
    if (currentVersion !== version) return;
    if (severity) {
      if (!data || typeof data.label !== "string" || !data.label || !validScore(data.score)) {
        throw new Error("The severity model returned an incomplete result. Try again.");
      }
      const level = /^rust_level_([1-4])$/.exec(data.label);
      if (!level) throw new Error("The severity model returned an unknown category.");
      status.textContent = "Experimental level " + level[1] + " of 4 · " + scoreFormat.format(data.score) + " prediction score.";
    } else {
      renderResult(data);
      status.textContent = "Analysis complete.";
    }
    succeeded = true;
  } catch (error) {
    if (currentVersion !== version) return;
    status.textContent = "";
    errorText.textContent = controller.signal.aborted ? "The request timed out. Try again." : error.message;
  } finally {
    clearTimeout(timeout);
    if (currentVersion === version) {
      request = null;
      button.disabled = succeeded;
    }
  }
}

for (const id of ["choose", "another"]) get(id).addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => selectFile(Array.from(fileInput.files)));
get("reset").addEventListener("click", () => { resetState(); get("choose").focus(); });
get("analyze").addEventListener("click", () => runAnalysis(false));
get("estimate").addEventListener("click", () => runAnalysis(true));
const drop = get("drop");
drop.addEventListener("dragenter", event => {
  event.preventDefault();
  dragDepth += 1;
  drop.classList.add("dragover");
});
drop.addEventListener("dragover", event => event.preventDefault());
drop.addEventListener("dragleave", event => {
  event.preventDefault();
  dragDepth = Math.max(0, dragDepth - 1);
  if (!dragDepth) drop.classList.remove("dragover");
});
drop.addEventListener("drop", event => {
  event.preventDefault();
  dragDepth = 0;
  drop.classList.remove("dragover");
  selectFile(Array.from(event.dataTransfer.files));
});
