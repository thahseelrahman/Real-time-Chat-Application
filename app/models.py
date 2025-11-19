from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

class Message(BaseModel):
    """Chat message model"""
    username: str
    room: str
    message: str
    timestamp: str = None
    message_type: str = "message"  # message, join, leave, typing
    
    def __init__(self, **data):
        if 'timestamp' not in data:
            data['timestamp'] = datetime.now().strftime('%H:%M:%S')
        super().__init__(**data)

class User(BaseModel):
    """User model"""
    username: str
    room: str
    connected_at: str = None
    
    def __init__(self, **data):
        if 'connected_at' not in data:
            data['connected_at'] = datetime.now().isoformat()
        super().__init__(**data)

class Room(BaseModel):
    """Chat room model"""
    name: str
    users: List[str] = []
    message_count: int = 0
    created_at: str = None
    
    def __init__(self, **data):
        if 'created_at' not in data:
            data['created_at'] = datetime.now().isoformat()
        super().__init__(**data)
