from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.connection_manager import manager
from app.chat_manager import chat_manager
from app.models import Message
import json

app = FastAPI(title="Real-time Chat Application", version="1.0.0")

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve HTML
@app.get("/")
def home():
    return FileResponse("static/index.html")

# WebSocket endpoint
@app.websocket("/ws/{room}/{username}")
async def websocket_endpoint(websocket: WebSocket, room: str, username: str):
    """WebSocket connection handler"""
    
    # Connect user
    await manager.connect(websocket, username, room)
    chat_manager.add_user_to_room(room, username)
    
    # Send room history to new user
    history = chat_manager.get_room_history(room)
    await manager.send_personal_message(username, room, {
        "type": "history",
        "messages": history
    })
    
    # Notify room about new user
    join_message = Message(
        username=username,
        room=room,
        message=f"{username} joined the room",
        message_type="join"
    )
    chat_manager.add_message(join_message)
    await manager.broadcast_to_room(room, join_message.dict())
    
    # Send updated user list
    await broadcast_user_list(room)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            
            message_type = data.get("type", "message")
            
            if message_type == "message":
                # Regular chat message
                message = Message(
                    username=username,
                    room=room,
                    message=data.get("message", ""),
                    message_type="message"
                )
                chat_manager.add_message(message)
                await manager.broadcast_to_room(room, message.dict())
            
            elif message_type == "typing":
                # Typing indicator (don't save to history)
                typing_msg = {
                    "type": "typing",
                    "username": username,
                    "room": room,
                    "is_typing": data.get("is_typing", False)
                }
                await manager.broadcast_to_room(room, typing_msg)
    
    except WebSocketDisconnect:
        # User disconnected
        manager.disconnect(username, room)
        chat_manager.remove_user_from_room(room, username)
        
        # Notify room about user leaving
        leave_message = Message(
            username=username,
            room=room,
            message=f"{username} left the room",
            message_type="leave"
        )
        chat_manager.add_message(leave_message)
        await manager.broadcast_to_room(room, leave_message.dict())
        
        # Send updated user list
        await broadcast_user_list(room)

async def broadcast_user_list(room: str):
    """Broadcast updated user list to room"""
    users = manager.get_room_users(room)
    await manager.broadcast_to_room(room, {
        "type": "user_list",
        "users": users
    })

# REST API endpoints
@app.get("/api/rooms")
def get_rooms():
    """Get all chat rooms"""
    return {
        "rooms": chat_manager.get_all_rooms(),
        "total_rooms": len(chat_manager.rooms)
    }

@app.get("/api/rooms/{room}")
def get_room_info(room: str):
    """Get specific room info"""
    info = chat_manager.get_room_info(room)
    if info:
        info['online_users'] = manager.get_user_count(room)
        info['user_list'] = manager.get_room_users(room)
        return info
    return {"error": "Room not found"}

@app.get("/api/rooms/{room}/history")
def get_room_history(room: str):
    """Get room message history"""
    return {
        "room": room,
        "messages": chat_manager.get_room_history(room)
    }

@app.get("/api/health")
def health():
    """Health check"""
    return {
        "status": "healthy",
        "service": "Real-time Chat",
        "active_rooms": len(manager.get_all_rooms()),
        "version": "1.0.0"
    }
