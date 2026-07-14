
class KThemeSwitcher extends HTMLElement {
  constructor() {
    super();
    this._shadowRoot = this.attachShadow({ mode: 'open' });
    this._currentTheme = null;
    this._themes = {};
    this._storageKey = 'k-theme';
    this._defaultTheme = 'light';
    this._systemTheme = null;
  }

  connectedCallback() {
    this._parseConfig();
    this._setupShadowDOM();
    this._render();
    this._attachEventListeners();
    this._initializeTheme();
    this._watchSystemTheme();
  }

  _parseConfig() {
    const themesAttr = this.getAttribute('themes');
    if (themesAttr) {
      try {
        this._themes = JSON.parse(themesAttr);
      } catch (e) {
        console.warn('Invalid themes JSON:', e);
      }
    }

    this._storageKey = this.getAttribute('storage-key') || 'k-theme';
    this._defaultTheme = this.getAttribute('default-theme') || 'light';
  }

  _setupShadowDOM() {
    const styles = `
      :host {
        display: inline-block;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }
      
      .theme-switcher {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        background: #f3f4f6;
        padding: 0.25rem;
        border-radius: 2rem;
        position: relative;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.06);
      }
      
      .theme-btn {
        padding: 0.5rem 1rem;
        border: none;
        border-radius: 1.5rem;
        background: transparent;
        cursor: pointer;
        transition: all 0.2s ease-in-out;
        font-size: 0.9rem;
        color: #6b7280;
        position: relative;
        z-index: 1;
      }
      
      .theme-btn:hover {
        color: #111827;
      }
      
      .theme-btn.active {
        background: white;
        color: #111827;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      }
      
      .theme-btn .icon {
        margin-right: 0.25rem;
      }
      
      .theme-btn .label {
        display: inline;
      }
      
      .theme-indicator {
        position: absolute;
        top: 0.25rem;
        bottom: 0.25rem;
        left: 0.25rem;
        width: calc(50% - 0.25rem);
        background: white;
        border-radius: 1.5rem;
        transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      }
      
      .theme-indicator.position-dark {
        transform: translateX(100%);
      }
      
      @media (max-width: 480px) {
        .theme-btn .label {
          display: none;
        }
        .theme-btn .icon {
          margin-right: 0;
        }
      }
    `;

    const styleElement = document.createElement('style');
    styleElement.textContent = styles;
    this._shadowRoot.appendChild(styleElement);
  }

  _render() {
    const container = document.createElement('div');
    container.className = 'theme-switcher';

    const indicator = document.createElement('div');
    indicator.className = 'theme-indicator';
    container.appendChild(indicator);

    if (Object.keys(this._themes).length === 0) {
      this._themes = {
        light: {
          name: 'Light',
          icon: '☀️',
          colors: {
            '--bg-color': '#ffffff',
            '--text-color': '#111827',
            '--border-color': '#e5e7eb',
            '--hover-bg': '#f3f4f6',
            '--primary-color': '#3b82f6',
            '--secondary-color': '#6b7280',
            '--success-color': '#22c55e',
            '--error-color': '#ef4444',
            '--warning-color': '#f59e0b'
          }
        },
        dark: {
          name: 'Dark',
          icon: '🌙',
          colors: {
            '--bg-color': '#1a1a2e',
            '--text-color': '#e5e7eb',
            '--border-color': '#374151',
            '--hover-bg': '#2d2d44',
            '--primary-color': '#60a5fa',
            '--secondary-color': '#9ca3af',
            '--success-color': '#4ade80',
            '--error-color': '#f87171',
            '--warning-color': '#fbbf24'
          }
        }
      };
    }

    Object.entries(this._themes).forEach(([key, theme]) => {
      const btn = document.createElement('button');
      btn.className = 'theme-btn';
      btn.setAttribute('data-theme', key);
      btn.innerHTML = `
        <span class="icon">${theme.icon || '🔲'}</span>
        <span class="label">${theme.name || key}</span>
      `;
      container.appendChild(btn);
    });

    this._shadowRoot.appendChild(container);

    this._container = container;
    this._indicator = indicator;
    this._buttons = container.querySelectorAll('.theme-btn');
  }

  _attachEventListeners() {
    this._buttons.forEach(btn => {
      btn.addEventListener('click', () => {
        const theme = btn.getAttribute('data-theme');
        this.setTheme(theme);
      });
    });

    const systemBtn = document.createElement('button');
    systemBtn.className = 'theme-btn';
    systemBtn.setAttribute('data-theme', 'system');
    systemBtn.innerHTML = `
      <span class="icon">💻</span>
      <span class="label">System</span>
    `;
    this._container.appendChild(systemBtn);
    systemBtn.addEventListener('click', () => {
      this.setTheme('system');
    });
    this._buttons = this._container.querySelectorAll('.theme-btn');
  }

  _initializeTheme() {
    const savedTheme = localStorage.getItem(this._storageKey);
    this._systemTheme = this._getSystemTheme();

    let initialTheme = savedTheme || this._defaultTheme;
    if (initialTheme === 'system') {
      initialTheme = this._systemTheme;
    }

    this._applyTheme(initialTheme);
    this._updateActiveButton(initialTheme);
  }

  _getSystemTheme() {
    if (window.matchMedia) {
      return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    return 'light';
  }

  _watchSystemTheme() {
    if (window.matchMedia) {
      const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
      mediaQuery.addEventListener('change', (e) => {
        this._systemTheme = e.matches ? 'dark' : 'light';
        if (localStorage.getItem(this._storageKey) === 'system') {
          this._applyTheme(this._systemTheme);
        }
      });
    }
  }

  _applyTheme(themeName) {
    const theme = this._themes[themeName];
    if (!theme) return;

    this._currentTheme = themeName;

    const root = document.documentElement;
    Object.entries(theme.colors).forEach(([key, value]) => {
      root.style.setProperty(key, value);
    });

    root.classList.remove('theme-light', 'theme-dark');
    root.classList.add(`theme-${themeName}`);

    const themeIndex = Object.keys(this._themes).indexOf(themeName);
    const totalThemes = Object.keys(this._themes).length;
    if (themeIndex >= 0 && totalThemes > 0) {
      const position = themeIndex / totalThemes;
      this._indicator.style.transform = `translateX(${position * 100}%)`;
    }

    localStorage.setItem(this._storageKey, themeName);

    this.dispatchEvent(new CustomEvent('theme-change', {
      detail: {
        theme: themeName,
        colors: theme.colors
      }
    }));
  }

  _updateActiveButton(themeName) {
    this._buttons.forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-theme') === themeName);
    });
  }

  setTheme(themeName) {
    let resolvedTheme = themeName;
    if (themeName === 'system') {
      resolvedTheme = this._systemTheme;
    }
    this._applyTheme(resolvedTheme);
    this._updateActiveButton(themeName);
  }

  getCurrentTheme() {
    return this._currentTheme;
  }

  addTheme(name, config) {
    this._themes[name] = config;
    this._render();
    this._attachEventListeners();
  }

  removeTheme(name) {
    delete this._themes[name];
    this._render();
    this._attachEventListeners();
  }

  getThemes() {
    return { ...this._themes };
  }
}

customElements.define('k-theme-switcher', KThemeSwitcher);