from typing import Dict, List, Any


class HistoryService:
    def __init__(self):
        self.histories: Dict[str, List[Dict[str, str]]] = {}

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        """Get chat history for a session"""
        return self.histories.get(session_id, [])

    def add_to_history(self, session_id: str, role: str, content: str):
        """Add a message to the chat history"""
        if session_id not in self.histories:
            self.histories[session_id] = []
        
        self.histories[session_id].append({
            "role": role,
            "content": content
        })

    def add_user_message(self, session_id: str, content: str):
        """Add a user message to history"""
        self.add_to_history(session_id, "user", content)

    def add_model_message(self, session_id: str, content: str):
        """Add a model message to history"""
        self.add_to_history(session_id, "model", content)

    def clear_history(self, session_id: str):
        """Clear history for a session"""
        if session_id in self.histories:
            del self.histories[session_id]
