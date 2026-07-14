
class KModal extends HTMLElement {
  constructor() {
    super();
    this._shadowRoot = this.attachShadow({ mode: 'open' });
    this._isOpen = false;
    this._zIndex = 1000;
    this._dragData = null;
    this._animations = {
      fade: 'fadeIn 0.3s ease-out',
      slide: 'slideIn 0.3s ease-out',
      scale: 'scaleIn 0.3s ease-out'
    };
    this._defaultConfig = {
      title: 'Modal Title',
      content: 'Modal content goes here',
      size: 'md',
      draggable: false,
      closeOnOverlay: true,
      animation: 'fade'
    };
  }

  connectedCallback() {
    this._parseConfig();
    this._setupShadowDOM();
    this._render();
    this._attachEventListeners();
    this._setupAccessibility();
    
    this.dispatchEvent(new CustomEvent('modal-created', {
      detail: { element: this },
      bubbles: true
    }));
  }

  _parseConfig() {
    this._config = {
      ...this._defaultConfig,
      title: this.getAttribute('title') || this._defaultConfig.title,
      content: this.getAttribute('content') || this._defaultConfig.content,
      size: this.getAttribute('size') || this._defaultConfig.size,
      draggable: this.hasAttribute('draggable'),
      closeOnOverlay: !this.hasAttribute('no-close-on-overlay'),
      animation: this.getAttribute('animation') || this._defaultConfig.animation
    };
  }

  _setupShadowDOM() {
    const styles = `
      :host {
        display: none;
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: var(--modal-z-index, 1000);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }
      
      .modal-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(4px);
        animation: overlayFade 0.3s ease-out;
        z-index: calc(var(--modal-z-index, 1000) - 1);
      }
      
      .modal-container {
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background: white;
        border-radius: 1rem;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
        max-height: 90vh;
        display: flex;
        flex-direction: column;
        width: 100%;
        z-index: var(--modal-z-index, 1000);
        transition: transform 0.3s ease-out, opacity 0.3s ease-out;
      }
      
      .modal-container.size-sm { max-width: 400px; }
      .modal-container.size-md { max-width: 600px; }
      .modal-container.size-lg { max-width: 800px; }
      .modal-container.size-xl { max-width: 1140px; }
      
      .modal-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1.25rem 1.5rem;
        border-bottom: 1px solid #e5e7eb;
        cursor: var(--cursor, default);
      }
      
      .modal-title {
        margin: 0;
        font-size: 1.25rem;
        font-weight: 600;
        color: #111827;
      }
      
      .modal-close {
        background: none;
        border: none;
        font-size: 1.5rem;
        cursor: pointer;
        color: #6b7280;
        padding: 0.25rem 0.5rem;
        border-radius: 0.375rem;
        transition: background-color 0.15s ease-in-out;
        line-height: 1;
      }
      
      .modal-close:hover {
        background-color: #f3f4f6;
        color: #111827;
      }
      
      .modal-body {
        padding: 1.5rem;
        overflow-y: auto;
        flex: 1;
        min-height: 100px;
      }
      
      .modal-footer {
        padding: 1.25rem 1.5rem;
        border-top: 1px solid #e5e7eb;
        display: flex;
        justify-content: flex-end;
        gap: 0.75rem;
      }
      
      .modal-footer .btn {
        padding: 0.5rem 1rem;
        border: none;
        border-radius: 0.375rem;
        font-size: 0.875rem;
        font-weight: 500;
        cursor: pointer;
        transition: background-color 0.15s ease-in-out;
      }
      
      .modal-footer .btn-primary {
        background-color: #3b82f6;
        color: white;
      }
      .modal-footer .btn-primary:hover { background-color: #2563eb; }
      
      .modal-footer .btn-secondary {
        background-color: #e5e7eb;
        color: #374151;
      }
      .modal-footer .btn-secondary:hover { background-color: #d1d5db; }
      
      .modal-footer .btn-danger {
        background-color: #ef4444;
        color: white;
      }
      .modal-footer .btn-danger:hover { background-color: #dc2626; }
      
      @keyframes overlayFade {
        from { opacity: 0; }
        to { opacity: 1; }
      }
      
      @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
      }
      
      @keyframes slideIn {
        from { transform: translate(-50%, -60%); }
        to { transform: translate(-50%, -50%); }
      }
      
      @keyframes scaleIn {
        from { transform: translate(-50%, -50%) scale(0.9); opacity: 0; }
        to { transform: translate(-50%, -50%) scale(1); opacity: 1; }
      }
      
      .modal-container.dragging {
        transition: none !important;
        cursor: grabbing;
      }
      
      .modal-container:focus {
        outline: 2px solid #3b82f6;
        outline-offset: 2px;
      }
      
      .modal-body::-webkit-scrollbar {
        width: 8px;
      }
      .modal-body::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 4px;
      }
      .modal-body::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 4px;
      }
      .modal-body::-webkit-scrollbar-thumb:hover {
        background: #555;
      }
    `;

    const styleElement = document.createElement('style');
    styleElement.textContent = styles;
    this._shadowRoot.appendChild(styleElement);
  }

  _render() {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.setAttribute('role', 'presentation');

    const container = document.createElement('div');
    container.className = `modal-container size-${this._config.size}`;
    container.setAttribute('role', 'dialog');
    container.setAttribute('aria-modal', 'true');
    container.setAttribute('aria-labelledby', 'modal-title');

    const header = document.createElement('div');
    header.className = 'modal-header';
    if (this._config.draggable) {
      header.style.cursor = 'grab';
    }

    const title = document.createElement('h2');
    title.className = 'modal-title';
    title.id = 'modal-title';
    title.textContent = this._config.title;

    const closeBtn = document.createElement('button');
    closeBtn.className = 'modal-close';
    closeBtn.setAttribute('aria-label', 'Close modal');
    closeBtn.innerHTML = '&times;';

    header.appendChild(title);
    header.appendChild(closeBtn);

    const body = document.createElement('div');
    body.className = 'modal-body';
    body.innerHTML = this._config.content;

    const footer = document.createElement('div');
    footer.className = 'modal-footer';

    const cancelBtn = document.createElement('button');
    cancelBtn.className = 'btn btn-secondary';
    cancelBtn.textContent = 'Cancel';
    
    const confirmBtn = document.createElement('button');
    confirmBtn.className = 'btn btn-primary';
    confirmBtn.textContent = 'Confirm';

    footer.appendChild(cancelBtn);
    footer.appendChild(confirmBtn);

    container.appendChild(header);
    container.appendChild(body);
    container.appendChild(footer);

    this._shadowRoot.appendChild(overlay);
    this._shadowRoot.appendChild(container);

    this._overlay = overlay;
    this._container = container;
    this._header = header;
    this._closeBtn = closeBtn;
    this._cancelBtn = cancelBtn;
    this._confirmBtn = confirmBtn;
  }

  _attachEventListeners() {
    this._closeBtn.addEventListener('click', () => this.close());
    this._cancelBtn.addEventListener('click', () => this.close());

    this._confirmBtn.addEventListener('click', () => {
      this.dispatchEvent(new CustomEvent('modal-confirm', {
        detail: { modal: this }
      }));
      this.close();
    });

    if (this._config.closeOnOverlay) {
      this._overlay.addEventListener('click', (e) => {
        if (e.target === this._overlay) {
          this.close();
        }
      });
    }

    document.addEventListener('keydown', this._handleKeydown.bind(this));

    if (this._config.draggable) {
      this._header.addEventListener('mousedown', this._startDrag.bind(this));
      document.addEventListener('mousemove', this._drag.bind(this));
      document.addEventListener('mouseup', this._stopDrag.bind(this));
    }
  }

  _setupAccessibility() {
    this._container.addEventListener('focus', (e) => {
      const focusable = this._container.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      if (focusable.length) {
        focusable[0].focus();
      }
    });

    this._container.setAttribute('tabindex', '0');
  }

  _handleKeydown(event) {
    if (!this._isOpen) return;

    switch (event.key) {
      case 'Escape':
        this.close();
        break;
      case 'Tab':
        const focusable = this._container.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
        if (focusable.length) {
          const first = focusable[0];
          const last = focusable[focusable.length - 1];
          if (event.shiftKey && document.activeElement === first) {
            event.preventDefault();
            last.focus();
          } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault();
            first.focus();
          }
        }
        break;
    }
  }

  _startDrag(event) {
    if (event.button !== 0) return;
    const rect = this._container.getBoundingClientRect();
    this._dragData = {
      x: event.clientX - rect.left,
      y: event.clientY - rect.top
    };
    this._container.classList.add('dragging');
    this._header.style.cursor = 'grabbing';
  }

  _drag(event) {
    if (!this._dragData) return;
    
    const x = event.clientX - this._dragData.x;
    const y = event.clientY - this._dragData.y;
    
    this._container.style.left = `${x}px`;
    this._container.style.top = `${y}px`;
    this._container.style.transform = 'none';
  }

  _stopDrag(event) {
    if (!this._dragData) return;
    this._dragData = null;
    this._container.classList.remove('dragging');
    this._header.style.cursor = 'grab';
  }

  open(options = {}) {
    if (this._isOpen) return;
    
    this._isOpen = true;
    this.style.display = 'block';
    
    if (options.content) {
      this._config.content = options.content;
      this._shadowRoot.querySelector('.modal-body').innerHTML = options.content;
    }
    if (options.title) {
      this._config.title = options.title;
      this._shadowRoot.querySelector('.modal-title').textContent = options.title;
    }
    if (options.size) {
      this._config.size = options.size;
      this._container.className = `modal-container size-${options.size}`;
    }

    this._zIndex = this._getNextZIndex();
    this.style.setProperty('--modal-z-index', this._zIndex);
    this._overlay.style.setProperty('z-index', this._zIndex - 1);

    const animation = this._animations[this._config.animation] || this._animations.fade;
    this._container.style.animation = animation;

    this.dispatchEvent(new CustomEvent('modal-open', {
      detail: { modal: this }
    }));

    setTimeout(() => {
      this._container.focus();
    }, 100);

    this._updateStack();
  }

  close() {
    if (!this._isOpen) return;
    
    this._isOpen = false;
    this.style.display = 'none';
    
    this.dispatchEvent(new CustomEvent('modal-close', {
      detail: { modal: this }
    }));

    this._updateStack();
  }

  _getNextZIndex() {
    const modals = document.querySelectorAll('k-modal');
    let maxZ = 1000;
    modals.forEach(modal => {
      const z = parseInt(modal.style.getPropertyValue('--modal-z-index')) || 1000;
      if (z > maxZ) maxZ = z;
    });
    return maxZ + 1;
  }

  _updateStack() {
    const modals = Array.from(document.querySelectorAll('k-modal'))
      .filter(m => m._isOpen)
      .sort((a, b) => {
        const za = parseInt(a.style.getPropertyValue('--modal-z-index')) || 1000;
        const zb = parseInt(b.style.getPropertyValue('--modal-z-index')) || 1000;
        return za - zb;
      });

    modals.forEach((modal, index) => {
      const zIndex = 1000 + index;
      modal.style.setProperty('--modal-z-index', zIndex);
      modal._overlay.style.setProperty('z-index', zIndex - 1);
    });
  }

  setContent(content) {
    this._config.content = content;
    this._shadowRoot.querySelector('.modal-body').innerHTML = content;
  }

  addButton(config) {
    const footer = this._shadowRoot.querySelector('.modal-footer');
    const button = document.createElement('button');
    button.className = `btn ${config.className || 'btn-secondary'}`;
    button.textContent = config.text;
    if (config.onClick) {
      button.addEventListener('click', (e) => {
        config.onClick(e, this);
      });
    }
    footer.appendChild(button);
  }

  setSize(size) {
    this._config.size = size;
    this._container.className = `modal-container size-${size}`;
  }
}

customElements.define('k-modal', KModal);

class ModalStack {
  constructor() {
    this._modals = [];
    this._setupGlobalListener();
  }

  _setupGlobalListener() {
    document.addEventListener('modal-created', (e) => {
      this._modals.push(e.detail.element);
    });

    document.addEventListener('modal-open', (e) => {
      this._updateStack();
    });

    document.addEventListener('modal-close', (e) => {
      const index = this._modals.indexOf(e.detail.modal);
      if (index > -1) {
        this._modals.splice(index, 1);
      }
      this._updateStack();
    });
  }

  _updateStack() {
    const openModals = this._modals.filter(m => m._isOpen);
    openModals.forEach((modal, index) => {
      const zIndex = 1000 + index;
      modal.style.setProperty('--modal-z-index', zIndex);
      modal._overlay.style.setProperty('z-index', zIndex - 1);
    });
  }

  getActiveModal() {
    const openModals = this._modals.filter(m => m._isOpen);
    return openModals[openModals.length - 1] || null;
  }

  closeAll() {
    this._modals.forEach(modal => modal.close());
  }
}

const modalStack = new ModalStack();