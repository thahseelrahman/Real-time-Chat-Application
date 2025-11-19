from typing import Dict, List
from app.models import Message, Room
from datetime import datetime

class ChatManager:
    """Manages chat rooms and message history"""
    
    def __init__(self):
        # Store rooms: {room_name: Room}
        self.rooms: Dict[str, Room] = {}
        
        # Store message history: {room_name: [messages]}
        self.message_history: Dict[str, List[Message]] = {}
        
        # Create default rooms
        self.create_room("general")
        self.create_room("random")
        self.create_room("tech-talk")
    
    def create_room(self, room_name: str) -> Room:
        """Create a new chat room"""
        if room_name not in self.rooms:
            self.rooms[room_name] = Room(name=room_name)
            self.message_history[room_name] = []
            print(f"📝 Created room: {room_name}")
        return self.rooms[room_name]
    
    def add_message(self, message: Message) -> None:
        """Add message to room history"""
        room = message.room
        
        if room not in self.message_history:
            self.create_room(room)
        
        self.message_history[room].append(message)
        
        # Update room message count
        if room in self.rooms:
            self.rooms[room].message_count += 1
        
        # Keep only last 100 messages per room
        if len(self.message_history[room]) > 100:
            self.message_history[room] = self.message_history[room][-100:]
    
    def get_room_history(self, room: str) -> List[dict]:
        """Get message history for a room"""
        if room in self.message_history:
            return [msg.dict() for msg in self.message_history[room]]
        return []
    
    def add_user_to_room(self, room: str, username: str) -> None:
        """Add user to room"""
        if room not in self.rooms:
            self.create_room(room)
        
        if username not in self.rooms[room].users:
            self.rooms[room].users.append(username)
    
    def remove_user_from_room(self, room: str, username: str) -> None:
        """Remove user from room"""
        if room in self.rooms:
            if username in self.rooms[room].users:
                self.rooms[room].users.remove(username)
    
    def get_room_info(self, room: str) -> dict:
        """Get room information"""
        if room in self.rooms:
            return self.rooms[room].dict()
        return None
    
    def get_all_rooms(self) -> List[dict]:
        """Get all rooms with info"""
        return [
            {
                **room.dict(),
                'online_users': len(room.users)
            }
            for room in self.rooms.values()
        ]

# Global chat manager instance
chat_manager = ChatManager()
