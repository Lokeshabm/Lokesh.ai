// Lokesh.ai Frontend JavaScript

// DOM Elements
const queryInput = document.getElementById('query-input');
const logicType = document.getElementById('logic-type');
const configFile = document.getElementById('config-file');
const resultDisplay = document.getElementById('result-display');
const logicDisplay = document.getElementById('logic-display');
const jsonDisplay = document.getElementById('json-display');

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    loadDefaultConfig();
});

// Setup Event Listeners
function setupEventListeners() {
    // File input handler
    configFile.addEventListener('change', handleFileUpload);
    
    // Auto-save functionality
    queryInput.addEventListener('input', debounce(saveToLocalStorage, 500));
    
    // Keyboard shortcuts
    document.addEventListener('keydown', handleKeyboardShortcuts);
    
    // Mobile menu toggle
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');
    
    hamburger.addEventListener('click', function() {
        navMenu.classList.toggle('active');
        hamburger.classList.toggle('active');
    });
}

// Tab switching functionality
function switchTab(tabName) {
    // Remove active class from all tabs and contents
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    // Add active class to selected tab and content
    event.target.classList.add('active');
    document.getElementById(tabName + '-tab').classList.add('active');
}

// Process Query
async function processQuery() {
    const query = queryInput.value.trim();
    const selectedLogicType = logicType.value;
    
    if (!query) {
        showError('Please enter a query to process.');
        return;
    }
    
    showLoading();
    
    try {
        // Simulate API call to Python backend
        const response = await simulateBackendCall(query, selectedLogicType);
        
        // Display results
        displayResults(response);
        
        // Save to history
        saveToHistory(query, response);
        
    } catch (error) {
        showError('Error processing query: ' + error.message);
    } finally {
        hideLoading();
    }
}

// Simulate backend call (replace with actual API call)
async function simulateBackendCall(query, logicType) {
    // Simulate processing delay
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // Mock response based on query type
    const mockResponse = {
        query: query,
        logicType: logicType,
        timestamp: new Date().toISOString(),
        result: generateMockResult(query, logicType),
        logicRepresentation: generateMockLogic(query, logicType),
        jsonData: generateMockJSON(query, logicType)
    };
    
    return mockResponse;
}

// Generate mock results based on query
function generateMockResult(query, logicType) {
    const results = {
        'fol': `First-Order Logic Analysis:\n\nQuery: "${query}"\n\n✓ Variables identified: 3\n✓ Predicates found: 2\n✓ Quantifiers detected: Universal (∀)\n\nConclusion: The logical statement is valid and can be processed for inference operations.`,
        'propositional': `Propositional Logic Analysis:\n\nQuery: "${query}"\n\n✓ Atomic propositions: 4\n✓ Logical operators: AND, OR, NOT\n✓ Truth table generated: 16 rows\n\nConclusion: The proposition is satisfiable.`,
        'natural': `Natural Language Processing:\n\nQuery: "${query}"\n\n✓ Entities extracted: Person, Location, Organization\n✓ Sentiment: Positive\n✓ Intent: Information seeking\n✓ Confidence: 94%\n\nResponse: Based on the analysis, I can provide relevant information about your query.`
    };
    
    return results[logicType] || results['natural'];
}

// Generate mock logic representation
function generateMockLogic(query, logicType) {
    const logicExamples = {
        'fol': `∀x ∃y (Person(x) ∧ Loves(x, y) → Kind(y))\n\nWhere:\n- x: universal quantifier (all persons)\n- y: existential quantifier (someone)\n- Person(x): x is a person\n- Loves(x, y): x loves y\n- Kind(y): y is kind`,
        'propositional': `P ∧ Q → R\n\nWhere:\n- P: "It is raining"\n- Q: "I have an umbrella"\n- R: "I stay dry"\n\nTruth Table:\nP Q R | P∧Q→R\nT T T |   T\nT T F |   F\nT F T |   T\nT F F |   T\nF T T |   T\nF T F |   T\nF F T |   T\nF F F |   T`,
        'natural': `Semantic Graph:\n\n[Query] → (contains) → [Entities]\n    ↓           ↓\n[Intent] → (relates to) → [Context]\n    ↓           ↓
[Sentiment] → (influences) → [Response]`
    };
    
    return logicExamples[logicType] || logicExamples['natural'];
}

// Generate mock JSON data
function generateMockJSON(query, logicType) {
    const jsonData = {
        query: query,
        logicType: logicType,
        processing: {
            timestamp: new Date().toISOString(),
            processingTime: "1.2s",
            algorithm: logicType === 'fol' ? 'Resolution' : 'Truth Table'
        },
        analysis: {
            complexity: logicType === 'fol' ? 'High' : 'Medium',
            confidence: Math.floor(Math.random() * 20) + 80,
            valid: true
        },
        metadata: {
            version: "1.0.0",
            engine: "Lokesh.ai",
            features: ["FOL Processing", "NLP", "Logic Inference"]
        }
    };
    
    return JSON.stringify(jsonData, null, 2);
}

// Display results in respective tabs
function displayResults(response) {
    // Display in Result tab
    resultDisplay.innerHTML = `<pre>${response.result}</pre>`;
    
    // Display in Logic tab
    logicDisplay.innerHTML = `<pre>${response.logicRepresentation}</pre>`;
    
    // Display in JSON tab
    jsonDisplay.innerHTML = `<pre>${response.jsonData}</pre>`;
    
    // Show success message
    showSuccess('Query processed successfully!');
}

// File upload handler
function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    if (file.type !== 'application/json') {
        showError('Please upload a valid JSON file.');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = function(e) {
        try {
            const config = JSON.parse(e.target.result);
            applyConfiguration(config);
            showSuccess('Configuration loaded successfully!');
        } catch (error) {
            showError('Invalid JSON file: ' + error.message);
        }
    };
    reader.readAsText(file);
}

// Apply configuration from uploaded file
function applyConfiguration(config) {
    if (config.defaultLogicType) {
        logicType.value = config.defaultLogicType;
    }
    if (config.defaultQuery) {
        queryInput.value = config.defaultQuery;
    }
    if (config.settings) {
        // Apply any additional settings
        console.log('Applied settings:', config.settings);
    }
}

// Load default configuration
function loadDefaultConfig() {
    const defaultConfig = {
        defaultLogicType: 'fol',
        defaultQuery: '',
        settings: {
            autoSave: true,
            theme: 'light'
        }
    };
    
    // Load from localStorage if available
    const savedConfig = localStorage.getItem('lokesh-ai-config');
    if (savedConfig) {
        try {
            const config = JSON.parse(savedConfig);
            applyConfiguration(config);
        } catch (error) {
            console.error('Error loading saved config:', error);
        }
    }
}

// Save to localStorage
function saveToLocalStorage() {
    const config = {
        defaultLogicType: logicType.value,
        defaultQuery: queryInput.value,
        timestamp: new Date().toISOString()
    };
    
    localStorage.setItem('lokesh-ai-config', JSON.stringify(config));
}

// Save to history
function saveToHistory(query, response) {
    const history = JSON.parse(localStorage.getItem('lokesh-ai-history') || '[]');
    history.unshift({
        query: query,
        response: response,
        timestamp: new Date().toISOString()
    });
    
    // Keep only last 50 entries
    if (history.length > 50) {
        history.pop();
    }
    
    localStorage.setItem('lokesh-ai-history', JSON.stringify(history));
}

// Keyboard shortcuts
function handleKeyboardShortcuts(event) {
    // Ctrl/Cmd + Enter to process query
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
        event.preventDefault();
        processQuery();
    }
    
    // Ctrl/Cmd + L to clear input
    if ((event.ctrlKey || event.metaKey) && event.key === 'l') {
        event.preventDefault();
        queryInput.value = '';
        queryInput.focus();
    }
    
    // Escape to clear results
    if (event.key === 'Escape') {
        clearResults();
    }
}

// Clear results
function clearResults() {
    resultDisplay.innerHTML = '<p>Results will appear here...</p>';
    logicDisplay.innerHTML = '<pre>Logic representation will appear here...</pre>';
    jsonDisplay.innerHTML = '<pre>JSON output will appear here...</pre>';
}

// UI Helper Functions
function showLoading() {
    const processBtn = document.querySelector('.process-btn');
    processBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    processBtn.disabled = true;
}

function hideLoading() {
    const processBtn = document.querySelector('.process-btn');
    processBtn.innerHTML = '<i class="fas fa-cogs"></i> Process Query';
    processBtn.disabled = false;
}

function showSuccess(message) {
    showNotification(message, 'success');
}

function showError(message) {
    showNotification(message, 'error');
}

function showNotification(message, type) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i>
        <span>${message}</span>
        <button onclick="this.parentElement.remove()" class="close-btn">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? 'var(--success-color)' : 'var(--error-color)'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 5px;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
        z-index: 10000;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        max-width: 400px;
        animation: slideIn 0.3s ease-out;
    `;
    
    // Add close button styles
    const closeBtn = notification.querySelector('.close-btn');
    closeBtn.style.cssText = `
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        font-size: 1rem;
        padding: 0;
        margin-left: auto;
    `;
    
    // Add to DOM
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, 5000);
}

// Utility function for debouncing
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Smooth scroll to interface
function scrollToInterface() {
    document.getElementById('interface').scrollIntoView({
        behavior: 'smooth'
    });
}

// Add slide-in animation
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(style);