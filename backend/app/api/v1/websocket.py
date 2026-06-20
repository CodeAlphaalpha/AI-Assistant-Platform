"""WebSocket endpoint for real-time translation and interpreter mode."""

import json
import asyncio
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.core.security import decode_token
from app.db.database import get_db
from app.db.models import User
from app.services.ai.translation_service import translation_service
from app.services.ai.gemini_service import gemini_service

logger = get_logger("websocket")
router = APIRouter()


class ConnectionManager:
    """Manage WebSocket connections."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[str, Set[str]] = {}

    async def connect(self, websocket: WebSocket, client_id: str, user_id: str):
        """Accept and register connection."""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        
        if user_id not in self.user_connections:
            self.user_connections[user_id] = set()
        self.user_connections[user_id].add(client_id)
        
        logger.info(f"WebSocket connected: client={client_id}, user={user_id}")

    def disconnect(self, client_id: str, user_id: str):
        """Remove connection."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        
        if user_id in self.user_connections:
            self.user_connections[user_id].discard(client_id)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
        
        logger.info(f"WebSocket disconnected: client={client_id}")

    async def send_personal_message(self, message: dict, client_id: str):
        """Send message to specific connection."""
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_json(message)

    async def broadcast_to_user(self, message: dict, user_id: str):
        """Send message to all connections of a user."""
        if user_id in self.user_connections:
            for client_id in self.user_connections[user_id]:
                await self.send_personal_message(message, client_id)


manager = ConnectionManager()


async def get_current_user_ws(token: str, db: AsyncSession) -> User:
    """Get user from WebSocket token."""
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        
        from sqlalchemy.future import select
        result = await db.execute(select(User).filter(User.id == user_id))
        user = result.scalars().first()
        
        if not user:
            raise ValueError("User not found")
        
        return user
    except Exception as e:
        logger.error(f"WebSocket auth failed: {e}")
        raise


@router.websocket("/ws/translate")
async def websocket_translate_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for real-time translation.
    
    Client sends:
    {
        "action": "translate",
        "text": "Hello world",
        "target_language": "es",
        "source_language": "en",
        "include_analysis": true
    }
    
    Server responds:
    {
        "type": "translation",
        "original_text": "Hello world",
        "translated_text": "Hola mundo",
        "analysis": {...}
    }
    """
    import uuid
    client_id = str(uuid.uuid4())
    
    try:
        # Authenticate
        user = await get_current_user_ws(token, db)
        await manager.connect(websocket, client_id, str(user.id))
        
        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to LinguaAI real-time translation",
            "client_id": client_id,
        })
        
        # Message loop
        while True:
            # Receive message
            data = await websocket.receive_json()
            action = data.get("action")
            
            if action == "translate":
                text = data.get("text", "")
                target_lang = data.get("target_language", "es")
                source_lang = data.get("source_language")
                include_analysis = data.get("include_analysis", False)
                
                logger.info(f"WS translate request: {len(text)} chars → {target_lang}")
                
                # Translate
                translated = await translation_service.translate(
                    text=text,
                    target_language=target_lang,
                    source_language=source_lang,
                )
                
                response = {
                    "type": "translation",
                    "original_text": text,
                    "translated_text": translated,
                    "source_language": source_lang,
                    "target_language": target_lang,
                }
                
                # Optional AI analysis
                if include_analysis and text.strip():
                    try:
                        analysis = await gemini_service.analyze_message(
                            original_text=text,
                            translated_text=translated,
                            target_language=target_lang,
                        )
                        response["analysis"] = analysis
                    except Exception as e:
                        logger.error(f"WS analysis failed: {e}")
                        response["analysis"] = None
                
                await websocket.send_json(response)
            
            elif action == "ping":
                await websocket.send_json({"type": "pong"})
            
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"Unknown action: {action}",
                })
    
    except WebSocketDisconnect:
        manager.disconnect(client_id, str(user.id))
        logger.info(f"Client {client_id} disconnected")
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": "Internal server error",
            })
        except:
            pass
        finally:
            manager.disconnect(client_id, str(user.id))


@router.websocket("/ws/interpreter")
async def websocket_interpreter_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    source_lang: str = Query("en"),
    target_lang: str = Query("es"),
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for continuous interpreter mode.
    
    Real-time bidirectional translation with automatic language detection.
    """
    import uuid
    client_id = str(uuid.uuid4())
    
    try:
        user = await get_current_user_ws(token, db)
        await manager.connect(websocket, client_id, str(user.id))
        
        await websocket.send_json({
            "type": "interpreter_ready",
            "source_language": source_lang,
            "target_language": target_lang,
            "message": "Interpreter mode activated",
        })
        
        while True:
            data = await websocket.receive_json()
            action = data.get("action")
            
            if action == "speak":
                text = data.get("text", "")
                auto_detect = data.get("auto_detect", False)
                
                # Detect or use provided language
                detected_lang = source_lang
                if auto_detect:
                    detected_lang = await translation_service.detect_language(text)
                
                # Determine translation direction
                if detected_lang == source_lang:
                    translate_to = target_lang
                else:
                    translate_to = source_lang
                
                # Translate
                translated = await translation_service.translate(
                    text=text,
                    target_language=translate_to,
                    source_language=detected_lang,
                )
                
                await websocket.send_json({
                    "type": "interpreted",
                    "original_text": text,
                    "translated_text": translated,
                    "detected_language": detected_lang,
                    "target_language": translate_to,
                })
            
            elif action == "swap_languages":
                source_lang, target_lang = target_lang, source_lang
                await websocket.send_json({
                    "type": "languages_swapped",
                    "source_language": source_lang,
                    "target_language": target_lang,
                })
            
            elif action == "stop":
                await websocket.send_json({
                    "type": "interpreter_stopped",
                })
                break
    
    except WebSocketDisconnect:
        manager.disconnect(client_id, str(user.id))
    
    except Exception as e:
        logger.error(f"Interpreter WebSocket error: {e}")
        manager.disconnect(client_id, str(user.id))
