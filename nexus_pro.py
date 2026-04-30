"""
NEXUS PRO - Enterprise Chat System with Admin Panel
"""

import asyncio
import threading
import json
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

TCP_PORT = 5001
WEB_PORT = 8081
messages = []
clients = {}

# Admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

class ChatServer:
    async def start(self):
        server = await asyncio.start_server(self.handle_client, '0.0.0.0', TCP_PORT)
        print(f'====================================')
        print(f'     NEXUS PRO CHAT SYSTEM')
        print(f'====================================')
        print(f'TCP Port: {TCP_PORT}')
        print(f'Web Port: {WEB_PORT}')
        print(f'Admin: {ADMIN_USERNAME} / {ADMIN_PASSWORD}')
        print(f'====================================')
        async with server:
            await server.serve_forever()
    
    async def handle_client(self, reader, writer):
        writer.write(b'Enter your username: ')
        await writer.drain()
        data = await reader.read(100)
        name = data.decode().strip()
        clients[name] = writer
        print(f'User {name} connected')
        
        messages.append({'type': 'system', 'content': f'{name} joined Nexus Pro', 'time': datetime.now().strftime("%H:%M:%S")})
        
        while True:
            data = await reader.read(1024)
            if not data:
                break
            msg = data.decode().strip()
            if msg == '/quit':
                break
            messages.append({'type': 'chat', 'sender': name, 'content': msg, 'time': datetime.now().strftime("%H:%M:%S")})
            for client in clients.values():
                try:
                    client.write(f'{name}: {msg}\n'.encode())
                    await client.drain()
                except:
                    pass
        
        del clients[name]
        messages.append({'type': 'system', 'content': f'{name} left Nexus Pro', 'time': datetime.now().strftime("%H:%M:%S")})

HTML = '''<!DOCTYPE html>
<html>
<head>
    <title>Nexus Pro | Chat System</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); height: 100vh; display: flex; justify-content: center; align-items: center; }
        
        .container { width: 95%; max-width: 1400px; height: 90vh; background: white; border-radius: 16px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); display: flex; overflow: hidden; }
        
        .sidebar { width: 280px; background: #1a1a2e; color: white; display: flex; flex-direction: column; }
        .sidebar-header { padding: 25px; background: #16213e; text-align: center; }
        .sidebar-header h2 { font-size: 20px; margin-bottom: 5px; }
        .sidebar-header p { font-size: 12px; opacity: 0.7; }
        .online-users { flex: 1; padding: 20px; }
        .online-users h3 { font-size: 14px; margin-bottom: 15px; color: #4a9eff; }
        .user-list { list-style: none; }
        .user-list li { padding: 8px 0; display: flex; align-items: center; gap: 10px; border-bottom: 1px solid rgba(255,255,255,0.1); }
        .user-list li .status { width: 8px; height: 8px; background: #2ecc71; border-radius: 50%; }
        .sidebar-footer { padding: 20px; border-top: 1px solid rgba(255,255,255,0.1); font-size: 12px; text-align: center; }
        
        .chat-area { flex: 1; display: flex; flex-direction: column; background: #f8f9fa; }
        .chat-header { background: white; padding: 20px 25px; border-bottom: 1px solid #e0e0e0; display: flex; justify-content: space-between; align-items: center; }
        .chat-header h2 { color: #1a1a2e; font-size: 18px; }
        .chat-header .badge { background: #2ecc71; padding: 5px 12px; border-radius: 20px; font-size: 12px; color: white; }
        
        .messages { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 12px; }
        .message { max-width: 70%; padding: 10px 15px; border-radius: 12px; animation: fadeIn 0.3s; }
        .message.system { align-self: center; background: #e0e0e0; color: #555; font-size: 12px; max-width: 90%; text-align: center; }
        .message.chat { align-self: flex-start; background: white; box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
        .message.own { align-self: flex-end; background: #2a5298; color: white; }
        .message-header { font-size: 11px; margin-bottom: 5px; opacity: 0.7; display: flex; justify-content: space-between; }
        .message-content { word-wrap: break-word; }
        
        .input-area { padding: 20px; background: white; border-top: 1px solid #e0e0e0; display: flex; gap: 12px; }
        .input-area input { flex: 1; padding: 12px; border: 2px solid #e0e0e0; border-radius: 25px; font-size: 14px; outline: none; transition: all 0.3s; }
        .input-area input:focus { border-color: #2a5298; }
        .input-area button { padding: 12px 25px; background: #2a5298; color: white; border: none; border-radius: 25px; cursor: pointer; font-weight: bold; transition: all 0.3s; }
        .input-area button:hover { background: #1e3c72; transform: translateY(-2px); }
        
        .login-screen { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.95); backdrop-filter: blur(10px); display: flex; justify-content: center; align-items: center; z-index: 2000; }
        .login-box { background: white; padding: 40px; border-radius: 20px; width: 90%; max-width: 400px; text-align: center; }
        .login-box h2 { color: #2a5298; margin-bottom: 10px; }
        .login-box input { width: 100%; padding: 12px; margin: 10px 0; border: 2px solid #e0e0e0; border-radius: 10px; }
        .login-box button { width: 100%; padding: 12px; background: #2a5298; color: white; border: none; border-radius: 10px; cursor: pointer; font-weight: bold; margin-top: 10px; }
        .error { color: red; font-size: 12px; margin-top: 10px; display: none; }
        
        .join-screen { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.9); backdrop-filter: blur(10px); display: flex; justify-content: center; align-items: center; z-index: 1000; }
        .join-box { background: white; padding: 40px; border-radius: 20px; width: 90%; max-width: 400px; text-align: center; }
        .join-box h2 { color: #2a5298; margin-bottom: 10px; }
        .join-box input { width: 100%; padding: 12px; margin: 10px 0; border: 2px solid #e0e0e0; border-radius: 10px; }
        .join-box button { width: 100%; padding: 12px; background: #2a5298; color: white; border: none; border-radius: 10px; cursor: pointer; font-weight: bold; }
        
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .admin-badge { background: #e74c3c; color: white; padding: 2px 8px; border-radius: 12px; font-size: 10px; margin-left: 8px; }
    </style>
</head>
<body>
    <!-- Admin Login -->
    <div id="loginScreen" class="login-screen">
        <div class="login-box">
            <h2>Admin Login</h2>
            <input type="text" id="adminUser" placeholder="Username">
            <input type="password" id="adminPass" placeholder="Password">
            <button onclick="adminLogin()">Login as Admin</button>
            <div id="loginError" class="error"></div>
            <hr style="margin: 20px 0;">
            <button onclick="showJoinScreen()" style="background: #555;">Continue as Guest</button>
        </div>
    </div>
    
    <!-- User Join -->
    <div id="joinScreen" class="join-screen" style="display: none;">
        <div class="join-box">
            <h2>Nexus Pro Chat</h2>
            <input type="text" id="nickname" placeholder="Enter your name">
            <button onclick="joinAsUser()">Join Chat</button>
        </div>
    </div>
    
    <!-- Main Chat -->
    <div id="chat" class="container" style="display: none;">
        <div class="sidebar">
            <div class="sidebar-header">
                <h2>Nexus Pro</h2>
                <p>Enterprise Chat</p>
            </div>
            <div class="online-users">
                <h3>Online Users</h3>
                <ul class="user-list" id="userList">
                    <li><span class="status"></span> Loading...</li>
                </ul>
            </div>
            <div class="sidebar-footer">
                <span id="userRole">Guest User</span><br>
                <small>Chat System v1.0</small>
            </div>
        </div>
        
        <div class="chat-area">
            <div class="chat-header">
                <h2>General Channel <span id="adminBadge"></span></h2>
                <span class="badge" id="onlineCount">0 Online</span>
            </div>
            <div id="messages" class="messages"></div>
            <div class="input-area">
                <input type="text" id="message" placeholder="Type your message..." onkeypress="if(event.key==='Enter') sendMessage()">
                <button onclick="sendMessage()">Send</button>
            </div>
        </div>
    </div>
    
    <script>
        let isAdmin = false;
        let nickname = '';
        let lastCount = 0;
        
        function adminLogin() {
            const user = document.getElementById('adminUser').value;
            const pass = document.getElementById('adminPass').value;
            
            if (user === 'admin' && pass === 'admin123') {
                isAdmin = true;
                nickname = 'Admin';
                document.getElementById('loginScreen').style.display = 'none';
                document.getElementById('chat').style.display = 'flex';
                document.getElementById('userRole').innerHTML = 'Admin User';
                document.getElementById('adminBadge').innerHTML = '<span class="admin-badge">ADMIN</span>';
                startChat();
            } else {
                document.getElementById('loginError').innerText = 'Wrong username or password';
                document.getElementById('loginError').style.display = 'block';
            }
        }
        
        function showJoinScreen() {
            document.getElementById('loginScreen').style.display = 'none';
            document.getElementById('joinScreen').style.display = 'flex';
        }
        
        function joinAsUser() {
            nickname = document.getElementById('nickname').value.trim();
            if (!nickname) {
                alert('Please enter your name');
                return;
            }
            isAdmin = false;
            document.getElementById('joinScreen').style.display = 'none';
            document.getElementById('chat').style.display = 'flex';
            document.getElementById('userRole').innerHTML = 'Regular User';
            startChat();
        }
        
        async function startChat() {
            setInterval(pollMessages, 1000);
            setInterval(updateStatus, 3000);
            pollMessages();
            updateStatus();
        }
        
        async function sendMessage() {
            const input = document.getElementById('message');
            const msg = input.value.trim();
            if (!msg) return;
            
            await fetch('/api/send', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    nickname: isAdmin ? 'Admin' : nickname,
                    message: msg,
                    isAdmin: isAdmin
                })
            });
            input.value = '';
        }
        
        async function pollMessages() {
            try {
                const res = await fetch('/api/messages');
                const data = await res.json();
                
                if (data.messages && data.messages.length > lastCount) {
                    data.messages.slice(lastCount).forEach(displayMessage);
                    lastCount = data.messages.length;
                }
            } catch(e) {}
        }
        
        async function updateStatus() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                document.getElementById('onlineCount').innerHTML = data.count + ' Online';
                
                const userList = document.getElementById('userList');
                userList.innerHTML = '';
                data.users.forEach(user => {
                    const li = document.createElement('li');
                    li.innerHTML = '<span class="status"></span> ' + user;
                    userList.appendChild(li);
                });
            } catch(e) {}
        }
        
        function displayMessage(msg) {
            const container = document.getElementById('messages');
            const div = document.createElement('div');
            div.className = 'message ' + msg.type;
            
            if (msg.type === 'chat') {
                const isOwn = (msg.sender === nickname || (msg.sender === 'Admin' && isAdmin));
                if (isOwn) div.classList.add('own');
                
                let senderName = msg.sender;
                if (msg.sender === 'Admin') {
                    senderName = 'Admin';
                }
                
                div.innerHTML = `
                    <div class="message-header">
                        <strong>${escapeHtml(senderName)}</strong>
                        <span>${msg.time}</span>
                    </div>
                    <div class="message-content">${escapeHtml(msg.content)}</div>
                `;
            } else {
                div.innerHTML = msg.content;
            }
            
            container.appendChild(div);
            container.scrollTop = container.scrollHeight;
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
    </script>
</body>
</html>
'''

class WebHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML.encode())
        elif self.path == '/api/messages':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'messages': messages[-50:]}).encode())
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'count': len(clients), 'users': list(clients.keys())}).encode())
        else:
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/api/send':
            length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(length))
            sender = data['nickname']
            if data.get('isAdmin'):
                sender = 'Admin'
            messages.append({
                'type': 'chat',
                'sender': sender,
                'content': data['message'],
                'time': datetime.now().strftime('%H:%M:%S')
            })
            self.send_response(200)
            self.end_headers()
    
    def log_message(self, format, *args):
        pass

def run_web():
    os.makedirs('static', exist_ok=True)
    server = HTTPServer(('localhost', WEB_PORT), WebHandler)
    print(f'Web Interface: http://localhost:{WEB_PORT}')
    server.serve_forever()

async def main():
    print()
    web_thread = threading.Thread(target=run_web, daemon=True)
    web_thread.start()
    await asyncio.sleep(1)
    await ChatServer().start()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nServer stopped')