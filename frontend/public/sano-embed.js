/**
 * SANO Embeddable Chatbot Script
 * 
 * Usage:
 * 1. Add this script to your website:
 *    <script src="https://sano.com/embed/sano-embed.js"></script>
 * 
 * 2. Initialize with your website ID:
 *    <script>
 *      SANOChatbot.init({
 *        websiteId: 'your-website-id',
 *        apiUrl: 'https://sano-api.com/api/v1',
 *        position: 'bottom-right',
 *        primaryColor: '#2563eb'
 *      });
 *    </script>
 */

(function() {
  'use strict';

  // Configuration object
  const SANOChatbot = {
    config: {
      websiteId: '',
      apiUrl: 'http://localhost:8000/api/v1',
      position: 'bottom-right',
      primaryColor: '#2563eb',
      enabled: true,
    },

    /**
     * Initialize SANO Chatbot on a website
     */
    init: function(options) {
      this.config = Object.assign({}, this.config, options);

      if (!this.config.websiteId) {
        console.error('SANO: websiteId is required');
        return;
      }

      // Initialize behavior tracking
      this.initBehaviorTracking();

      // Insert chatbot widget
      this.insertChatbot();

      console.log('✅ SANO Chatbot initialized for:', this.config.websiteId);
    },

    /**
     * Initialize behavior tracking
     */
    initBehaviorTracking: function() {
      let inactivityTime = 0;
      let sessionId = this.generateSessionId();
      let behaviorCheckInterval = null;

      const logEvent = (eventType, data = {}) => {
        fetch(`${this.config.apiUrl}/analytics/events/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            sessionId,
            websiteId: this.config.websiteId,
            eventType,
            timestamp: Date.now(),
            data,
            context: {
              url: window.location.href,
              userAgent: navigator.userAgent,
            },
          }),
        }).catch(err => console.error('SANO: Event logging failed', err));
      };

      // Track user activity
      const trackActivity = () => {
        inactivityTime = 0;
        logEvent('user_activity');
      };

      document.addEventListener('mousemove', trackActivity);
      document.addEventListener('keypress', trackActivity);
      document.addEventListener('scroll', trackActivity);
      document.addEventListener('click', trackActivity);

      // Check inactivity every second
      behaviorCheckInterval = setInterval(() => {
        inactivityTime++;

        // After 2 minutes (120 seconds) of inactivity
        if (inactivityTime === 120) {
          logEvent('inactivity_alert', {
            duration: 120,
            url: window.location.href,
          });

          // Trigger popup (handled by React component)
          document.dispatchEvent(
            new CustomEvent('sano:inactivity', {
              detail: { duration: 120 },
            })
          );
        }

        // Every 5 minutes, send session summary
        if (inactivityTime % 300 === 0) {
          logEvent('session_heartbeat', {
            sessionDuration: inactivityTime,
          });
        }
      }, 1000);

      // Log page view
      logEvent('page_view', {
        title: document.title,
        url: window.location.href,
      });

      // Cleanup on unload
      window.addEventListener('beforeunload', () => {
        clearInterval(behaviorCheckInterval);
        logEvent('session_end', {
          sessionDuration: inactivityTime,
        });
      });
    },

    /**
     * Insert chatbot widget into page
     */
    insertChatbot: function() {
      // Create container
      const container = document.createElement('div');
      container.id = 'sano-chatbot-root';
      container.style.cssText = `
        position: fixed;
        z-index: 999999;
        bottom: 0;
        right: 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
      `;

      document.body.appendChild(container);

      // Create simple chatbot UI (without React)
      this.createChatbotUI(container);
    },

    /**
     * Create chatbot UI without React (pure JavaScript)
     */
    createChatbotUI: function(container) {
      let isOpen = false;
      let messages = [];
      let sessionId = this.generateSessionId();
      const config = this.config;

      // Chat bubble button
      const bubble = document.createElement('button');
      bubble.className = 'sano-chat-bubble';
      bubble.innerHTML = `
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
      `;
      bubble.style.cssText = `
        position: fixed;
        ${config.position === 'bottom-right' ? 'right' : 'left'}: 24px;
        bottom: 24px;
        width: 56px;
        height: 56px;
        border-radius: 50%;
        background-color: ${config.primaryColor};
        color: white;
        border: none;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 999999;
        transition: all 0.3s ease;
      `;

      bubble.addEventListener('mouseenter', (e) => {
        e.target.style.boxShadow = '0 6px 16px rgba(0, 0, 0, 0.25)';
      });

      bubble.addEventListener('mouseleave', (e) => {
        e.target.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
      });

      // Chat widget
      const widget = document.createElement('div');
      widget.className = 'sano-chat-widget';
      widget.style.cssText = `
        position: fixed;
        ${config.position === 'bottom-right' ? 'right' : 'left'}: 24px;
        bottom: 24px;
        width: 384px;
        max-width: calc(100vw - 32px);
        height: 600px;
        max-height: 80vh;
        background: white;
        border-radius: 12px;
        box-shadow: 0 5px 40px rgba(0, 0, 0, 0.16);
        display: none;
        flex-direction: column;
        z-index: 999999;
        overflow: hidden;
      `;

      // Header
      const header = document.createElement('div');
      header.style.cssText = `
        background-color: ${config.primaryColor};
        color: white;
        padding: 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      `;
      header.innerHTML = `
        <div>
          <div style="font-weight: 600; font-size: 14px;">SANO Assistant</div>
          <div style="font-size: 12px; opacity: 0.9;">Always here to help</div>
        </div>
        <button style="background: none; border: none; color: white; cursor: pointer; padding: 0; display: flex; align-items: center; justify-content: center;">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      `;

      // Messages area
      const messagesArea = document.createElement('div');
      messagesArea.style.cssText = `
        flex: 1;
        overflow-y: auto;
        padding: 16px;
        background-color: #f9fafb;
        display: flex;
        flex-direction: column;
        gap: 12px;
      `;

      // Welcome message
      const welcomeMsg = document.createElement('div');
      welcomeMsg.style.cssText = `
        text-align: center;
        color: #6b7280;
        font-size: 14px;
        padding: 24px 16px;
      `;
      welcomeMsg.textContent = 'How can we help you today?';
      messagesArea.appendChild(welcomeMsg);

      // Input area
      const inputArea = document.createElement('div');
      inputArea.style.cssText = `
        padding: 12px;
        border-top: 1px solid #e5e7eb;
        display: flex;
        gap: 8px;
        background: white;
      `;

      const input = document.createElement('input');
      input.type = 'text';
      input.placeholder = 'Type your question...';
      input.style.cssText = `
        flex: 1;
        border: 1px solid #d1d5db;
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 14px;
        outline: none;
        transition: border-color 0.2s;
      `;

      input.addEventListener('focus', () => {
        input.style.borderColor = config.primaryColor;
      });

      input.addEventListener('blur', () => {
        input.style.borderColor = '#d1d5db';
      });

      const sendBtn = document.createElement('button');
      sendBtn.style.cssText = `
        background-color: ${config.primaryColor};
        color: white;
        border: none;
        border-radius: 6px;
        padding: 8px 12px;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: opacity 0.2s;
      `;
      sendBtn.innerHTML = `
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="22" y1="2" x2="11" y2="13"></line>
          <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
        </svg>
      `;

      sendBtn.addEventListener('mouseenter', () => {
        sendBtn.style.opacity = '0.8';
      });

      sendBtn.addEventListener('mouseleave', () => {
        sendBtn.style.opacity = '1';
      });

      // Send message handler
      const sendMessage = () => {
        const text = input.value.trim();
        if (!text) return;

        // Add user message
        const userMsg = document.createElement('div');
        userMsg.style.cssText = `
          display: flex;
          justify-content: flex-end;
        `;
        userMsg.innerHTML = `
          <div style="background-color: ${config.primaryColor}; color: white; padding: 8px 12px; border-radius: 8px; border-bottom-right-radius: 2px; max-width: 70%; word-wrap: break-word; font-size: 14px;">
            ${text}
          </div>
        `;
        messagesArea.appendChild(userMsg);
        input.value = '';

        // Clear welcome message
        if (messagesArea.children.length === 2) {
          messagesArea.children[0].style.display = 'none';
        }

        // Show typing indicator
        const typingMsg = document.createElement('div');
        typingMsg.style.cssText = `
          display: flex;
          gap: 4px;
          padding: 8px 12px;
        `;
        typingMsg.innerHTML = `
          <div style="width: 8px; height: 8px; background-color: #d1d5db; border-radius: 50%; animation: bounce 1.4s infinite;"></div>
          <div style="width: 8px; height: 8px; background-color: #d1d5db; border-radius: 50%; animation: bounce 1.4s infinite 0.2s;"></div>
          <div style="width: 8px; height: 8px; background-color: #d1d5db; border-radius: 50%; animation: bounce 1.4s infinite 0.4s;"></div>
        `;
        messagesArea.appendChild(typingMsg);

        // Add animation styles
        if (!document.querySelector('#sano-styles')) {
          const style = document.createElement('style');
          style.id = 'sano-styles';
          style.textContent = `
            @keyframes bounce {
              0%, 80%, 100% { opacity: 0.5; }
              40% { opacity: 1; }
            }
          `;
          document.head.appendChild(style);
        }

        // Get bot response
        fetch(`${config.apiUrl}/sano/chatbot-response/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            userMessage: text,
            context: {
              websiteId: config.websiteId,
              sessionId,
              url: window.location.href,
            },
          }),
        })
          .then(res => res.json())
          .then(data => {
            // Remove typing indicator
            messagesArea.removeChild(typingMsg);

            // Add bot response
            const botMsg = document.createElement('div');
            botMsg.style.cssText = `
              display: flex;
              justify-content: flex-start;
            `;
            botMsg.innerHTML = `
              <div style="background-color: white; color: #1f2937; padding: 8px 12px; border-radius: 8px; border-bottom-left-radius: 2px; border: 1px solid #e5e7eb; max-width: 70%; word-wrap: break-word; font-size: 14px;">
                ${data.response || 'I apologize, I had trouble understanding that.'}
              </div>
            `;
            messagesArea.appendChild(botMsg);
            messagesArea.scrollTop = messagesArea.scrollHeight;
          })
          .catch(err => {
            console.error('SANO: Error getting response', err);
            messagesArea.removeChild(typingMsg);

            const errorMsg = document.createElement('div');
            errorMsg.style.cssText = `
              display: flex;
              justify-content: flex-start;
            `;
            errorMsg.innerHTML = `
              <div style="background-color: white; color: #1f2937; padding: 8px 12px; border-radius: 8px; border-bottom-left-radius: 2px; border: 1px solid #e5e7eb; max-width: 70%; word-wrap: break-word; font-size: 14px;">
                Sorry, I had trouble connecting. Please try again.
              </div>
            `;
            messagesArea.appendChild(errorMsg);
          });

        messagesArea.scrollTop = messagesArea.scrollHeight;
      };

      input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
      });

      sendBtn.addEventListener('click', sendMessage);

      inputArea.appendChild(input);
      inputArea.appendChild(sendBtn);

      widget.appendChild(header);
      widget.appendChild(messagesArea);
      widget.appendChild(inputArea);

      // Toggle chat
      const toggleChat = () => {
        isOpen = !isOpen;
        bubble.style.display = isOpen ? 'none' : 'flex';
        widget.style.display = isOpen ? 'flex' : 'none';
      };

      bubble.addEventListener('click', toggleChat);
      header.querySelector('button').addEventListener('click', toggleChat);

      container.appendChild(bubble);
      container.appendChild(widget);
    },

    /**
     * Generate unique session ID
     */
    generateSessionId: function() {
      return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    },
  };

  // Expose globally
  window.SANOChatbot = SANOChatbot;
})();
