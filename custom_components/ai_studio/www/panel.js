class AIStudioPanel extends HTMLElement {
  set hass(value) {
    this._hass = value;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.render();
  }

  async loadStates() {
    if (!this._hass) return;
    this.loading = true;
    this.render();
    try {
      this.states = await this._hass.callApi("GET", "states");
      this.error = "";
    } catch (error) {
      this.error = "Home Assistant konnte die Geräte nicht laden.";
    }
    this.loading = false;
    this.render();
  }

  async createDraft() {
    const text = this.shadowRoot.querySelector("#prompt").value.trim();
    if (!text || !this._hass) return;
    const output = this.shadowRoot.querySelector("#output");
    output.textContent = "Entwurf wird erstellt ...";
    try {
      const result = await this._hass.callApi("POST", "conversation/process", { text, language: "de" });
      output.textContent = result && result.response && result.response.speech && result.response.speech.plain
        ? result.response.speech.plain.speech
        : "Keine Antwort erhalten.";
    } catch (error) {
      output.textContent = "Kein KI-Aufruf ausgeführt. Bitte zuerst einen Conversation-Agenten in Home Assistant konfigurieren.";
    }
  }

  render() {
    if (!this.shadowRoot) return;
    const states = this.states || [];
    const names = states.slice(0, 20).map(function(s) { return s.attributes && s.attributes.friendly_name || s.entity_id; }).join(" · ");
    this.shadowRoot.innerHTML = '<style>' +
      ':host{display:block;padding:24px;color:var(--primary-text-color);font-family:var(--paper-font-body1_-_font-family)}' +
      '.wrap{max-width:1100px;margin:auto}.muted{color:var(--secondary-text-color)}' +
      '.card{background:var(--card-background-color);border-radius:14px;padding:20px;margin:18px 0;box-shadow:var(--ha-card-box-shadow)}' +
      'textarea{width:100%;min-height:90px;box-sizing:border-box;padding:12px;border:1px solid var(--divider-color);border-radius:8px;background:var(--input-fill-color);color:inherit}' +
      'button{margin-top:12px;padding:10px 16px;border:0;border-radius:8px;background:var(--primary-color);color:white;cursor:pointer}' +
      '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.value{font-size:28px;font-weight:600}' +
      '</style><div class="wrap"><h1>Home Assistant AI Studio</h1>' +
      '<div class="muted">Direkt in Home Assistant - mit deiner bestehenden Anmeldung.</div>' +
      '<div class="grid card"><div><div class="muted">Entitäten</div><div class="value">' + states.length + '</div></div>' +
      '<div><div class="muted">Verbindung</div><div class="value">' + (this._hass ? "Bereit" : "...") + '</div></div>' +
      '<div><div class="muted">Kostenmodus</div><div class="value">Nur auf Klick</div></div></div>' +
      '<div class="card"><h2>Automation entwerfen</h2><p class="muted">Die Anfrage wird erst nach deinem Klick an den Conversation-Agenten gesendet.</p>' +
      '<textarea id="prompt" placeholder="z. B. Schalte das Licht im Wohnzimmer bei Sonnenuntergang ein"></textarea><br>' +
      '<button id="draft">Entwurf erstellen</button><div id="output"></div></div>' +
      '<div class="card"><h2>Geräteübersicht</h2><p class="muted">' +
      (this.loading ? "Lade ..." : this.error || names || "Noch keine Entitäten gefunden.") +
      '</p><button id="reload">Geräte neu laden</button></div></div>';
    this.shadowRoot.querySelector("#reload").addEventListener("click", () => this.loadStates());
    this.shadowRoot.querySelector("#draft").addEventListener("click", () => this.createDraft());
    if (!this.states && !this.loading) this.loadStates();
  }
}
customElements.define("ai-studio-panel", AIStudioPanel);
