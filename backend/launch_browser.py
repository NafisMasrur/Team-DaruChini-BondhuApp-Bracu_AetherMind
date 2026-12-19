"""Start Bondhu on loopback and open the browser after startup."""
import socket
import sys
import webbrowser
import uvicorn


class LocalServer(uvicorn.Server):
    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if self.started:
            url = f"http://127.0.0.1:{self.config.port}/"
            if "--lessons" in sys.argv:
                url += "lessons.html"
            print("Open Bondhu:", url, flush=True)
            from app.llm import provider_status
            from app.ai_config import ai_config
            status = provider_status()
            print("AI provider:", status["ai_provider"], status.get("ai_status", ""), flush=True)
            print("Gemini AI helper:", f"ON ({ai_config.model})" if ai_config.enabled else "OFF", flush=True)
            webbrowser.open(url)


if __name__ == "__main__":
    with socket.socket() as listener:
        for port in (8000, 8020, 0):
            try:
                listener.bind(("127.0.0.1", port))
                break
            except OSError as exc:
                if not port or exc.errno not in (98, 10048, 10013):
                    raise
        config = uvicorn.Config("run_local:app", host="127.0.0.1",
                                port=listener.getsockname()[1])
        server = LocalServer(config)
        server.run(sockets=[listener])
        if not server.started:
            raise SystemExit(1)
