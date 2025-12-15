/**
 * NYC Family Benefits - Main Application JavaScript
 * Handles tooltips, form validation, and UI interactions
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initTooltips();
    initFormValidation();
    initSmoothScrolling();
    initAnimations();
});

/**
 * Initialize accessible tooltips
 */
function initTooltips() {
    const tooltipTriggers = document.querySelectorAll('.tooltip-trigger');
    
    tooltipTriggers.forEach(trigger => {
        // Handle keyboard accessibility
        trigger.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                const content = this.querySelector('.tooltip-content');
                if (content) {
                    content.style.opacity = content.style.opacity === '1' ? '0' : '1';
                    content.style.visibility = content.style.visibility === 'visible' ? 'hidden' : 'visible';
                }
            }
            if (e.key === 'Escape') {
                const content = this.querySelector('.tooltip-content');
                if (content) {
                    content.style.opacity = '0';
                    content.style.visibility = 'hidden';
                }
            }
        });

        // Ensure proper ARIA attributes
        trigger.setAttribute('role', 'button');
        trigger.setAttribute('aria-expanded', 'false');
        
        const content = trigger.querySelector('.tooltip-content');
        if (content) {
            const id = 'tooltip-' + Math.random().toString(36).substr(2, 9);
            content.id = id;
            trigger.setAttribute('aria-describedby', id);
        }
    });
}

/**
 * Initialize form validation and enhancement
 */
function initFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        // Add real-time validation feedback
        const inputs = form.querySelectorAll('input, select, textarea');
        
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            input.addEventListener('input', function() {
                // Remove error state on input
                this.classList.remove('error');
                const errorMsg = this.parentNode.querySelector('.form-error');
                if (errorMsg) {
                    errorMsg.remove();
                }
            });
        });

        // Handle form submission
        form.addEventListener('submit', function(e) {
            let isValid = true;
            
            inputs.forEach(input => {
                if (!validateField(input)) {
                    isValid = false;
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                // Focus first invalid field
                const firstError = form.querySelector('.error');
                if (firstError) {
                    firstError.focus();
                }
            }
        });
    });
}

/**
 * Validate a single form field
 */
function validateField(field) {
    // Skip hidden fields
    if (field.type === 'hidden') return true;
    
    const value = field.value.trim();
    let isValid = true;
    let errorMessage = '';
    
    // Check required
    if (field.required && !value) {
        isValid = false;
        errorMessage = 'This field is required';
    }
    
    // Check pattern (for ZIP codes, etc.)
    if (isValid && field.pattern && value) {
        const regex = new RegExp('^' + field.pattern + '$');
        if (!regex.test(value)) {
            isValid = false;
            errorMessage = 'Please enter a valid format';
        }
    }
    
    // Check min/max for numbers
    if (isValid && field.type === 'number' && value) {
        const numValue = parseFloat(value);
        if (field.min && numValue < parseFloat(field.min)) {
            isValid = false;
            errorMessage = `Value must be at least ${field.min}`;
        }
        if (field.max && numValue > parseFloat(field.max)) {
            isValid = false;
            errorMessage = `Value must be no more than ${field.max}`;
        }
    }
    
    // Update UI
    if (!isValid) {
        field.classList.add('error');
        field.style.borderColor = 'var(--color-danger)';
        
        // Add error message if not exists
        let errorEl = field.parentNode.querySelector('.form-error');
        if (!errorEl) {
            errorEl = document.createElement('span');
            errorEl.className = 'form-error';
            field.parentNode.appendChild(errorEl);
        }
        errorEl.textContent = errorMessage;
    } else {
        field.classList.remove('error');
        field.style.borderColor = '';
        const errorEl = field.parentNode.querySelector('.form-error');
        if (errorEl) {
            errorEl.remove();
        }
    }
    
    return isValid;
}

/**
 * Initialize smooth scrolling for anchor links
 */
function initSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href === '#') return;
            
            e.preventDefault();
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/**
 * Initialize scroll-triggered animations
 */
function initAnimations() {
    // Add fade-in animation to elements as they enter viewport
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe elements with animate-fade-in class that haven't animated yet
    document.querySelectorAll('.animate-fade-in').forEach(el => {
        // Set initial state
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(el);
    });
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

/**
 * Format currency
 */
function formatCurrency(amount) {
    return '$' + formatNumber(Math.round(amount));
}