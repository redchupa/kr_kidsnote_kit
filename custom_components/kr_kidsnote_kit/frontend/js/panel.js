if (!customElements.get('kr-kidsnote-kit-panel')) {
  customElements.define('kr-kidsnote-kit-panel', class extends HTMLElement {
    connectedCallback() {
      if (this._initialized) return;
      this._initialized = true;
      // ha-panel-custom has no fixed height, so height:100% collapsed to the
      // iframe default (150px) and only the header was visible. Size to the viewport.
      this.style.cssText = 'display:block;width:100%;height:100vh;height:100dvh;overflow:hidden;background:var(--primary-background-color,#fff);';
      this._iframe = document.createElement('iframe');
      this._iframe.src = '/api/kr_kidsnote_kit/panel/index.html?v=' + Date.now();
      this._iframe.style.cssText = 'width:100%;height:100%;border:0;display:block;';
      this._iframe.setAttribute('title', 'KR Kidsnote Kit');
      this._onMessage = (ev) => {
        if (ev.origin !== window.location.origin) return;
        if (ev.data && ev.data.type === 'kr-kidsnote-ready') {
          this._pushAuth();
        }
      };
      window.addEventListener('message', this._onMessage);
      this._iframe.addEventListener('load', () => this._pushAuth());
      this.appendChild(this._iframe);
    }
    disconnectedCallback() {
      if (this._onMessage) {
        window.removeEventListener('message', this._onMessage);
      }
    }
    set hass(hass) {
      this._hass = hass;
      this._pushAuth();
    }
    _pushAuth() {
      if (!this._iframe || !this._iframe.contentWindow) return;
      const token = this._hass && this._hass.auth && this._hass.auth.data
        ? this._hass.auth.data.access_token : null;
      if (!token) return;
      this._iframe.contentWindow.postMessage(
        { type: 'kr-kidsnote-auth', token: token },
        window.location.origin
      );
    }
  });
}
