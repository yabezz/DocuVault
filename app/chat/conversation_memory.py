from collections import deque


class ConversationMemory:

    def __init__(self):
        self.sessions = {}

    def create_session(self, session_id: str):

        if session_id not in self.sessions:
            self.sessions[session_id] = deque(maxlen=10)

    def add(
        self,
        session_id: str,
        role: str,
        content: str,
    ):

        self.create_session(session_id)

        self.sessions[session_id].append(
            {
                "role": role,
                "content": content,
            }
        )

    def get_history(
        self,
        session_id: str,
    ):

        self.create_session(session_id)

        return list(self.sessions[session_id])

    def clear(
        self,
        session_id: str,
    ):

        self.create_session(session_id)

        self.sessions[session_id].clear()

    def get_sessions(self):

        return list(self.sessions.keys())


memory = ConversationMemory()