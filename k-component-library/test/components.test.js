
const { JSDOM } = require('jsdom');
const { window } = new JSDOM('<!DOCTYPE html><html><body></body></html>');

global.window = window;
global.document = window.document;
global.HTMLElement = window.HTMLElement;
global.customElements = window.customElements;
global.CustomEvent = window.CustomEvent;
global.FormData = window.FormData;
global.localStorage = {
    getItem: jest.fn(),
    setItem: jest.fn(),
    clear: jest.fn()
};

require('../src/components/KFormValidator.js');
require('../src/components/KModal.js');
require('../src/components/KFilter.js');
require('../src/components/KThemeSwitcher.js');

describe('K-Vanilla Components Library', () => {

    describe('KFormValidator', () => {
        let validator;
        let form;

        beforeEach(() => {
            document.body.innerHTML = `
                <form id="testForm">
                    <input type="text" name="username" id="username">
                    <input type="email" name="email" id="email">
                    <input type="password" name="password" id="password">
                    <input type="password" name="confirm" id="confirm">
                    <button type="submit">Submit</button>
                </form>
                <k-form-validator id="testValidator" form-id="testForm"></k-form-validator>
            `;

            validator = document.getElementById('testValidator');
            form = document.getElementById('testForm');
        });

        test('should create validator instance', () => {
            expect(validator).toBeDefined();
            expect(validator._rules).toBeDefined();
            expect(validator._errors).toBeDefined();
            expect(validator._validators).toBeDefined();
        });

        test('should validate required fields', async () => {
            const rules = {
                username: { required: true, requiredMessage: 'Username is required' }
            };
            validator._rules = rules;
            validator._validators.set('username', validator._buildValidators(rules.username));

            const username = document.getElementById('username');
            username.value = '';

            const result = await validator._validateField('username', username);
            expect(result.valid).toBe(false);
            expect(result.error.message).toBe('Username is required');

            username.value = 'testuser';
            const result2 = await validator._validateField('username', username);
            expect(result2.valid).toBe(true);
        });

        test('should validate email format', async () => {
            const rules = {
                email: { email: true, emailMessage: 'Invalid email' }
            };
            validator._rules = rules;
            validator._validators.set('email', validator._buildValidators(rules.email));

            const email = document.getElementById('email');
            email.value = 'invalid-email';

            const result = await validator._validateField('email', email);
            expect(result.valid).toBe(false);
            expect(result.error.message).toBe('Invalid email');

            email.value = 'valid@email.com';
            const result2 = await validator._validateField('email', email);
            expect(result2.valid).toBe(true);
        });

        test('should validate minLength', async () => {
            const rules = {
                password: {
                    minLength: 8,
                    minLengthMessage: 'Minimum 8 characters'
                }
            };
            validator._rules = rules;
            validator._validators.set('password', validator._buildValidators(rules.password));

            const password = document.getElementById('password');
            password.value = '123';

            const result = await validator._validateField('password', password);
            expect(result.valid).toBe(false);
            expect(result.error.message).toBe('Minimum 8 characters');

            password.value = '12345678';
            const result2 = await validator._validateField('password', password);
            expect(result2.valid).toBe(true);
        });

        test('should validate password match', async () => {
            const rules = {
                password: { required: true },
                confirm: {
                    match: 'password',
                    matchMessage: 'Passwords do not match'
                }
            };

            validator._rules = rules;
            validator._validators.set('confirm', validator._buildValidators(rules.confirm));

            const password = document.getElementById('password');
            const confirm = document.getElementById('confirm');

            password.value = 'secret123';
            confirm.value = 'secret456';

            const result = await validator._validateField('confirm', confirm);
            expect(result.valid).toBe(false);
            expect(result.error.message).toBe('Passwords do not match');

            confirm.value = 'secret123';
            const result2 = await validator._validateField('confirm', confirm);
            expect(result2.valid).toBe(true);
        });

        test('should dispatch form-valid event on valid submission', (done) => {
            const rules = {
                username: { required: true },
                email: { required: true }
            };

            validator._rules = rules;
            validator._validators.set('username', validator._buildValidators(rules.username));
            validator._validators.set('email', validator._buildValidators(rules.email));

            document.getElementById('username').value = 'testuser';
            document.getElementById('email').value = 'test@email.com';

            validator.addEventListener('form-valid', (e) => {
                expect(e.detail.formData).toBeDefined();
                done();
            });

            form.dispatchEvent(new Event('submit', { cancelable: true }));
        });

        test('should add custom rule via addCustomRule method', () => {
            validator.addCustomRule('username', (value) => {
                return value.length > 5;
            }, 'Username too short');

            expect(validator._rules.username.custom).toBeDefined();

            const result1 = validator._rules.username.custom('abc');
            expect(result1).toBe('Username too short');

            const result2 = validator._rules.username.custom('abcdef');
            expect(result2).toBe(true);
        });
    });

    describe('KModal', () => {
        let modal;

        beforeEach(() => {
            document.body.innerHTML = `
                <k-modal id="testModal" title="Test Modal" content="<p>Test content</p>"></k-modal>
            `;
            modal = document.getElementById('testModal');
        });

        test('should create modal instance', () => {
            expect(modal).toBeDefined();
            expect(modal._isOpen).toBe(false);
            expect(modal._config).toBeDefined();
            expect(modal._config.title).toBe('Test Modal');
        });

        test('should open modal', () => {
            modal.open();
            expect(modal._isOpen).toBe(true);
            expect(modal.style.display).toBe('block');
        });

        test('should close modal', () => {
            modal.open();
            expect(modal._isOpen).toBe(true);

            modal.close();
            expect(modal._isOpen).toBe(false);
            expect(modal.style.display).toBe('none');
        });

        test('should set content', () => {
            const newContent = '<p>New content</p>';
            modal.setContent(newContent);
            expect(modal._config.content).toBe(newContent);
            expect(modal._shadowRoot.querySelector('.modal-body').innerHTML).toBe(newContent);
        });

        test('should set size', () => {
            modal.setSize('lg');
            expect(modal._config.size).toBe('lg');
            expect(modal._container.className).toContain('size-lg');
        });

        test('should add button', () => {
            const buttonConfig = {
                text: 'Custom Button',
                className: 'btn-custom',
                onClick: jest.fn()
            };

            modal.addButton(buttonConfig);
            const buttons = modal._shadowRoot.querySelectorAll('.modal-footer .btn');
            const addedButton = buttons[buttons.length - 1];

            expect(addedButton.textContent).toBe('Custom Button');
            expect(addedButton.className).toContain('btn-custom');
        });

        test('should handle draggable attribute', () => {
            document.body.innerHTML = `
                <k-modal id="draggableModal" draggable title="Draggable"></k-modal>
            `;
            const draggableModal = document.getElementById('draggableModal');

            expect(draggableModal._config.draggable).toBe(true);
            expect(draggableModal._header.style.cursor).toBe('grab');
        });

        test('should dispatch modal-open event', (done) => {
            modal.addEventListener('modal-open', (e) => {
                expect(e.detail.modal).toBe(modal);
                done();
            });
            modal.open();
        });

        test('should dispatch modal-close event', (done) => {
            modal.open();
            modal.addEventListener('modal-close', (e) => {
                expect(e.detail.modal).toBe(modal);
                done();
            });
            modal.close();
        });
    });

    describe('KFilter', () => {
        let filter;
        const testData = [
            { id: 1, name: 'JavaScript', category: 'Book', author: 'John' },
            { id: 2, name: 'CSS Guide', category: 'Tutorial', author: 'Jane' },
            { id: 3, name: 'React Basics', category: 'Article', author: 'John' },
            { id: 4, name: 'HTML Mastery', category: 'Book', author: 'Jane' }
        ];

        const testFields = [
            { key: 'name', label: 'Name', primary: true, display: true, filterable: true },
            { key: 'category', label: 'Category', display: true, filterable: true, taggable: true },
            { key: 'author', label: 'Author', display: true }
        ];

        beforeEach(() => {
            document.body.innerHTML = `
                <k-filter id="testFilter"></k-filter>
            `;
            filter = document.getElementById('testFilter');
            filter._data = testData;
            filter._fields = testFields;
        });

        test('should create filter instance', () => {
            expect(filter).toBeDefined();
            expect(filter._data).toEqual(testData);
            expect(filter._fields).toEqual(testFields);
        });

        test('should filter by search term', () => {
            filter._filters.search = 'JavaScript';
            const results = filter._applyFilters(testData);
            expect(results.length).toBe(1);
            expect(results[0].name).toBe('JavaScript');
        });

        test('should filter by field value', () => {
            filter._filters.category = 'Book';
            const results = filter._applyFilters(testData);
            expect(results.length).toBe(2);
            expect(results[0].category).toBe('Book');
            expect(results[1].category).toBe('Book');
        });

        test('should apply multiple filters', () => {
            filter._filters.search = 'John';
            filter._filters.category = 'Book';
            const results = filter._applyFilters(testData);
            expect(results.length).toBe(1);
            expect(results[0].name).toBe('JavaScript');
        });

        test('should sort data', () => {
            filter._sortField = 'name';
            filter._sortOrder = 'asc';
            const sorted = filter._applySort(testData);
            expect(sorted[0].name).toBe('CSS Guide');

            filter._sortOrder = 'desc';
            const sortedDesc = filter._applySort(testData);
            expect(sortedDesc[0].name).toBe('React Basics');
        });

        test('should get nested value', () => {
            const obj = { user: { name: 'John', age: 30 } };
            const value = filter._getNestedValue(obj, 'user.name');
            expect(value).toBe('John');
        });

        test('should update filters', () => {
            filter._updateFilters('search', 'test');
            expect(filter._filters.search).toBe('test');

            filter._updateFilters('category', 'Book');
            expect(filter._filters.category).toBe('Book');

            filter._updateFilters('search', '');
            expect(filter._filters.search).toBeUndefined();
        });

        test('should set new data', () => {
            const newData = [{ id: 5, name: 'New Item', category: 'Guide' }];
            filter.setData(newData);
            expect(filter._data).toEqual(newData);
        });

        test('should dispatch filter-update event', (done) => {
            filter.addEventListener('filter-update', (e) => {
                expect(e.detail.count).toBeDefined();
                expect(e.detail.filters).toBeDefined();
                done();
            });
            filter._updateResults();
        });
    });

 
    describe('KThemeSwitcher', () => {
        let themeSwitcher;

        beforeEach(() => {
            document.body.innerHTML = `
                <k-theme-switcher id="testTheme"></k-theme-switcher>
            `;
            themeSwitcher = document.getElementById('testTheme');
            localStorage.getItem.mockClear();
            localStorage.setItem.mockClear();
        });

        test('should create theme switcher instance', () => {
            expect(themeSwitcher).toBeDefined();
            expect(themeSwitcher._themes).toBeDefined();
            expect(themeSwitcher._storageKey).toBe('k-theme');
        });

        test('should have default themes', () => {
            expect(themeSwitcher._themes.light).toBeDefined();
            expect(themeSwitcher._themes.dark).toBeDefined();
            expect(themeSwitcher._themes.light.colors).toBeDefined();
            expect(themeSwitcher._themes.dark.colors).toBeDefined();
        });

        test('should set theme', () => {
            themeSwitcher.setTheme('dark');
            expect(themeSwitcher._currentTheme).toBe('dark');
            expect(localStorage.setItem).toHaveBeenCalledWith('k-theme', 'dark');
        });

        test('should get current theme', () => {
            themeSwitcher.setTheme('light');
            expect(themeSwitcher.getCurrentTheme()).toBe('light');

            themeSwitcher.setTheme('dark');
            expect(themeSwitcher.getCurrentTheme()).toBe('dark');
        });

        test('should add custom theme', () => {
            const customTheme = {
                name: 'Custom',
                icon: '🎨',
                colors: {
                    '--k-bg-color': '#ff0000',
                    '--k-text-color': '#ffffff'
                }
            };

            themeSwitcher.addTheme('custom', customTheme);
            expect(themeSwitcher._themes.custom).toBeDefined();
            expect(themeSwitcher._themes.custom.name).toBe('Custom');
        });

        test('should remove theme', () => {
            themeSwitcher.addTheme('custom', { name: 'Custom', colors: {} });
            expect(themeSwitcher._themes.custom).toBeDefined();

            themeSwitcher.removeTheme('custom');
            expect(themeSwitcher._themes.custom).toBeUndefined();
        });

        test('should get all themes', () => {
            const themes = themeSwitcher.getThemes();
            expect(themes).toEqual(themeSwitcher._themes);
        });

        test('should dispatch theme-change event', (done) => {
            themeSwitcher.addEventListener('theme-change', (e) => {
                expect(e.detail.theme).toBe('dark');
                expect(e.detail.colors).toBeDefined();
                done();
            });
            themeSwitcher.setTheme('dark');
        });
    });
});