import uuid
import time
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class SessionMemory:
    def __init__(self, max_sessions: int = 100, session_timeout_hours: int = 24):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.max_sessions = max_sessions
        self.session_timeout_hours = session_timeout_hours
        
    def create_session(self) -> str:
        """
        Create a new session and return the session ID
        """
        # Clean up expired sessions
        self._cleanup_expired_sessions()
        
        # Check if we've reached the maximum number of sessions
        if len(self.sessions) >= self.max_sessions:
            # Remove the oldest session
            oldest_session_id = min(
                self.sessions.keys(),
                key=lambda sid: self.sessions[sid]['created_at']
            )
            del self.sessions[oldest_session_id]
            logger.info(f"Removed oldest session {oldest_session_id} due to max sessions limit")
        
        # Create new session
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            'created_at': datetime.now(),
            'last_activity': datetime.now(),
            'messages': [],
            'message_count': 0
        }
        
        logger.info(f"Created new session: {session_id}")
        return session_id
    
    def add_message(self, session_id: str, message_type: str, content: str, agent: Optional[str] = None) -> bool:
        """
        Add a message to a session
        """
        if session_id not in self.sessions:
            logger.warning(f"Attempted to add message to non-existent session: {session_id}")
            return False
        
        message = {
            'type': message_type,
            'content': content,
            'timestamp': datetime.now(),
            'agent': agent
        }
        
        self.sessions[session_id]['messages'].append(message)
        self.sessions[session_id]['message_count'] += 1
        self.sessions[session_id]['last_activity'] = datetime.now()
        
        logger.debug(f"Added message to session {session_id}: {message_type} ({len(content)} chars)")
        return True
    
    def get_conversation(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Get the conversation history for a session
        """
        if session_id not in self.sessions:
            logger.warning(f"Attempted to get conversation for non-existent session: {session_id}")
            return []
        
        # Update last activity
        self.sessions[session_id]['last_activity'] = datetime.now()
        
        return self.sessions[session_id]['messages'].copy()
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session information
        """
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        return {
            'session_id': session_id,
            'created_at': session['created_at'],
            'last_activity': session['last_activity'],
            'message_count': session['message_count'],
            'is_active': self._is_session_active(session_id)
        }
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")
            return True
        return False
    
    def _is_session_active(self, session_id: str) -> bool:
        """
        Check if a session is still active (not expired)
        """
        if session_id not in self.sessions:
            return False
        
        session = self.sessions[session_id]
        timeout_threshold = datetime.now() - timedelta(hours=self.session_timeout_hours)
        
        return session['last_activity'] > timeout_threshold
    
    def _cleanup_expired_sessions(self) -> int:
        """
        Remove expired sessions and return the number of sessions removed
        """
        expired_sessions = []
        timeout_threshold = datetime.now() - timedelta(hours=self.session_timeout_hours)
        
        for session_id, session in self.sessions.items():
            if session['last_activity'] < timeout_threshold:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
        
        return len(expired_sessions)
    
    def get_active_sessions_count(self) -> int:
        """
        Get the number of active sessions
        """
        self._cleanup_expired_sessions()
        return len(self.sessions)
    
    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get statistics about all sessions
        """
        self._cleanup_expired_sessions()
        
        total_messages = sum(session['message_count'] for session in self.sessions.values())
        avg_messages_per_session = total_messages / len(self.sessions) if self.sessions else 0
        
        return {
            'total_sessions': len(self.sessions),
            'total_messages': total_messages,
            'avg_messages_per_session': round(avg_messages_per_session, 2),
            'max_sessions': self.max_sessions,
            'session_timeout_hours': self.session_timeout_hours
        } 