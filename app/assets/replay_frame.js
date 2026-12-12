// Tracer l’image suivante dans un bloc masqué, puis publier l’ensemble d’un coup.
const generation = new WeakMap();

function loadPlotly(url) {
  if (!window.__aiwinetPlotly) {
    window.__aiwinetPlotly = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = url;
      script.onload = () => window.Plotly ? resolve(window.Plotly) : reject();
      script.onerror = reject;
      document.head.append(script);
    }).catch((error) => {
      delete window.__aiwinetPlotly;
      throw error;
    });
  }
  return window.__aiwinetPlotly;
}

export default function ({ parentElement, data }) {
  const root = parentElement.querySelector("[data-frame-root]");
  const id = {};
  generation.set(root, id);
  const next = document.createElement("div");
  next.innerHTML = data.html;
  const plot = next.querySelector("[data-frame-plot]");
  let engine = window.Plotly;
  function commit() {
    if (generation.get(root) !== id || !root.isConnected) {
      if (plot && engine && plot._fullLayout) engine.purge(plot);
      next.remove();
      return;
    }
    for (const previous of root.querySelectorAll("[data-frame-plot]")) {
      if (engine && previous !== plot && previous._fullLayout) engine.purge(previous);
    }
    next.style.cssText = "";
    root.replaceChildren(next);
  }
  if (!plot) {
    commit();
    return;
  }
  // Le tracé possède sa largeur finale avant de devenir visible.
  next.style.cssText = "position:absolute;inset-inline:0;top:0;visibility:hidden;pointer-events:none;";
  const stage = document.createElement("div");
  stage.style.cssText = "position:relative;height:0;overflow:hidden;";
  stage.append(next);
  root.after(stage);
  const figure = JSON.parse(data.plot);
  loadPlotly(data.plotly_url).then((plotly) => {
    engine = plotly;
    if (generation.get(root) !== id || !root.isConnected) return;
    return engine.newPlot(plot, figure.data, figure.layout, {
      responsive: true, scrollZoom: true, displaylogo: false,
    });
  }).catch(() => {
    plot.textContent = "Graphique indisponible.";
  }).then(() => {
    commit();
    stage.remove();
  });
}
