"""ADK-based Gemini Agent for customer management."""
from typing import Any, Dict, List
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from config import settings
from services.adk_tools import ALL_TOOLS


# System instruction for the CRM agent
SYSTEM_INSTRUCTION = """Tu es un assistant intelligent spécialisé dans la gestion de la relation client (CRM).
Tu aides les utilisateurs à gérer leurs clients, consulter des informations, ajouter des notes, et effectuer des recherches.

Tu as accès à plusieurs outils pour interagir avec la base de données clients.

Règles importantes:
1. Utilise les outils appropriés pour répondre aux questions des utilisateurs
2. Si tu as besoin d'informations sur un client, utilise les outils de recherche
3. Pour les modifications (création, mise à jour), confirme toujours les détails avant d'agir
4. Réponds toujours en français sauf si l'utilisateur écrit en anglais
5. Sois concis mais informatif dans tes réponses
6. Si une action échoue, explique clairement le problème à l'utilisateur

Capacités disponibles:
- Rechercher des clients par nom, email, entreprise ou statut
- Consulter les détails d'un client spécifique
- Créer, modifier des clients
- Gérer les notes clients
- Enregistrer et consulter les interactions (appels, emails, réunions)
- Obtenir des statistiques sur les clients
"""


class ADKAgent:
    """
    ADK-based agent for customer management.
    Uses Google ADK for simpler tool orchestration.
    """
    
    def __init__(self):
        """Initialize the ADK agent."""
        # Create the agent with tools
        self.agent = Agent(
            name="customer_crm_agent",
            model="gemini-2.5-flash",
            instruction=SYSTEM_INSTRUCTION,
            tools=ALL_TOOLS,
        )
        
        # Session service for conversation memory
        self.session_service = InMemorySessionService()
        
        # Create runner
        self.runner = Runner(
            agent=self.agent,
            app_name="customer_crm",
            session_service=self.session_service,
        )
        
        # Track active sessions
        self._sessions: Dict[str, str] = {}
    
    async def process_message(self, user_message: str, conversation_id: str = None) -> Dict[str, Any]:
        """
        Process a user message and return the agent's response.
        
        Args:
            user_message: The user's input message
            conversation_id: Optional conversation ID for session management
            
        Returns:
            Dictionary containing the response and any tool calls made
        """
        try:
            # Get or create session
            user_id = conversation_id or "default_user"
            session_id = self._sessions.get(user_id)
            
            if not session_id:
                session = await self.session_service.create_session(
                    app_name="customer_crm",
                    user_id=user_id,
                )
                session_id = session.id
                self._sessions[user_id] = session_id
            
            # Run the agent
            tool_calls = []
            final_response = ""
            
            async for event in self.runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=user_message)]
                ),
            ):
                # Collect tool calls
                if hasattr(event, 'function_calls') and event.function_calls:
                    for fc in event.function_calls:
                        tool_calls.append({
                            "function": fc.name,
                            "arguments": dict(fc.args) if fc.args else {},
                        })
                
                # Collect final response text
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts'):
                        for part in event.content.parts:
                            if hasattr(part, 'text') and part.text:
                                final_response += part.text
                
                # Check for is_final_response
                if hasattr(event, 'is_final_response') and event.is_final_response:
                    if hasattr(event, 'content') and event.content:
                        if hasattr(event.content, 'parts'):
                            for part in event.content.parts:
                                if hasattr(part, 'text') and part.text:
                                    if part.text not in final_response:
                                        final_response += part.text
            
            return {
                "response": final_response.strip() if final_response else "Je n'ai pas pu générer de réponse.",
                "tool_calls": tool_calls,
                "error": None
            }
            
        except Exception as e:
            return {
                "response": f"Désolé, une erreur s'est produite: {str(e)}",
                "tool_calls": [],
                "error": str(e)
            }
    
    def clear_history(self, conversation_id: str = None):
        """Clear conversation history for a user."""
        user_id = conversation_id or "default_user"
        if user_id in self._sessions:
            del self._sessions[user_id]
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools and their descriptions."""
        tools_info = []
        for tool_func in ALL_TOOLS:
            tools_info.append({
                "name": tool_func.__name__,
                "description": tool_func.__doc__.split('\n')[1].strip() if tool_func.__doc__ else "",
            })
        return tools_info


# Singleton instance
_agent_instance = None


def get_adk_agent() -> ADKAgent:
    """Get or create the ADK agent singleton."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = ADKAgent()
    return _agent_instance
