import React from 'react';
import { createRoot } from 'react-dom/client';
import { SanoWidget } from './components/SanoWidget';
import styles from './index.css?inline';

class SanoSDK {
  private initialized = false;

  init(config: any = {}) {
    if (this.initialized) return;
    this.initialized = true;
    
    window.__SANO_CONFIG__ = config;
    
    // Start tracking behavior immediately
    this.startTracking();

    // Create the host div
    const host = document.createElement('div');
    host.id = 'sano-widget-host';
    document.body.appendChild(host);

    // Create Shadow DOM to encapsulate CSS
    const shadow = host.attachShadow({ mode: 'open' });

    // Inject compiled Tailwind CSS and custom styles
    const styleNode = document.createElement('style');
    styleNode.textContent = styles;
    shadow.appendChild(styleNode);

    // Create mount point
    const mountPoint = document.createElement('div');
    shadow.appendChild(mountPoint);

    const root = createRoot(mountPoint);
    root.render(
      <React.StrictMode>
        <SanoWidget />
      </React.StrictMode>
    );
  }

  updateContext(context: any) {
    window.dispatchEvent(new CustomEvent('sano:update_context', { detail: context }));
  }

  private startTracking() {
    const config = window.__SANO_CONFIG__;
    if (!config?.websiteId) return;

    let clickCount = 0;
    let clickTimer: any = null;
    let idleTimer: any = null;
    const apiUrl = config.apiUrl || 'http://localhost:8000';

    const sendEvent = (eventType: string, metadata: any = {}) => {
      fetch(`${apiUrl}/api/v1/websites/${config.websiteId}/events`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          event_type: eventType,
          page_url: window.location.href,
          page_title: document.title,
          metadata_json: JSON.stringify(metadata)
        })
      }).then(res => res.json()).then(data => {
        if (data.action === 'open_chat' && data.message) {
          window.dispatchEvent(new CustomEvent('sano:trigger_chat', { detail: data.message }));
        }
      }).catch(e => console.error('Sano tracking error:', e));
    };

    // Track Rage Clicks
    document.addEventListener('click', (e) => {
      clickCount++;
      clearTimeout(clickTimer);
      if (clickCount >= 4) {
        sendEvent('rage_click');
        clickCount = 0;
      }
      clickTimer = setTimeout(() => { clickCount = 0; }, 2000);
    });

    // Track Idle / Hesitation
    const resetIdle = () => {
      clearTimeout(idleTimer);
      idleTimer = setTimeout(() => {
        sendEvent('inactivity');
      }, 20000); // 20 seconds of inactivity
    };

    ['mousemove', 'mousedown', 'keydown', 'scroll', 'touchstart'].forEach(evt => 
      document.addEventListener(evt, resetIdle, true)
    );
    resetIdle();
    
    // Page load event
    sendEvent('page_navigation');
  }
}

declare global {
  interface Window {
    Sano: SanoSDK;
    __SANO_CONFIG__: any;
  }
}

// Initialize the global Sano object
window.Sano = new SanoSDK();
