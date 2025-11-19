from fastapi import WebSocket
from typing import Dict, List
import json

class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        # Store connections: {room: {username: websocket}}
        self.active_connections: Dict[str, Dict[str, WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, username: str, room: str):
        """Connect a user to a room"""
        await websocket.accept()
        
        if room not in self.active_connections:
            self.active_connections[room] = {}
        
        self.active_connections[room][username] = websocket
        print(f"✅ {username} connected to {room}")
    
    def disconnect(self, username: str, room: str):
        """Disconnect a user from a room"""
        if room in self.active_connections:
            if username in self.active_connections[room]:
                del self.active_connections[room][username]
                print(f"❌ {username} disconnected from {room}")
            
            # Remove empty rooms
            if not self.active_connections[room]:
                del self.active_connections[room]
    
    async def broadcast_to_room(self, room: str, message: dict):
        """Send message to all users in a room"""
        if room in self.active_connections:
            disconnected = []
            
            for username, connection in self.active_connections[room].items():
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Error sending to {username}: {e}")
                    disconnected.append(username)
            
            # Clean up disconnected users
            for username in disconnected:
                self.disconnect(username, room)
    
    async def send_personal_message(self, username: str, room: str, message: dict):
        """Send message to specific user"""
        if room in self.active_connections:
            if username in self.active_connections[room]:
                try:
                    await self.active_connections[room][username].send_json(message)
                except Exception as e:
                    print(f"Error sending to {username}: {e}")
    
    def get_room_users(self, room: str) -> List[str]:
        """Get list of users in a room"""
        if room in self.active_connections:
            return list(self.active_connections[room].keys())
        return []
    
    def get_all_rooms(self) -> List[str]:
        """Get list of all active rooms"""
        return list(self.active_connections.keys())
    
    def get_user_count(self, room: str) -> int:
        """Get number of users in a room"""
        return len(self.get_room_users(room))

# Global connection manager instance
manager = ConnectionManager()
