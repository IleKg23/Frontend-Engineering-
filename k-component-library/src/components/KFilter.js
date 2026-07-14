
class KFilter extends HTMLElement {
  constructor() {
    super();
    this._shadowRoot = this.attachShadow({ mode: 'open' });
    this._data = [];
    this._filteredData = [];
    this._fields = [];
    this._pageSize = 50;
    this._currentPage = 0;
    this._bufferSize = 20;
    this._filters = {};
    this._sortField = null;
    this._sortOrder = 'asc';
    this._renderCache = new Map();
    this._debounceTimer = null;
  }

  connectedCallback() {
    this._parseConfig();
    this._setupShadowDOM();
    this._render();
    this._attachEventListeners();
    this._setupVirtualization();
    this._updateResults();
  }

  _parseConfig() {
    let dataAttr = this.getAttribute('data');
    if (dataAttr) {
      try {
        this._data = JSON.parse(dataAttr);
      } catch (e) {
        console.warn('Invalid data JSON:', e);
      }
    }

    let fieldsAttr = this.getAttribute('fields');
    if (fieldsAttr) {
      try {
        this._fields = JSON.parse(fieldsAttr);
      } catch (e) {
        console.warn('Invalid fields JSON:', e);
      }
    }

    const bufferAttr = this.getAttribute('buffer-size');
    if (bufferAttr) {
      this._bufferSize = parseInt(bufferAttr) || 20;
    }

    const pageAttr = this.getAttribute('page-size');
    if (pageAttr) {
      this._pageSize = parseInt(pageAttr) || 50;
    }
  }

  _setupShadowDOM() {
    const styles = `
      :host {
        display: block;
        --primary-color: #3b82f6;
        --border-color: #e5e7eb;
        --bg-color: #ffffff;
        --text-color: #111827;
        --text-muted: #6b7280;
        --hover-bg: #f3f4f6;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }
      
      .filter-container {
        background: var(--bg-color);
        border-radius: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        overflow: hidden;
      }
      
      .filter-controls {
        padding: 1.5rem;
        border-bottom: 1px solid var(--border-color);
        display: flex;
        flex-wrap: wrap;
        gap: 1rem;
        align-items: center;
      }
      
      .filter-search {
        flex: 1;
        min-width: 200px;
        position: relative;
      }
      
      .filter-search input {
        width: 100%;
        padding: 0.625rem 1rem;
        padding-left: 2.5rem;
        border: 2px solid var(--border-color);
        border-radius: 0.5rem;
        font-size: 0.95rem;
        transition: border-color 0.15s ease-in-out;
        background: white;
        color: var(--text-color);
      }
      
      .filter-search input:focus {
        outline: none;
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
      }
      
      .filter-search .search-icon {
        position: absolute;
        left: 0.75rem;
        top: 50%;
        transform: translateY(-50%);
        color: var(--text-muted);
      }
      
      .filter-filters {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
      }
      
      .filter-select {
        padding: 0.5rem 1rem;
        border: 2px solid var(--border-color);
        border-radius: 0.5rem;
        background: white;
        font-size: 0.9rem;
        color: var(--text-color);
        cursor: pointer;
        min-width: 120px;
      }
      
      .filter-select:focus {
        outline: none;
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
      }
      
      .filter-results {
        padding: 1.5rem;
        min-height: 400px;
        position: relative;
      }
      
      .filter-stats {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
        color: var(--text-muted);
        font-size: 0.9rem;
      }
      
      .filter-stats strong {
        color: var(--text-color);
      }
      
      .filter-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
        gap: 1.5rem;
        position: relative;
      }
      
      .filter-item {
        background: white;
        border: 1px solid var(--border-color);
        border-radius: 0.75rem;
        padding: 1.25rem;
        transition: all 0.2s ease-in-out;
        cursor: pointer;
        animation: fadeIn 0.3s ease-out;
      }
      
      .filter-item:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        border-color: var(--primary-color);
      }
      
      .filter-item .title {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--text-color);
        margin-bottom: 0.5rem;
      }
      
      .filter-item .description {
        font-size: 0.9rem;
        color: var(--text-muted);
        line-height: 1.5;
      }
      
      .filter-item .meta {
        margin-top: 0.75rem;
        display: flex;
        gap: 0.75rem;
        flex-wrap: wrap;
      }
      
      .filter-item .tag {
        background: #f3f4f6;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.75rem;
        color: var(--text-muted);
      }
      
      .filter-empty {
        text-align: center;
        padding: 3rem;
        color: var(--text-muted);
        grid-column: 1 / -1;
      }
      
      .filter-empty .empty-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
      }
      
      @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
      }
      
      .filter-pagination {
        display: flex;
        justify-content: center;
        gap: 0.5rem;
        padding: 1rem 0;
        grid-column: 1 / -1;
      }
      
      .filter-pagination button {
        padding: 0.5rem 1rem;
        border: 1px solid var(--border-color);
        border-radius: 0.375rem;
        background: white;
        cursor: pointer;
        transition: all 0.15s ease-in-out;
        color: var(--text-color);
      }
      
      .filter-pagination button:hover:not(:disabled) {
        background: var(--hover-bg);
        border-color: var(--primary-color);
      }
      
      .filter-pagination button.active {
        background: var(--primary-color);
        color: white;
        border-color: var(--primary-color);
      }
      
      .filter-pagination button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
      }
      
      @media (max-width: 640px) {
        .filter-controls {
          flex-direction: column;
        }
        .filter-search {
          width: 100%;
        }
        .filter-grid {
          grid-template-columns: 1fr;
        }
      }
    `;

    const styleElement = document.createElement('style');
    styleElement.textContent = styles;
    this._shadowRoot.appendChild(styleElement);
  }

  _render() {
    const container = document.createElement('div');
    container.className = 'filter-container';

    const controls = document.createElement('div');
    controls.className = 'filter-controls';

    const search = document.createElement('div');
    search.className = 'filter-search';
    search.innerHTML = `
      <span class="search-icon">🔍</span>
      <input type="text" placeholder="Search..." aria-label="Search">
    `;
    controls.appendChild(search);

    const filters = document.createElement('div');
    filters.className = 'filter-filters';
    this._fields.forEach(field => {
      if (field.filterable) {
        const select = document.createElement('select');
        select.className = 'filter-select';
        select.setAttribute('data-field', field.key);
        select.innerHTML = `<option value="">${field.label}</option>`;
        filters.appendChild(select);
      }
    });
    controls.appendChild(filters);

    const results = document.createElement('div');
    results.className = 'filter-results';

    const stats = document.createElement('div');
    stats.className = 'filter-stats';
    stats.innerHTML = `
      <span>Showing <strong id="filter-count">0</strong> results</span>
      <span id="filter-time">0ms</span>
    `;
    results.appendChild(stats);

    const grid = document.createElement('div');
    grid.className = 'filter-grid';
    results.appendChild(grid);

    container.appendChild(controls);
    container.appendChild(results);

    this._shadowRoot.appendChild(container);

    this._searchInput = search.querySelector('input');
    this._filterSelects = filters.querySelectorAll('select');
    this._grid = grid;
    this._countEl = stats.querySelector('#filter-count');
    this._timeEl = stats.querySelector('#filter-time');
  }

  _attachEventListeners() {
    this._searchInput.addEventListener('input', (e) => {
      clearTimeout(this._debounceTimer);
      this._debounceTimer = setTimeout(() => {
        this._updateFilters('search', e.target.value);
        this._updateResults();
      }, 300);
    });

    this._filterSelects.forEach(select => {
      select.addEventListener('change', (e) => {
        const field = e.target.getAttribute('data-field');
        this._updateFilters(field, e.target.value);
        this._updateResults();
      });
    });
  }

  _setupVirtualization() {
    this._observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const index = parseInt(entry.target.getAttribute('data-index'));
          this._loadMore(index);
        }
      });
    }, {
      root: null,
      rootMargin: '100px',
      threshold: 0.1
    });
  }

  _updateFilters(key, value) {
    if (key === 'search') {
      if (value) {
        this._filters.search = value;
      } else {
        delete this._filters.search;
      }
    } else {
      if (value) {
        this._filters[key] = value;
      } else {
        delete this._filters[key];
      }
    }
  }

  _updateResults() {
    const startTime = performance.now();

    this._filteredData = this._applyFilters(this._data);

    if (this._sortField) {
      this._filteredData = this._applySort(this._filteredData);
    }

    const endTime = performance.now();
    this._timeEl.textContent = `${Math.round(endTime - startTime)}ms`;
    this._countEl.textContent = this._filteredData.length;

    this._renderItems(this._filteredData);

    this.dispatchEvent(new CustomEvent('filter-update', {
      detail: {
        results: this._filteredData,
        filters: this._filters,
        count: this._filteredData.length
      }
    }));
  }

  _applyFilters(data) {
    return data.filter(item => {
      if (this._filters.search) {
        const searchTerm = this._filters.search.toLowerCase();
        const matchesSearch = this._fields.some(field => {
          const value = this._getNestedValue(item, field.key);
          if (typeof value === 'string') {
            return value.toLowerCase().includes(searchTerm);
          }
          if (typeof value === 'number') {
            return String(value).includes(searchTerm);
          }
          return false;
        });
        if (!matchesSearch) return false;
      }

      for (const [key, value] of Object.entries(this._filters)) {
        if (key === 'search') continue;
        const itemValue = this._getNestedValue(item, key);
        if (itemValue !== value) return false;
      }

      return true;
    });
  }

  _applySort(data) {
    return [...data].sort((a, b) => {
      const aVal = this._getNestedValue(a, this._sortField);
      const bVal = this._getNestedValue(b, this._sortField);

      if (typeof aVal === 'string' && typeof bVal === 'string') {
        const comparison = aVal.localeCompare(bVal);
        return this._sortOrder === 'asc' ? comparison : -comparison;
      }

      if (aVal < bVal) return this._sortOrder === 'asc' ? -1 : 1;
      if (aVal > bVal) return this._sortOrder === 'asc' ? 1 : -1;
      return 0;
    });
  }

  _getNestedValue(obj, path) {
    return path.split('.').reduce((current, key) => {
      return current && current[key] !== undefined ? current[key] : undefined;
    }, obj);
  }

  _renderItems(items) {
    const startIndex = this._currentPage * this._pageSize;
    const endIndex = Math.min(startIndex + this._pageSize, items.length);
    const pageItems = items.slice(startIndex, endIndex);

    this._grid.innerHTML = '';

    if (pageItems.length === 0) {
      this._grid.innerHTML = `
        <div class="filter-empty">
          <div class="empty-icon">🔍</div>
          <h3>No results found</h3>
          <p>Try adjusting your filters</p>
        </div>
      `;
      return;
    }

    pageItems.forEach((item, index) => {
      const card = this._createCard(item, index + startIndex);
      this._grid.appendChild(card);
      
      if (index + startIndex >= this._filteredData.length - this._bufferSize) {
        this._observer.observe(card);
      }
    });

    if (items.length > this._pageSize) {
      this._renderPagination(items.length);
    }
  }

  _createCard(item, index) {
    const card = document.createElement('div');
    card.className = 'filter-item';
    card.setAttribute('data-index', index);

    const titleField = this._fields.find(f => f.primary) || this._fields[0];
    const title = this._getNestedValue(item, titleField.key);

    card.innerHTML = `
      <div class="title">${title || 'Untitled'}</div>
      ${this._getCardContent(item)}
      <div class="meta">
        ${this._getCardTags(item)}
      </div>
    `;

    card.addEventListener('click', () => {
      this.dispatchEvent(new CustomEvent('item-select', {
        detail: { item, index }
      }));
    });

    return card;
  }

  _getCardContent(item) {
    const fields = this._fields.filter(f => f.display && !f.primary);
    return fields.map(field => `
      <div class="description">
        ${field.label}: ${this._getNestedValue(item, field.key) || 'N/A'}
      </div>
    `).join('');
  }

  _getCardTags(item) {
    const tagFields = this._fields.filter(f => f.taggable);
    return tagFields.map(field => {
      const value = this._getNestedValue(item, field.key);
      return value ? `<span class="tag">${value}</span>` : '';
    }).join('');
  }

  _renderPagination(total) {
    const totalPages = Math.ceil(total / this._pageSize);
    const pagination = document.createElement('div');
    pagination.className = 'filter-pagination';

    for (let i = 0; i < Math.min(totalPages, 10); i++) {
      const button = document.createElement('button');
      button.textContent = i + 1;
      if (i === this._currentPage) {
        button.className = 'active';
      }
      button.addEventListener('click', () => {
        this._currentPage = i;
        this._updateResults();
      });
      pagination.appendChild(button);
    }

    this._grid.appendChild(pagination);
  }

  _loadMore(index) {
    const nextPage = Math.ceil(index / this._pageSize);
    if (nextPage > this._currentPage) {
      this._currentPage = nextPage;
      this._renderItems(this._filteredData);
    }
  }

  _toggleSort(field) {
    if (this._sortField === field) {
      this._sortOrder = this._sortOrder === 'asc' ? 'desc' : 'asc';
    } else {
      this._sortField = field;
      this._sortOrder = 'asc';
    }
  }

  setData(data) {
    this._data = data;
    this._updateResults();
  }

  addField(field) {
    this._fields.push(field);
    this._render();
    this._attachEventListeners();
  }
}

customElements.define('k-filter', KFilter);