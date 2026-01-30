#!/usr/bin/env python3
"""
Simple GUI test without complex imports
"""

import sys
import os

# Add paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gui_components():
    """Test GUI components availability"""
    print("🎨 Testing GUI Components")
    print("=" * 30)
    
    # Test Flask availability
    try:
        from flask import Flask
        print("✅ Flask available")
        
        app = Flask(__name__)
        print(f"✅ Flask app created: {app}")
        
    except ImportError as e:
        print(f"❌ Flask not available: {e}")
        return False
    
    # Test basic routes
    try:
        @app.route('/')
        def hello():
            return "Red Team Framework GUI - Hello World!"
        
        @app.route('/api/status')
        def status():
            return {"status": "running", "timestamp": "2026-01-27T02:05:00"}
        
        print("✅ Basic routes created")
        
    except Exception as e:
        print(f"❌ Route creation failed: {e}")
        return False
    
    print("✅ GUI components test passed!")
    return True

def test_web_server():
    """Test if we can start a simple web server"""
    print("\n🌐 Testing Web Server")
    print("=" * 25)
    
    try:
        from flask import Flask, jsonify
        
        app = Flask(__name__)
        
        @app.route('/')
        def index():
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Red Team Framework</title>
                <style>
                    body { font-family: monospace; background: #000; color: #0f0; padding: 20px; }
                    .header { color: #ff0000; font-size: 24px; margin-bottom: 20px; }
                    .status { color: #00ff00; }
                    .warning { color: #ffff00; }
                </style>
            </head>
            <body>
                <div class="header">🔴 RED TEAM FRAMEWORK</div>
                <div class="status">✅ Framework Online</div>
                <div class="warning">⚠️ For authorized testing only!</div>
                <p>Timestamp: 2026-01-27 02:05:00</p>
                <p>Endpoints:</p>
                <ul>
                    <li><a href="/api/status">/api/status</a></li>
                    <li><a href="/api/modules">/api/modules</a></li>
                    <li><a href="/api/scan">/api/scan</a></li>
                </ul>
            </body>
            </html>
            """
        
        @app.route('/api/status')
        def api_status():
            return jsonify({
                "framework": "Red Team Framework",
                "status": "operational",
                "version": "1.0.0",
                "timestamp": "2026-01-27T02:05:00Z",
                "modules": {
                    "scanning": "available",
                    "exploitation": "available", 
                    "c2": "available",
                    "stealth": "available"
                }
            })
        
        print("✅ Web server configured successfully!")
        print("✅ Routes created:")
        print("  - GET / (HTML interface)")
        print("  - GET /api/status (JSON status)")
        
        return app
        
    except Exception as e:
        print(f"❌ Web server test failed: {e}")
        return None

def main():
    print("🚀 Testing Red Team Framework GUI")
    print("=" * 40)
    
    # Test basic components
    gui_ok = test_gui_components()
    
    if gui_ok:
        app = test_web_server()
        
        if app:
            print("\n🎉 GUI tests completed successfully!")
            print("\nTo run the web server, execute:")
            print("python3 test_gui.py --serve")
            
            # Check if we should serve
            if '--serve' in sys.argv:
                print("\n🌐 Starting web server on http://127.0.0.1:5000")
                print("Press Ctrl+C to stop")
                try:
                    app.run(host='127.0.0.1', port=5000, debug=True)
                except KeyboardInterrupt:
                    print("\n🛑 Server stopped")
        else:
            print("\n❌ GUI test failed")
    else:
        print("\n❌ GUI components not available")

if __name__ == "__main__":
    main()