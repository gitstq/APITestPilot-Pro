#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test server for APIContract-Forge
用于本地测试的简单HTTP服务器
"""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse


class TestAPIHandler(BaseHTTPRequestHandler):
    """测试API处理器"""
    
    users = [
        {"id": 1, "name": "Alice", "email": "alice@example.com"},
        {"id": 2, "name": "Bob", "email": "bob@example.com"},
    ]
    next_id = 3
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[TEST-SERVER] {self.address_string()} - {format % args}")
    
    def _send_json(self, data, status=200):
        """发送JSON响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def do_OPTIONS(self):
        """处理OPTIONS请求"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        """处理GET请求"""
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == '/api/users':
            # 获取所有用户
            query = parse_qs(parsed.query)
            page = int(query.get('page', [1])[0])
            limit = int(query.get('limit', [10])[0])
            
            start = (page - 1) * limit
            end = start + limit
            
            self._send_json({
                "data": self.users[start:end],
                "total": len(self.users)
            })
        
        elif path.startswith('/api/users/'):
            # 获取单个用户
            try:
                user_id = int(path.split('/')[-1])
                user = next((u for u in self.users if u['id'] == user_id), None)
                if user:
                    self._send_json(user)
                else:
                    self._send_json({"error": "User not found"}, 404)
            except ValueError:
                self._send_json({"error": "Invalid user ID"}, 400)
        
        else:
            self._send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        """处理POST请求"""
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == '/api/users':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                data = json.loads(body)
                
                if not data.get('name') or not data.get('email'):
                    self._send_json({"error": "Name and email are required"}, 400)
                    return
                
                new_user = {
                    "id": self.next_id,
                    "name": data['name'],
                    "email": data['email'],
                    "created_at": "2025-01-01T00:00:00Z"
                }
                self.users.append(new_user)
                self.next_id += 1
                
                self._send_json(new_user, 201)
            
            except json.JSONDecodeError:
                self._send_json({"error": "Invalid JSON"}, 400)
        
        else:
            self._send_json({"error": "Not found"}, 404)


def main():
    """启动测试服务器"""
    port = 8080
    server = HTTPServer(('localhost', port), TestAPIHandler)
    print(f"🚀 Test server running at http://localhost:{port}")
    print("📋 Available endpoints:")
    print("   GET  /api/users")
    print("   GET  /api/users/{id}")
    print("   POST /api/users")
    print("\nPress Ctrl+C to stop")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped")


if __name__ == "__main__":
    main()
