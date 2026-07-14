
class KFormValidator extends HTMLElement {
  constructor() {
    super();
    this._shadowRoot = this.attachShadow({ mode: 'open' });
    this._rules = {};
    this._errors = new Map();
    this._validators = new Map();
    this._asyncValidators = new Map();
    this._debounceTimers = new Map();
    this._formId = 'k-form';
  }

  connectedCallback() {
    this._setupShadowDOM();
    this._parseAttributes();
    this._attachFormListeners();
    this._render();
  }

  _setupShadowDOM() {
    const styles = `
      :host {
        display: block;
        --error-color: #dc3545;
        --success-color: #28a745;
        --input-border: #ced4da;
        --input-focus: #80bdff;
      }
      
      .form-group { margin-bottom: 1.5rem; position: relative; }
      .form-label { display: block; margin-bottom: 0.5rem; font-weight: 600; color: #333; font-size: 0.9rem; }
      .form-control {
        display: block;
        width: 100%;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        line-height: 1.5;
        color: #495057;
        background-color: #fff;
        border: 2px solid var(--input-border);
        border-radius: 0.375rem;
        transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
        box-sizing: border-box;
      }
      .form-control:focus {
        border-color: var(--input-focus);
        outline: 0;
        box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
      }
      .form-control.is-valid {
        border-color: var(--success-color);
        background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 8 8'%3e%3cpath fill='%2328a745' d='M2.3 6.73L.6 4.53c-.4-1.04.46-1.4 1.1-.8l1.1 1.4 3.4-3.8c.6-.63 1.6-.27 1.2.7l-4 4.6c-.43.5-.8.4-1.1.1z'/%3e%3c/svg%3e");
        background-repeat: no-repeat;
        background-position: right calc(0.375em + 0.1875rem) center;
        background-size: calc(0.75em + 0.375rem) calc(0.75em + 0.375rem);
        padding-right: calc(1.5em + 0.75rem);
      }
      .form-control.is-invalid {
        border-color: var(--error-color);
        background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12' width='12' height='12' fill='none' stroke='%23dc3545'%3e%3ccircle cx='6' cy='6' r='4.5'/%3e%3cpath stroke-linejoin='round' d='M5.8 3.6h.4L6 6.5z'/%3e%3ccircle cx='6' cy='8.2' r='.6' fill='%23dc3545' stroke='none'/%3e%3c/svg%3e");
        background-repeat: no-repeat;
        background-position: right calc(0.375em + 0.1875rem) center;
        background-size: calc(0.75em + 0.375rem) calc(0.75em + 0.375rem);
        padding-right: calc(1.5em + 0.75rem);
      }
      .invalid-feedback { display: none; width: 100%; margin-top: 0.25rem; font-size: 0.875rem; color: var(--error-color); }
      .invalid-feedback.show { display: block; }
      .valid-feedback { display: none; width: 100%; margin-top: 0.25rem; font-size: 0.875rem; color: var(--success-color); }
      .valid-feedback.show { display: block; }
      .async-loading {
        display: inline-block;
        width: 1rem;
        height: 1rem;
        border: 2px solid #f3f3f3;
        border-top: 2px solid #3498db;
        border-radius: 50%;
        animation: spin 0.8s linear infinite;
        margin-left: 0.5rem;
      }
      @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
      }
      .validation-summary {
        padding: 1rem;
        border-radius: 0.375rem;
        margin-bottom: 1rem;
      }
      .validation-summary.error {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
      }
      .validation-summary.success {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
      }
      .submit-btn {
        padding: 0.75rem 2rem;
        font-size: 1rem;
        font-weight: 600;
        color: #fff;
        background-color: #007bff;
        border: none;
        border-radius: 0.375rem;
        cursor: pointer;
        transition: background-color 0.15s ease-in-out;
      }
      .submit-btn:hover { background-color: #0056b3; }
      .submit-btn:disabled { opacity: 0.65; cursor: not-allowed; }
    `;

    const styleElement = document.createElement('style');
    styleElement.textContent = styles;
    this._shadowRoot.appendChild(styleElement);
  }

  _parseAttributes() {
    this._formId = this.getAttribute('form-id') || 'k-form';
    const rulesAttr = this.getAttribute('rules');
    if (rulesAttr) {
      try {
        this._rules = JSON.parse(rulesAttr);
      } catch (e) {
        console.warn('Invalid rules JSON:', e);
      }
    }
  }

  _attachFormListeners() {
    const form = document.getElementById(this._formId);
    if (!form) {
      console.warn(`Form with ID "${this._formId}" not found`);
      return;
    }

    form.addEventListener('input', this._handleInput.bind(this));
    form.addEventListener('change', this._handleInput.bind(this));
    form.addEventListener('submit', this._handleSubmit.bind(this));

    this._initializeFields(form);
  }

  _initializeFields(form) {
    const fields = form.querySelectorAll('[name]');
    fields.forEach(field => {
      const fieldName = field.getAttribute('name');
      if (this._rules[fieldName]) {
        this._setupFieldValidation(field, fieldName);
      }
    });
  }

  _setupFieldValidation(field, fieldName) {
    const rules = this._rules[fieldName];
    const validators = this._buildValidators(rules);
    this._validators.set(fieldName, validators);
    
    if (rules.async) {
      this._asyncValidators.set(fieldName, rules.async);
    }

    const feedbackContainer = document.createElement('div');
    feedbackContainer.className = 'invalid-feedback';
    feedbackContainer.id = `${fieldName}-feedback`;
    field.parentNode.appendChild(feedbackContainer);
  }

  _buildValidators(rules) {
    const validators = [];

    if (rules.required) {
      validators.push((value) => {
        if (!value || value.trim() === '') {
          return { valid: false, message: rules.requiredMessage || 'This field is required' };
        }
        return { valid: true };
      });
    }

    if (rules.email) {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      validators.push((value) => {
        if (value && !emailRegex.test(value)) {
          return { valid: false, message: rules.emailMessage || 'Please enter a valid email address' };
        }
        return { valid: true };
      });
    }

    if (rules.minLength) {
      validators.push((value) => {
        if (value && value.length < rules.minLength) {
          return { valid: false, message: rules.minLengthMessage || `Minimum ${rules.minLength} characters required` };
        }
        return { valid: true };
      });
    }

    if (rules.maxLength) {
      validators.push((value) => {
        if (value && value.length > rules.maxLength) {
          return { valid: false, message: rules.maxLengthMessage || `Maximum ${rules.maxLength} characters allowed` };
        }
        return { valid: true };
      });
    }

    if (rules.pattern) {
      const patternRegex = new RegExp(rules.pattern);
      validators.push((value) => {
        if (value && !patternRegex.test(value)) {
          return { valid: false, message: rules.patternMessage || 'Invalid format' };
        }
        return { valid: true };
      });
    }

    if (rules.custom) {
      validators.push((value, formData) => {
        const result = rules.custom(value, formData);
        if (typeof result === 'string') {
          return { valid: false, message: result };
        }
        return result === true ? { valid: true } : { valid: false, message: 'Invalid value' };
      });
    }

    if (rules.match) {
      validators.push((value, formData) => {
        const matchValue = formData.get(rules.match);
        if (value !== matchValue) {
          return { valid: false, message: rules.matchMessage || 'Values do not match' };
        }
        return { valid: true };
      });
    }

    return validators;
  }

  _handleInput(event) {
    const field = event.target;
    const fieldName = field.getAttribute('name');
    if (!fieldName || !this._validators.has(fieldName)) return;

    clearTimeout(this._debounceTimers.get(fieldName));
    const timer = setTimeout(() => {
      this._validateField(fieldName, field);
    }, 300);
    this._debounceTimers.set(fieldName, timer);
  }

  async _validateField(fieldName, field) {
    const form = field.closest('form');
    const formData = new FormData(form);
    const value = formData.get(fieldName);
    const validators = this._validators.get(fieldName) || [];

    let firstError = null;
    for (const validator of validators) {
      const result = validator(value, formData);
      if (!result.valid) {
        firstError = result;
        break;
      }
    }

    if (!firstError && this._asyncValidators.has(fieldName)) {
      const asyncFn = this._asyncValidators.get(fieldName);
      try {
        this._setFieldLoading(field, true);
        const asyncResult = await asyncFn(value, formData);
        this._setFieldLoading(field, false);
        if (typeof asyncResult === 'string') {
          firstError = { valid: false, message: asyncResult };
        } else if (asyncResult === false) {
          firstError = { valid: false, message: 'Invalid value' };
        }
      } catch (error) {
        this._setFieldLoading(field, false);
        firstError = { valid: false, message: 'Validation error occurred' };
        console.error('Async validation error:', error);
      }
    }

    this._updateFieldState(field, firstError);
    this._updateSummary();

    return { valid: !firstError, error: firstError };
  }

  _setFieldLoading(field, loading) {
    if (loading) {
      field.classList.add('is-loading');
      const spinner = document.createElement('span');
      spinner.className = 'async-loading';
      spinner.id = `${field.getAttribute('name')}-spinner`;
      field.parentNode.appendChild(spinner);
    } else {
      field.classList.remove('is-loading');
      const spinner = document.getElementById(`${field.getAttribute('name')}-spinner`);
      if (spinner) spinner.remove();
    }
  }

  _updateFieldState(field, error) {
    const feedback = document.getElementById(`${field.getAttribute('name')}-feedback`);
    if (!feedback) return;

    if (error) {
      field.classList.remove('is-valid');
      field.classList.add('is-invalid');
      feedback.textContent = error.message;
      feedback.className = 'invalid-feedback show';
      this._errors.set(field.getAttribute('name'), error);
    } else {
      field.classList.remove('is-invalid');
      field.classList.add('is-valid');
      feedback.className = 'invalid-feedback';
      feedback.textContent = '';
      this._errors.delete(field.getAttribute('name'));
    }
  }

  _updateSummary() {
    const summary = this._shadowRoot.querySelector('.validation-summary');
    if (!summary) return;

    if (this._errors.size === 0) {
      summary.className = 'validation-summary success';
      summary.textContent = '✓ All fields are valid!';
    } else {
      summary.className = 'validation-summary error';
      const errorMessages = Array.from(this._errors.values())
        .map(err => `• ${err.message}`)
        .join('\n');
      summary.textContent = `Please fix the following errors:\n${errorMessages}`;
    }
  }

  _handleSubmit(event) {
    event.preventDefault();
    const form = event.target;
    const fields = form.querySelectorAll('[name]');
    const validationPromises = [];

    fields.forEach(field => {
      const fieldName = field.getAttribute('name');
      if (this._validators.has(fieldName)) {
        validationPromises.push(this._validateField(fieldName, field));
      }
    });

    Promise.all(validationPromises)
      .then(results => {
        const allValid = results.every(r => r.valid);
        if (allValid) {
          this.dispatchEvent(new CustomEvent('form-valid', {
            detail: { formData: new FormData(form) }
          }));
          form.submit();
        } else {
          this.dispatchEvent(new CustomEvent('form-invalid', {
            detail: { errors: this._errors }
          }));
          const firstInvalid = form.querySelector('.is-invalid');
          if (firstInvalid) firstInvalid.focus();
        }
      });
  }

  _render() {
    const summary = document.createElement('div');
    summary.className = 'validation-summary';
    summary.textContent = 'Please fill in all required fields';
    this._shadowRoot.appendChild(summary);
  }

  addCustomRule(name, validator, message) {
    const fieldRules = this._rules[name] || {};
    fieldRules.custom = (value, formData) => {
      const result = validator(value, formData);
      if (typeof result === 'string') return result;
      return result ? true : message;
    };
    this._rules[name] = fieldRules;
  }
}

customElements.define('k-form-validator', KFormValidator);