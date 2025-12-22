/**
 * NYC Family Benefits - Analytics Event Tracking
 * Lightweight event logging for user interactions
 */

(function() {
    'use strict';
    
    // Generate or retrieve session ID
    function getSessionId() {
        let sessionId = sessionStorage.getItem('nycfb_session_id');
        if (!sessionId) {
            sessionId = 'sess_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            sessionStorage.setItem('nycfb_session_id', sessionId);
        }
        // Also set as cookie for server-side access
        document.cookie = `session_id=${sessionId}; path=/; SameSite=Lax`;
        return sessionId;
    }
    
    /**
     * Detect device type based on user agent and screen size
     * Returns: 'mobile', 'tablet', or 'desktop'
     */
    function getDeviceType() {
        const ua = navigator.userAgent.toLowerCase();
        const screenWidth = window.innerWidth;
        
        // Check for mobile devices
        const mobileKeywords = [
            'iphone', 'ipod', 'android', 'blackberry', 'windows phone',
            'opera mini', 'iemobile', 'mobile', 'webos'
        ];
        
        const isMobileUA = mobileKeywords.some(keyword => ua.includes(keyword));
        
        // Check for tablets
        const isTablet = ua.includes('ipad') || 
                        (ua.includes('android') && !ua.includes('mobile')) ||
                        ua.includes('tablet');
        
        // Combine UA detection with screen size for accuracy
        if (isTablet || (screenWidth >= 768 && screenWidth <= 1024 && isMobileUA)) {
            return 'tablet';
        }
        
        if (isMobileUA || screenWidth < 768) {
            return 'mobile';
        }
        
        return 'desktop';
    }
    
    // Initialize session and device type
    const SESSION_ID = getSessionId();
    const DEVICE_TYPE = getDeviceType();
    
    /**
     * Log an analytics event
     */
    function logEvent(eventName, element, meta = {}) {
        const eventData = {
            event_name: eventName,
            page: window.location.pathname,
            element: element || '',
            ts: new Date().toISOString(),
            meta: {
                ...meta,
                referrer: document.referrer,
                viewport: `${window.innerWidth}x${window.innerHeight}`,
                userAgent: navigator.userAgent,
                device_type: DEVICE_TYPE
            }
        };
        
        // Send to server
        fetch('/api/events', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(eventData),
            // Use keepalive to ensure event is sent even if page unloads
            keepalive: true
        }).catch(err => {
            // Silently fail - don't disrupt user experience
            console.debug('Analytics error:', err);
        });
    }
    
    /**
     * Initialize analytics tracking
     */
    function initAnalytics() {
        // Track page view
        logEvent('page_view', document.title);
        
        // Track CTA button clicks
        trackButtonClicks();
        
        // Track form submissions
        trackFormSubmissions();
        
        // Track external link clicks
        trackExternalLinks();
        
        // Track scroll depth
        trackScrollDepth();
        
        // Track time on page
        trackTimeOnPage();
    }
    
    /**
     * Track button clicks with data-track attribute
     */
    function trackButtonClicks() {
        document.addEventListener('click', function(e) {
            const target = e.target.closest('[data-track]');
            if (target) {
                const trackId = target.getAttribute('data-track');
                const buttonText = target.textContent.trim().substring(0, 50);
                logEvent('button_click', trackId, { text: buttonText });
            }
            
            // Also track primary/secondary buttons
            const button = e.target.closest('.btn-primary, .btn-secondary, .btn-success');
            if (button && !button.hasAttribute('data-track')) {
                const buttonText = button.textContent.trim().substring(0, 50);
                logEvent('button_click', buttonText);
            }
        });
    }
    
    /**
     * Track form submissions
     */
    function trackFormSubmissions() {
        document.addEventListener('submit', function(e) {
            const form = e.target;
            const formId = form.id || form.getAttribute('name') || 'unknown-form';
            logEvent('form_submit', formId, {
                action: form.action,
                method: form.method
            });
        });
    }
    
    /**
     * Track external link clicks
     */
    function trackExternalLinks() {
        document.addEventListener('click', function(e) {
            const link = e.target.closest('a[href^="http"]');
            if (link && !link.href.includes(window.location.hostname)) {
                logEvent('external_link', link.href, {
                    text: link.textContent.trim().substring(0, 50)
                });
            }
        });
    }
    
    /**
     * Track scroll depth (25%, 50%, 75%, 100%)
     */
    function trackScrollDepth() {
        const milestones = [25, 50, 75, 100];
        const reached = new Set();
        
        function getScrollPercent() {
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
            const scrollHeight = document.documentElement.scrollHeight - document.documentElement.clientHeight;
            return Math.round((scrollTop / scrollHeight) * 100);
        }
        
        let ticking = false;
        window.addEventListener('scroll', function() {
            if (!ticking) {
                window.requestAnimationFrame(function() {
                    const percent = getScrollPercent();
                    milestones.forEach(milestone => {
                        if (percent >= milestone && !reached.has(milestone)) {
                            reached.add(milestone);
                            logEvent('scroll_depth', `${milestone}%`);
                        }
                    });
                    ticking = false;
                });
                ticking = true;
            }
        });
    }
    
    /**
     * Track time on page
     */
    function trackTimeOnPage() {
        const startTime = Date.now();
        const intervals = [30, 60, 120, 300]; // seconds
        const tracked = new Set();
        
        setInterval(function() {
            const elapsed = Math.floor((Date.now() - startTime) / 1000);
            intervals.forEach(interval => {
                if (elapsed >= interval && !tracked.has(interval)) {
                    tracked.add(interval);
                    logEvent('time_on_page', `${interval}s`);
                }
            });
        }, 5000);
        
        // Track total time when leaving
        window.addEventListener('beforeunload', function() {
            const totalTime = Math.floor((Date.now() - startTime) / 1000);
            logEvent('page_exit', `${totalTime}s_total`);
        });
    }
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAnalytics);
    } else {
        initAnalytics();
    }
    
    // Expose for manual tracking if needed
    window.nycfbAnalytics = {
        logEvent: logEvent,
        sessionId: SESSION_ID
    };
})();