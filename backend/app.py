"""
SANO Backend - Simple Mock Server
Lightweight backend for testing frontend without complex dependencies
"""
import json
import uuid
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import threading

# Mock database
SESSIONS = {}
MESSAGES = {}
USERS = {} # Stores user_id -> user details, and email -> user_id

class SANOHandler(BaseHTTPRequestHandler):
    """HTTP request handler for SANO API"""
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        path = urlparse(self.path).path
        
        # Health check
        if path == '/health':
            self.send_json_response({
                "status": "ok",
                "service": "SANO Backend",
                "version": "1.0.0",
                "environment": "development"
            })
        
        # Get all sessions
        elif path == '/api/v1/sessions':
            sessions_list = list(SESSIONS.values())
            self.send_json_response(sessions_list)
        
        # Get specific session
        elif path.startswith('/api/v1/sessions/'):
            session_id = path.split('/')[-1]
            if session_id in SESSIONS:
                session = SESSIONS[session_id].copy()
                session['messages'] = MESSAGES.get(session_id, [])
                self.send_json_response(session)
            else:
                self.send_error_response(404, "Session not found")
        
        else:
            self.send_error_response(404, "Not found")
    
    def do_POST(self):
        """Handle POST requests"""
        path = urlparse(self.path).path
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode() if content_length > 0 else '{}'
        
        try:
            data = json.loads(body)
        except:
            data = {}
        
        # Auth routes
        if path == '/api/v1/auth/signup':
            email = data.get('email')
            password = data.get('password')
            
            if not email or not password:
                self.send_error_response(400, "Email and password are required")
                return
                
            # Check if email exists
            if any(u.get('email') == email for u in USERS.values()):
                self.send_error_response(400, "Email already exists")
                return
                
            user_id = str(uuid.uuid4())
            USERS[user_id] = {
                "id": user_id,
                "email": email,
                "password": password # In a real app, hash this!
            }
            self.send_json_response({"success": True, "user": {"id": user_id, "email": email}}, 201)
            return

        elif path == '/api/v1/auth/login':
            email = data.get('email')
            password = data.get('password')
            
            if not email or not password:
                self.send_error_response(400, "Email and password are required")
                return
                
            # Find user
            user = next((u for u in USERS.values() if u.get('email') == email and u.get('password') == password), None)
            
            if not user:
                self.send_error_response(401, "Invalid email or password")
                return
                
            self.send_json_response({"success": True, "user": {"id": user["id"], "email": user["email"]}}, 200)
            return

        # Create new session
        elif path == '/api/v1/sessions':
            session_id = str(uuid.uuid4())
            session = {
                "id": session_id,
                "title": data.get("title", f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"),
                "messages": [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "status": "active"
            }
            SESSIONS[session_id] = session
            MESSAGES[session_id] = []
            self.send_json_response(session, 201)
        
        # Send message
        elif '/api/v1/sessions/' in path and path.endswith('/messages'):
            session_id = path.split('/')[4]
            if session_id not in SESSIONS:
                self.send_error_response(404, "Session not found")
                return
            
            # data is already parsed at the beginning of do_POST
                
            # Initialize session if needed
            if session_id not in MESSAGES:
                MESSAGES[session_id] = []
            
            # Keep history for context (simplified)
            history = ""
            for msg in MESSAGES[session_id][-5:]:  # Last 5 messages for context
                role = "User" if msg["role"] == "user" else "SANO Assistant"
                history += f"{role}: {msg['content']}\n"
                
            user_message = {
                "id": str(uuid.uuid4()),
                "content": data.get('content', ''),
                "role": "user",
                "timestamp": datetime.now().isoformat()
            }
            MESSAGES[session_id].append(user_message)
            
            try:
                import os
                from dotenv import load_dotenv
                from openai import OpenAI
                
                load_dotenv()
                openai_api_key = os.getenv("LLM_API_KEY")
                
                if not openai_api_key or not openai_api_key.startswith("sk-"):
                    raise ValueError("Invalid or missing OpenAI API Key")
                    
                client = OpenAI(api_key=openai_api_key)
                
                # Construct the prompt with context
                prompt = f"Conversation History:\n{history}\nUser: {user_message['content']}"
                
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are SANO, a Sentience-Aware Neural Orchestrator, an intelligent AI assistant. Respond helpfully, professionally, and concisely."},
                        {"role": "user", "content": prompt}
                    ]
                )
                ai_text = response.choices[0].message.content
                
                # Fallback if empty response
                if not ai_text:
                    ai_text = "I'm sorry, I couldn't generate a response."
                    
            except Exception as e:
                print(f"OpenAI API Error: {e}")
                # Fallback to simulated intelligence if API fails
                user_text = user_message['content'].lower()
                if "what is sano" in user_text or "about" in user_text or "who are you" in user_text:
                    ai_text = "SANO (Sentience-Aware Neural Orchestrator) is a next-generation AI platform that transforms customer support from reactive to predictive. I analyze user behavior to anticipate issues and provide zero-query resolutions."
                elif "how" in user_text and "work" in user_text:
                    ai_text = "I work in three steps: 1) Observe & Understand your behavioral signals, 2) Predict & Reason using my neural engine to find the right resolution, and 3) Resolve Effortlessly by providing you with the exact answer before you even have to ask."
                elif "hello" in user_text or "hi" in user_text or "hey" in user_text:
                    ai_text = "Hello! I am SANO. I've been quietly observing your context. How can I assist you today?"
                elif "price" in user_text or "cost" in user_text or "plan" in user_text:
                    ai_text = "We offer flexible pricing plans starting with a 14-day free trial. I can connect you with our sales team for an enterprise quote tailored to your volume."
                elif "guide" in user_text or "help" in user_text:
                    ai_text = "I can certainly guide you. Since SANO is a zero-query system, I'm already tracking your session. You can explore the Dashboard to see real-time analytics, or the About page to learn about our neural core."
                elif "ready" in user_text:
                    ai_text = "Yes, SANO is fully ready and operational. My neural pathways are active and I'm currently processing your session in real-time."
                else:
                    ai_text = f"As the Sentience-Aware Neural Orchestrator, I've analyzed your behavior and intent regarding '{user_message['content']}'. I'm currently cross-referencing this with our knowledge base to provide a zero-query resolution."

            ai_response = {
                "message": ai_text,
                "intent": "general_inquiry",
                "resolution": "answered",
                "confidence_score": 0.95
            }
            
            # Add assistant message
            assistant_message = {
                "id": str(uuid.uuid4()),
                "content": ai_text,
                "role": "assistant",
                "timestamp": datetime.now().isoformat()
            }
            MESSAGES[session_id].append(assistant_message)
            
            self.send_json_response(ai_response)
        
        else:
            self.send_error_response(404, "Endpoint not found")
    
    def do_DELETE(self):
        """Handle DELETE requests"""
        path = urlparse(self.path).path
        
        if path.startswith('/api/v1/sessions/'):
            session_id = path.split('/')[-1]
            if session_id in SESSIONS:
                del SESSIONS[session_id]
                if session_id in MESSAGES:
                    del MESSAGES[session_id]
                self.send_json_response({"success": True})
            else:
                self.send_error_response(404, "Session not found")
        else:
            self.send_error_response(404, "Endpoint not found")
    
    def send_json_response(self, data, status=200):
        """Send JSON response with CORS headers"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_error_response(self, status, message):
        """Send error response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode())
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass


def start_server(host='0.0.0.0', port=8000):
    """Start the SANO backend server"""
    server_address = (host, port)
    httpd = HTTPServer(server_address, SANOHandler)
    print(f"🚀 SANO Backend running on http://{host}:{port}")
    print(f"📊 Health check: http://{host}:{port}/health")
    print(f"💬 API: http://{host}:{port}/api/v1/")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n✅ Server stopped")
        httpd.server_close()


if __name__ == '__main__':
    start_server()
