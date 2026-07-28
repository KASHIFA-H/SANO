/**
 * SANO Embeddable Chatbot Script with Behavior Engine
 */

(function() {
  'use strict';

  const SANOChatbot = {
    config: {
      websiteId: '',
      apiUrl: 'http://localhost:8000/api/v1',
      position: 'bottom-right',
      primaryColor: '#2563eb',
      enabled: true,
      demoMode: true, // For 10s inactivity testing
    },
    
    // Core state
    isOpen: false,
    messagesArea: null,
    bubble: null,
    widget: null,

    init: function(options) {
      this.config = Object.assign({}, this.config, options);
      if (!this.config.websiteId) {
        console.error('SANO: websiteId is required');
        return;
      }
      this.insertChatbot();
      this.initBehaviorTracking();
      console.log('✅ SANO Chatbot initialized for:', this.config.websiteId);
    },

    initBehaviorTracking: function() {
      const state = {
        pathHistory: [],
        rageClicks: [],
        lastClickedElement: null,
        lastActivityTime: Date.now(),
        lastCartTime: null,
        productViews: [],
        abandonmentTriggered: false,
        searchFailureTriggered: false,
        sessionId: this.generateSessionId()
      };

      const logEvent = (eventType, data = {}) => {
        fetch(`${this.config.apiUrl}/analytics/events/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            sessionId: state.sessionId,
            websiteId: this.config.websiteId,
            eventType,
            timestamp: Date.now(),
            data,
            context: { url: window.location.href, userAgent: navigator.userAgent },
          }),
        }).catch(() => {});
      };

      // 1. Navigation Loop
      const checkNavigationLoop = () => {
        const now = Date.now();
        const recent = state.pathHistory.filter(h => now - h.time < 180000);
        if (recent.length >= 5) {
          const uniquePaths = new Set(recent.map(h => h.path));
          if (uniquePaths.size >= 3) {
            this.showProactiveMessage(
              "👋 It looks like you're searching for something. Can I help you find it?",
              [{label: "Help Me", action: "chat"}, {label: "Maybe Later", action: "close"}]
            );
            state.pathHistory = []; // Reset
          }
        }
      };

      const handleUrlChange = () => {
        const path = window.location.pathname;
        state.pathHistory.push({ path, time: Date.now() });
        checkNavigationLoop();

        // 3. Checkout Hesitation
        if (path.includes('/checkout')) {
          setTimeout(() => {
            if (window.location.pathname.includes('/checkout')) {
              this.showProactiveMessage(
                "🛒 Need help completing your purchase? I can guide you through checkout.",
                [{label: "Continue with AI", action: "chat"}, {label: "Maybe Later", action: "close"}]
              );
            }
          }, 45000);
        }

        // 6. Product Comparison & 8. Long Product View
        if (path.includes('/product/')) {
          state.productViews.push({ path, time: Date.now() });
          
          const recentProducts = state.productViews.filter(p => Date.now() - p.time < 120000);
          const uniqueProducts = new Set(recentProducts.map(p => p.path));
          if (uniqueProducts.size >= 3) {
            this.showProactiveMessage(
              "🤔 Comparing products? I can help you choose the best option based on your needs.",
              [{label: "Compare for Me", action: "chat"}, {label: "Later", action: "close"}]
            );
            state.productViews = [];
          }

          setTimeout(() => {
            if (window.location.pathname === path && (!state.lastCartTime || Date.now() - state.lastCartTime > 60000)) {
              this.showProactiveMessage(
                "📦 Want to know more about this product? I can explain its features or recommend similar options.",
                [{label: "Ask AI", action: "chat"}, {label: "Not Now", action: "close"}]
              );
            }
          }, 60000);
        }

        // 7. Cart Abandonment
        if (path.includes('/cart')) {
          state.lastCartTime = Date.now();
          state.abandonmentTriggered = false;
        } else if (state.lastCartTime && !path.includes('/checkout')) {
          setTimeout(() => {
             if (window.location.pathname !== '/checkout' && !window.location.pathname.includes('/cart') && !state.abandonmentTriggered) {
                state.abandonmentTriggered = true;
                this.showProactiveMessage(
                  "🛍️ You still have items waiting in your cart. Need help before you check out?",
                  [{label: "View Cart", action: "chat"}, {label: "Continue Browsing", action: "close"}]
                );
             }
          }, 120000);
        }
      };

      const originalPushState = history.pushState;
      history.pushState = function() {
        originalPushState.apply(this, arguments);
        handleUrlChange();
      };
      const originalReplaceState = history.replaceState;
      history.replaceState = function() {
        originalReplaceState.apply(this, arguments);
        handleUrlChange();
      };
      window.addEventListener('popstate', handleUrlChange);
      handleUrlChange();

      // 2. Rage Click & 4. True Inactivity
      const trackActivity = (e) => {
        state.lastActivityTime = Date.now();
        if (e && e.type === 'click') {
          if (e.target === state.lastClickedElement) {
            state.rageClicks.push(Date.now());
          } else {
            state.lastClickedElement = e.target;
            state.rageClicks = [Date.now()];
          }
          const recentClicks = state.rageClicks.filter(t => Date.now() - t < 2000);
          if (recentClicks.length >= 4) {
            this.showProactiveMessage(
              "⚠️ It looks like something isn't working as expected. Can our AI assistant help?",
              [{label: "Yes, Help Me", action: "chat"}, {label: "Dismiss", action: "close"}]
            );
            state.rageClicks = [];
          }
        }
      };

      document.addEventListener('mousemove', trackActivity);
      document.addEventListener('keypress', trackActivity);
      document.addEventListener('scroll', trackActivity);
      document.addEventListener('click', trackActivity);

      const inactivityThreshold = this.config.demoMode ? 10000 : 300000;
      setInterval(() => {
        if (Date.now() - state.lastActivityTime > inactivityThreshold && !this.isOpen) {
          this.showProactiveMessage(
            "👋 You've been inactive for a while. Do you need any assistance?",
            [{label: "Help Me", action: "chat"}, {label: "Dismiss", action: "close"}]
          );
          state.lastActivityTime = Date.now();
        }
      }, 1000);

      // 5. Search Failure
      const observer = new MutationObserver(() => {
        if (window.location.pathname.includes('/shop')) {
          const bodyText = document.body.innerText;
          if (bodyText.includes("No products match these filters.") && !state.searchFailureTriggered) {
            state.searchFailureTriggered = true;
            this.showProactiveMessage(
              "🔍 I couldn't find that product. Would you like me to recommend similar items?",
              [{label: "Show Alternatives", action: "chat"}, {label: "Close", action: "close"}]
            );
          }
        } else {
          state.searchFailureTriggered = false;
        }
      });
      observer.observe(document.body, { childList: true, subtree: true });
    },

    insertChatbot: function() {
      const container = document.createElement('div');
      container.id = 'sano-chatbot-root';
      container.style.cssText = `
        position: fixed; z-index: 999999; bottom: 0; right: 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
      `;
      document.body.appendChild(container);
      this.createChatbotUI(container);
    },

    createChatbotUI: function(container) {
      this.isOpen = false;
      const config = this.config;
      let sessionId = this.generateSessionId();

      const bubble = document.createElement('button');
      this.bubble = bubble;
      bubble.className = 'sano-chat-bubble';
      bubble.innerHTML = `
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
      `;
      bubble.style.cssText = `
        position: fixed; right: 24px; bottom: 24px; width: 56px; height: 56px;
        border-radius: 50%; background-color: ${config.primaryColor}; color: white; border: none; cursor: pointer;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15); display: flex; align-items: center; justify-content: center;
        z-index: 999999; transition: all 0.3s ease;
      `;

      const widget = document.createElement('div');
      this.widget = widget;
      widget.className = 'sano-chat-widget';
      widget.style.cssText = `
        position: fixed; right: 24px; bottom: 24px; width: 384px; max-width: calc(100vw - 32px);
        height: 600px; max-height: 80vh; background: white; border-radius: 12px;
        box-shadow: 0 5px 40px rgba(0, 0, 0, 0.16); display: none; flex-direction: column;
        z-index: 999999; overflow: hidden;
      `;

      const header = document.createElement('div');
      header.style.cssText = `background-color: ${config.primaryColor}; color: white; padding: 16px; display: flex; justify-content: space-between; align-items: center;`;
      header.innerHTML = `
        <div><div style="font-weight: 600; font-size: 14px;">SANO Assistant</div><div style="font-size: 12px; opacity: 0.9;">Always here to help</div></div>
        <button style="background: none; border: none; color: white; cursor: pointer; padding: 0; display: flex;"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg></button>
      `;

      const messagesArea = document.createElement('div');
      this.messagesArea = messagesArea;
      messagesArea.style.cssText = `flex: 1; overflow-y: auto; padding: 16px; background-color: #f9fafb; display: flex; flex-direction: column; gap: 12px;`;
      messagesArea.innerHTML = `<div style="text-align: center; color: #6b7280; font-size: 14px; padding: 24px 16px;">How can we help you today?</div>`;

      const inputArea = document.createElement('div');
      inputArea.style.cssText = `padding: 12px; border-top: 1px solid #e5e7eb; display: flex; gap: 8px; background: white;`;

      const input = document.createElement('input');
      this.input = input;
      input.type = 'text'; input.placeholder = 'Type your question...';
      input.style.cssText = `flex: 1; border: 1px solid #d1d5db; border-radius: 6px; padding: 8px 12px; font-size: 14px; outline: none; transition: border-color 0.2s;`;

      const sendBtn = document.createElement('button');
      sendBtn.style.cssText = `background-color: ${config.primaryColor}; color: white; border: none; border-radius: 6px; padding: 8px 12px; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: opacity 0.2s;`;
      sendBtn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>`;

      const sendUserMessage = (text) => {
        if (!text) return;
        appendMessage(text, 'user');
        input.value = '';
        if (messagesArea.children[0] && messagesArea.children[0].textContent.includes('How can we help')) {
          messagesArea.children[0].style.display = 'none';
        }

        const typingMsg = appendTypingIndicator();
        fetch(`${config.apiUrl}/sano/chatbot-response/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ userMessage: text, context: { websiteId: config.websiteId, sessionId, url: window.location.href } }),
        })
        .then(res => res.json())
        .then(data => {
          typingMsg.remove();
          appendMessage(data.response || 'I apologize, I had trouble understanding that.', 'bot');
        })
        .catch(err => {
          typingMsg.remove();
          appendMessage('Sorry, I had trouble connecting. Please try again.', 'bot');
        });
      };

      const appendMessage = (text, sender) => {
        const msg = document.createElement('div');
        msg.style.cssText = `display: flex; justify-content: ${sender === 'user' ? 'flex-end' : 'flex-start'};`;
        msg.innerHTML = `<div style="background-color: ${sender === 'user' ? config.primaryColor : 'white'}; color: ${sender === 'user' ? 'white' : '#1f2937'}; padding: 8px 12px; border-radius: 8px; ${sender === 'user' ? 'border-bottom-right-radius: 2px;' : 'border-bottom-left-radius: 2px; border: 1px solid #e5e7eb;'} max-width: 70%; word-wrap: break-word; font-size: 14px;">${text}</div>`;
        messagesArea.appendChild(msg);
        messagesArea.scrollTop = messagesArea.scrollHeight;
        return msg;
      };

      const appendTypingIndicator = () => {
        const typingMsg = document.createElement('div');
        typingMsg.style.cssText = `display: flex; gap: 4px; padding: 8px 12px;`;
        typingMsg.innerHTML = `
          <div style="width: 8px; height: 8px; background-color: #d1d5db; border-radius: 50%; animation: bounce 1.4s infinite;"></div>
          <div style="width: 8px; height: 8px; background-color: #d1d5db; border-radius: 50%; animation: bounce 1.4s infinite 0.2s;"></div>
          <div style="width: 8px; height: 8px; background-color: #d1d5db; border-radius: 50%; animation: bounce 1.4s infinite 0.4s;"></div>
        `;
        messagesArea.appendChild(typingMsg);
        
        if (!document.querySelector('#sano-styles')) {
          const style = document.createElement('style');
          style.id = 'sano-styles';
          style.textContent = `@keyframes bounce { 0%, 80%, 100% { opacity: 0.5; } 40% { opacity: 1; } }`;
          document.head.appendChild(style);
        }
        return typingMsg;
      };

      input.addEventListener('keypress', (e) => { if (e.key === 'Enter') sendUserMessage(input.value.trim()); });
      sendBtn.addEventListener('click', () => sendUserMessage(input.value.trim()));

      inputArea.appendChild(input); inputArea.appendChild(sendBtn);
      widget.appendChild(header); widget.appendChild(messagesArea); widget.appendChild(inputArea);

      this.toggleChat = () => {
        this.isOpen = !this.isOpen;
        bubble.style.display = this.isOpen ? 'none' : 'flex';
        widget.style.display = this.isOpen ? 'flex' : 'none';
      };

      bubble.addEventListener('click', this.toggleChat);
      header.querySelector('button').addEventListener('click', this.toggleChat);

      container.appendChild(bubble);
      container.appendChild(widget);

      // Implementation of Proactive Message
      this.showProactiveMessage = (text, buttons) => {
        if (!this.isOpen) this.toggleChat();

        if (messagesArea.children[0] && messagesArea.children[0].textContent.includes('How can we help')) {
          messagesArea.children[0].style.display = 'none';
        }

        const msgContainer = document.createElement('div');
        msgContainer.style.cssText = `display: flex; justify-content: flex-start; flex-direction: column; align-items: flex-start; gap: 8px; width: 100%; margin-top: 8px; margin-bottom: 8px;`;
        
        const bubbleWrap = document.createElement('div');
        bubbleWrap.style.cssText = `background-color: #fffbeb; color: #92400e; padding: 12px 16px; border-radius: 8px; border-bottom-left-radius: 2px; border: 1px solid #fde68a; max-width: 85%; font-size: 14px; line-height: 1.4; box-shadow: 0 2px 4px rgba(0,0,0,0.05);`;
        bubbleWrap.innerText = text;
        msgContainer.appendChild(bubbleWrap);

        const btnGroup = document.createElement('div');
        btnGroup.style.cssText = `display: flex; gap: 8px; flex-wrap: wrap; max-width: 85%;`;
        
        buttons.forEach(btn => {
          const button = document.createElement('button');
          button.style.cssText = `background-color: ${btn.action === 'chat' ? config.primaryColor : 'white'}; color: ${btn.action === 'chat' ? 'white' : '#4b5563'}; border: 1px solid ${btn.action === 'chat' ? config.primaryColor : '#d1d5db'}; border-radius: 16px; padding: 4px 12px; font-size: 12px; cursor: pointer; transition: all 0.2s;`;
          button.innerText = btn.label;
          button.addEventListener('mouseenter', () => button.style.opacity = '0.8');
          button.addEventListener('mouseleave', () => button.style.opacity = '1');
          button.addEventListener('click', () => {
            msgContainer.remove();
            if (btn.action === 'close') {
              this.toggleChat();
            } else if (btn.action === 'chat') {
              // Pre-fill input or auto-send
              if (btn.label.includes("Yes") || btn.label.includes("Help") || btn.label.includes("Compare") || btn.label.includes("View")) {
                sendUserMessage(btn.label);
              } else {
                input.focus();
              }
            }
          });
          btnGroup.appendChild(button);
        });

        msgContainer.appendChild(btnGroup);
        messagesArea.appendChild(msgContainer);
        messagesArea.scrollTop = messagesArea.scrollHeight;
      };
    },

    generateSessionId: function() {
      return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    },
  };

  window.SANOChatbot = SANOChatbot;
})();
