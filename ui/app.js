"use strict";

const baseUrlInput = document.getElementById("baseUrl");
const methodSelect = document.getElementById("method");
const pathInput = document.getElementById("path");
const urlPreview = document.getElementById("urlPreview");
const paramsContainer = document.getElementById("params");
const bodySection = document.getElementById("bodySection");
const bodyInput = document.getElementById("body");
const sendButton = document.getElementById("send");
const addParamButton = document.getElementById("addParam");
const clearButton = document.getElementById("clear");
const requestError = document.getElementById("requestError");
const responseMeta = document.getElementById("responseMeta");
const responseHeaders = document.getElementById("responseHeaders");
const responseBody = document.getElementById("responseBody");
const downloadLink = document.getElementById("download");
const presetsContainer = document.getElementById("presets");

const BASE_URL_STORAGE_KEY = "apiTesterBaseUrl";
const BODY_METHODS = new Set(["POST", "PATCH", "PUT"]);
let activeDownloadUrl = null;

const PRESETS = [
  {
    id: "health",
    label: "Health check",
    method: "GET",
    path: "/api/v1/health",
    params: [],
  },
  {
    id: "youtube",
    label: "YouTube search",
    method: "GET",
    path: "/api/v1/youtube/videos",
    params: [
      ["query", "weather"],
      ["location", "Toronto"],
      ["max_videos", "3"],
    ],
  },
  {
    id: "locations",
    label: "List locations",
    method: "GET",
    path: "/api/v1/locations",
    params: [
      ["limit", "10"],
      ["offset", "0"],
    ],
  },
  {
    id: "daily-weather",
    label: "List daily weather",
    method: "GET",
    path: "/api/v1/daily-weathers",
    params: [
      ["limit", "10"],
      ["offset", "0"],
    ],
  },
  {
    id: "current-weather",
    label: "Current weather",
    method: "GET",
    path: "/api/v1/daily-weathers/current",
    params: [
      ["location", "Toronto"],
      ["current_time", () => new Date().toISOString()],
    ],
  },
  {
    id: "export-json",
    label: "Export daily weather (JSON)",
    method: "GET",
    path: "/api/v1/exports/daily-weathers",
    params: [["format", "json"]],
  },
  {
    id: "create-weather",
    label: "Create weather query",
    method: "POST",
    path: "/api/v1/daily-weathers",
    params: [],
    body: () =>
      JSON.stringify(
        {
          location: "Toronto",
          start_date: isoDate(0),
          end_date: isoDate(2),
        },
        null,
        2,
      ),
  },
];

function isoDate(offsetDays) {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + offsetDays);
  return date.toISOString().slice(0, 10);
}

function resolveValue(value) {
  return typeof value === "function" ? value() : value;
}

function addParam(key = "", value = "") {
  const row = document.createElement("div");
  row.className = "param-row";

  const keyInput = document.createElement("input");
  keyInput.type = "text";
  keyInput.placeholder = "key";
  keyInput.value = key;
  keyInput.spellcheck = false;
  keyInput.autocomplete = "off";
  keyInput.setAttribute("aria-label", "Parameter name");

  const valueInput = document.createElement("input");
  valueInput.type = "text";
  valueInput.placeholder = "value";
  valueInput.value = value;
  valueInput.spellcheck = false;
  valueInput.autocomplete = "off";
  valueInput.setAttribute("aria-label", "Parameter value");

  const removeButton = document.createElement("button");
  removeButton.type = "button";
  removeButton.className = "secondary";
  removeButton.textContent = "Remove";
  removeButton.addEventListener("click", () => {
    row.remove();
    updateUrlPreview();
  });

  keyInput.addEventListener("input", updateUrlPreview);
  valueInput.addEventListener("input", updateUrlPreview);

  row.append(keyInput, valueInput, removeButton);
  paramsContainer.append(row);
  updateUrlPreview();
}

function clearParams() {
  paramsContainer.replaceChildren();
}

function collectParams() {
  const params = [];
  for (const row of paramsContainer.querySelectorAll(".param-row")) {
    const inputs = row.querySelectorAll("input");
    const key = inputs[0].value.trim();
    const value = inputs[1].value;
    if (key) {
      params.push([key, value]);
    }
  }
  return params;
}

function updateBodyVisibility() {
  bodySection.hidden = !BODY_METHODS.has(methodSelect.value);
}

function buildUrl() {
  const rawBase = baseUrlInput.value.trim();
  if (!rawBase) {
    throw new Error("Base URL is required.");
  }
  if (!/^https?:\/\//i.test(rawBase)) {
    throw new Error("Base URL must start with http:// or https://.");
  }

  const rawPath = pathInput.value.trim();
  if (!rawPath) {
    throw new Error("Request path is required.");
  }

  const base = rawBase.replace(/\/+$/, "");
  const path = rawPath.startsWith("/") ? rawPath : `/${rawPath}`;
  const url = new URL(path, `${base}/`);

  for (const [key, value] of collectParams()) {
    url.searchParams.append(key, value);
  }
  return url;
}

function updateUrlPreview() {
  try {
    urlPreview.textContent = buildUrl().toString();
    urlPreview.classList.remove("error-text");
  } catch (error) {
    urlPreview.textContent = error.message;
    urlPreview.classList.add("error-text");
  }
}

function setRequestError(message) {
  requestError.textContent = message || "";
}

function clearDownload() {
  if (activeDownloadUrl) {
    URL.revokeObjectURL(activeDownloadUrl);
    activeDownloadUrl = null;
  }
  downloadLink.hidden = true;
  downloadLink.removeAttribute("href");
}

function clearResponse() {
  clearDownload();
  responseMeta.replaceChildren();
  responseMeta.textContent = "No request sent yet.";
  responseHeaders.replaceChildren();
  responseBody.textContent = "";
  setRequestError("");
}

function renderStatus(status, statusText, duration, contentType) {
  responseMeta.replaceChildren();

  const statusBadge = document.createElement("span");
  statusBadge.className = `status ${status >= 200 && status < 300 ? "ok" : "error"}`;
  statusBadge.textContent = `${status} ${statusText || ""}`.trim();

  const durationBadge = document.createElement("span");
  durationBadge.className = "muted";
  durationBadge.textContent = `${duration} ms`;

  const typeBadge = document.createElement("span");
  typeBadge.className = "muted";
  typeBadge.textContent = contentType || "no content type";

  responseMeta.append(statusBadge, durationBadge, typeBadge);
}

function renderHeaders(headers) {
  responseHeaders.replaceChildren();

  const details = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = "Response headers";

  const pre = document.createElement("pre");
  const lines = [];
  headers.forEach((value, key) => lines.push(`${key}: ${value}`));
  pre.textContent = lines.length ? lines.join("\n") : "(no headers)";

  details.append(summary, pre);
  responseHeaders.append(details);
}

function filenameFromResponse(response) {
  const disposition = response.headers.get("content-disposition") || "";
  const match = /filename="?([^";]+)"?/i.exec(disposition);
  return match ? match[1] : "response.bin";
}

async function renderResponse(response, duration) {
  const contentType = (response.headers.get("content-type") || "").toLowerCase();
  renderStatus(response.status, response.statusText, duration, contentType);
  renderHeaders(response.headers);

  if (response.status === 204 || response.status === 205) {
    responseBody.textContent = "(empty response)";
    return;
  }

  const isJson = contentType.includes("json");
  const isText =
    !contentType ||
    contentType.startsWith("text/") ||
    contentType.includes("xml") ||
    contentType.includes("csv") ||
    contentType.includes("markdown");

  if (isJson || isText) {
    const text = await response.text();
    if (!text) {
      responseBody.textContent = "(empty response)";
      return;
    }

    if (isJson) {
      try {
        responseBody.textContent = JSON.stringify(JSON.parse(text), null, 2);
      } catch (_error) {
        responseBody.textContent = text;
      }
    } else {
      responseBody.textContent = text;
    }
    return;
  }

  const blob = await response.blob();
  activeDownloadUrl = URL.createObjectURL(blob);
  downloadLink.href = activeDownloadUrl;
  downloadLink.download = filenameFromResponse(response);
  downloadLink.hidden = false;
  responseBody.textContent = `Binary response (${blob.size} bytes). Use the download link below.`;
}

function applyPreset(preset) {
  methodSelect.value = preset.method;
  pathInput.value = preset.path;
  clearParams();

  for (const [key, value] of preset.params || []) {
    addParam(key, resolveValue(value));
  }

  bodyInput.value = preset.body ? resolveValue(preset.body) : "";
  updateBodyVisibility();
  updateUrlPreview();
  setRequestError("");
}

function renderPresets() {
  for (const preset of PRESETS) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "secondary";
    button.textContent = preset.label;
    button.addEventListener("click", () => applyPreset(preset));
    presetsContainer.append(button);
  }
}

async function sendRequest() {
  setRequestError("");
  clearDownload();

  let url;
  try {
    url = buildUrl();
  } catch (error) {
    setRequestError(error.message);
    return;
  }

  const method = methodSelect.value;
  let payload;

  if (BODY_METHODS.has(method)) {
    const rawBody = bodyInput.value.trim();
    if (rawBody) {
      try {
        payload = JSON.stringify(JSON.parse(rawBody));
      } catch (error) {
        setRequestError(`JSON body is invalid: ${error.message}`);
        return;
      }
    }
  }

  const headers = { Accept: "*/*" };
  if (payload !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  sendButton.disabled = true;
  responseMeta.replaceChildren();
  const pending = document.createElement("span");
  pending.className = "status pending";
  pending.textContent = "Sending...";
  responseMeta.append(pending);
  responseHeaders.replaceChildren();
  responseBody.textContent = "";

  const started = performance.now();
  try {
    const response = await fetch(url.toString(), {
      method,
      headers,
      body: payload,
      cache: "no-store",
    });
    const duration = Math.round(performance.now() - started);
    await renderResponse(response, duration);
  } catch (error) {
    const duration = Math.round(performance.now() - started);
    responseMeta.replaceChildren();
    const failed = document.createElement("span");
    failed.className = "status error";
    failed.textContent = "Request failed";
    const time = document.createElement("span");
    time.className = "muted";
    time.textContent = `${duration} ms`;
    responseMeta.append(failed, time);
    responseBody.textContent = error instanceof Error ? error.message : String(error);
    setRequestError(
      "Could not reach the backend. Check that it is running and the Base URL is correct.",
    );
  } finally {
    sendButton.disabled = false;
  }
}

function restoreBaseUrl() {
  try {
    const saved = localStorage.getItem(BASE_URL_STORAGE_KEY);
    if (saved) {
      baseUrlInput.value = saved;
    }
  } catch (_error) {
    // localStorage can be unavailable when the page is opened directly.
  }
}

function persistBaseUrl() {
  try {
    localStorage.setItem(BASE_URL_STORAGE_KEY, baseUrlInput.value.trim());
  } catch (_error) {
    // Ignore storage errors; the tester still works without persistence.
  }
}

function init() {
  restoreBaseUrl();
  renderPresets();

  const defaultPreset =
    PRESETS.find((preset) => preset.id === "youtube") || PRESETS[0];
  applyPreset(defaultPreset);

  addParamButton.addEventListener("click", () => addParam());
  methodSelect.addEventListener("change", () => {
    updateBodyVisibility();
    updateUrlPreview();
  });
  pathInput.addEventListener("input", updateUrlPreview);
  baseUrlInput.addEventListener("input", updateUrlPreview);
  baseUrlInput.addEventListener("change", persistBaseUrl);
  sendButton.addEventListener("click", sendRequest);
  clearButton.addEventListener("click", clearResponse);

  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
      event.preventDefault();
      sendRequest();
    }
  });
}

init();
