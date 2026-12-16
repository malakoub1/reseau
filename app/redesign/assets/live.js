// Préparer la figure en arrière-plan et publier le rang complet d’un seul coup.
const liveStates = new WeakMap();

function loadPlotly(url) {
  window.aiWinetPlotly ??= new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = url;
    script.onload = () => window.Plotly ? resolve(window.Plotly) : reject(new Error("Plotly indisponible"));
    script.onerror = reject;
    document.head.append(script);
  }).catch((error) => {
    delete window.aiWinetPlotly;
    throw error;
  });
  return window.aiWinetPlotly;
}

function initialise(root) {
  const frame = document.createElement("div");
  const layer = document.createElement("dialog");
  layer.className = "ai-dialog";
  layer.setAttribute("aria-labelledby", "ai-detail-title");
  root.append(frame, layer);
  const state = { frame, layer, zoom: {}, html: null, dialog: null, revision: 0, opener: null };
  liveStates.set(root, state);
  return state;
}

function publishDialog(state, markup) {
  if (state.dialog === markup) return;
  state.dialog = markup;
  const { frame, layer } = state;
  if (markup) {
    const active = layer.contains(document.activeElement) ? document.activeElement.dataset.action : null;
    layer.innerHTML = markup;
    if (!layer.open) layer.showModal();
    layer.querySelector(`[data-action="${active || "close"}"]`)?.focus();
  } else if (layer.open) {
    layer.close();
    layer.replaceChildren();
    if (state.opener) frame.querySelector(`[data-action="${state.opener}"]`)?.focus();
    state.opener = null;
  }
}

function rememberZoom(plot, state) {
  plot.on("plotly_relayout", (change) => {
    for (const axis of ["xaxis", "yaxis"]) {
      if (change[`${axis}.autorange`]) delete state.zoom[axis];
      if (Array.isArray(change[`${axis}.range`])) state.zoom[axis] = change[`${axis}.range`];
      if (change[`${axis}.range[0]`] !== undefined) {
        state.zoom[axis] = [change[`${axis}.range[0]`], change[`${axis}.range[1]`]];
      }
    }
  });
}

export default function ({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector("[data-ai-live-root]");
  const state = liveStates.get(root) ?? initialise(root);
  const { frame, layer } = state;
  const send = (command) => setTriggerValue("action", command);

  root.onclick = (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button || button.disabled) return;
    const action = button.dataset.action;
    if (["explain", "advice", "incidents", "journal"].includes(action)) state.opener = action;
    if (action === "reset") state.zoom = {};
    send(action);
  };
  root.onchange = (event) => {
    if (!event.target.matches("select[data-action]")) return;
    const { value, dataset } = event.target;
    if (!value) return;
    if (dataset.action === "seek") {
      state.zoom = {};
      event.target.selectedIndex = 0;
    }
    send(`${dataset.action}:${value}`);
  };
  layer.oncancel = (event) => {
    event.preventDefault();
    send("close");
  };

  const revision = ++state.revision;
  if (state.html === data.html) {
    publishDialog(state, data.dialog);
    return;
  }
  const next = document.createElement("div");
  next.innerHTML = data.html;
  const plot = next.querySelector("[data-ai-plot]");
  let plotly;
  const commit = () => {
    if (state.revision !== revision || !root.isConnected) {
      if (plot?._fullLayout) plotly.purge(plot);
      return;
    }
    const active = frame.contains(document.activeElement) ? document.activeElement.dataset.action : null;
    const previous = frame.querySelector("[data-ai-plot]");
    if (previous?._fullLayout) window.Plotly.purge(previous);
    const oldControls = frame.querySelector(".ai-live-controls");
    const newControls = next.querySelector(".ai-live-controls");
    if (oldControls?.isEqualNode(newControls)) newControls.replaceWith(oldControls);
    frame.replaceChildren(...next.children);
    if (active) frame.querySelector(`[data-action="${active}"]`)?.focus({ preventScroll: true });
    state.html = data.html;
    publishDialog(state, data.dialog);
  };
  if (!plot) {
    commit();
    return;
  }

  const stage = document.createElement("div");
  stage.style.cssText = "position:relative;height:0;overflow:hidden;visibility:hidden;pointer-events:none;";
  stage.inert = true;
  stage.setAttribute("aria-hidden", "true");
  stage.append(next);
  root.append(stage);
  const figure = JSON.parse(data.plot);
  loadPlotly(data.plotly_url).then((engine) => {
    plotly = engine;
    if (state.revision !== revision || !root.isConnected) return;
    for (const [axis, range] of Object.entries(state.zoom)) {
      Object.assign(figure.layout[axis], { range, autorange: false });
    }
    return engine.newPlot(plot, figure.data, figure.layout, data.config).then(() => rememberZoom(plot, state));
  }).catch(() => {
    plot.textContent = "Graphique indisponible.";
  }).finally(() => {
    commit();
    stage.remove();
  });
}
