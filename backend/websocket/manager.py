
import json
from datetime import datetime
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    def waktu_sekarang(self):
        return datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

        await self.broadcast({
            "event": "pengguna.online",
            "judul": "Pengguna Terhubung",
            "aktivitas": "Pengguna baru terhubung ke KosManage",
            "jumlah_online": len(self.active_connections),
            "timestamp": self.waktu_sekarang()
        })

    async def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

            await self.broadcast({
                "event": "pengguna.offline",
                "judul": "Pengguna Terputus",
                "aktivitas": "Pengguna terputus dari KosManage",
                "jumlah_online": len(self.active_connections),
                "timestamp": self.waktu_sekarang()
            })

    async def broadcast(self, message):
        if isinstance(message, str):
            try:
                data = json.loads(message)

                if not isinstance(data, dict):
                    raise ValueError(
                        "Format pesan bukan objek JSON"
                    )

            except (json.JSONDecodeError, ValueError):
                data = {
                    "event": "aktivitas",
                    "judul": "Aktivitas KosManage",
                    "aktivitas": message
                }
        else:
            data = message.copy()

        data.setdefault(
            "timestamp",
            self.waktu_sekarang()
        )

        data.setdefault(
            "jumlah_online",
            len(self.active_connections)
        )

        pesan_json = json.dumps(
            data,
            ensure_ascii=False
        )

        for connection in self.active_connections.copy():
            try:
                await connection.send_text(pesan_json)

            except Exception:
                if connection in self.active_connections:
                    self.active_connections.remove(connection)


manager = ConnectionManager()
