#!/usr/bin/env python3
import http.server
import socketserver
import webbrowser
import threading
import os
import sys

PORT = 8000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

def open_browser():
    print(f"🌍 Ouverture automatique du navigateur sur http://localhost:{PORT}...")
    webbrowser.open(f"http://localhost:{PORT}")

def run_server():
    # Allow port reuse
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"🚀 Serveur web de chat TechCorp démarré sur http://localhost:{PORT}")
        print("Pour arrêter le serveur, appuyez sur Ctrl+C")
        httpd.serve_forever()

if __name__ == "__main__":
    # Start browser after 1.5 seconds in a background thread
    threading.Timer(1.5, open_browser).start()
    try:
        run_server()
    except KeyboardInterrupt:
        print("\n👋 Fermeture du serveur de chat TechCorp.")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erreur lors du lancement du serveur : {e}")
        sys.exit(1)
