"""Gemini Agent - LLM agent using Google's Generative AI with tool orchestration."""
import json
from typing import Any, Dict, List, Optional
from google import genai
from google.genai import types

from config import settings
from services.base import ToolRegistry, ToolResult
from services.customer_tools import CustomerTools
from services.rag_tools import RAGTools


class GeminiAgent:
    """
    Agent that uses Gemini LLM to process user queries and orchestrate tools.
    
    Follows MCP-style architecture:
    - Clear separation between the agent and tools
    - Tools are registered and discovered dynamically
    - Agent decides which tools to use based on user query
    """
    
    def __init__(self):
        """Initialize the Gemini agent."""
        # Configure Gemini API client
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        # Initialize tool registry
        self.tool_registry = ToolRegistry()
        
        # Register available tools
        self._register_tools()
        
        # System prompt for the agent
        self.system_prompt = """Tu es un assistant intelligent spécialisé dans la gestion de la relation client (CRM).
Tu aides les utilisateurs à gérer leurs clients, consulter des informations, ajouter des notes, et effectuer des recherches.

Tu as accès à plusieurs outils pour interagir avec la base de données clients et effectuer des recherches sémantiques.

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
- Créer, modifier ou supprimer des clients
- Gérer les notes clients
- Enregistrer et consulter les interactions (appels, emails, réunions)
- Effectuer des recherches sémantiques dans les notes clients
- Obtenir des statistiques sur les clients
"""
        
        # Conversation history for context
        self.conversation_history: List[types.Content] = []
    
    def _register_tools(self):
        """Register all available tools."""
        self.tool_registry.register(CustomerTools())
        self.tool_registry.register(RAGTools())
    
    def _get_gemini_tools(self) -> List[types.Tool]:
        """Convert registered tools to Gemini Tool format."""
        tool_definitions = self.tool_registry.get_all_tool_definitions()
        
        function_declarations = []
        for tool_def in tool_definitions:
            func_decl = types.FunctionDeclaration(
                name=tool_def["name"],
                description=tool_def["description"],
                parameters=tool_def["parameters"]
            )
            function_declarations.append(func_decl)
        
        return [types.Tool(function_declarations=function_declarations)]
    
    async def process_message(self, user_message: str, conversation_id: str = None) -> Dict[str, Any]:
        """
        Process a user message and return the agent's response.
        
        Args:
            user_message: The user's input message
            conversation_id: Optional conversation ID for context management
            
        Returns:
            Dictionary containing the response and any tool calls made
        """
        try:
            # Get Gemini tools
            tools = self._get_gemini_tools()
            
            # Build contents with history
            contents = list(self.conversation_history)
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)]
            ))
            
            # Send message to Gemini
            response = self.client.models.generate_content(
                model="models/gemini-2.5-flash",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self.system_prompt,
                    tools=tools,
                )
            )
            
            # Process response (handle function calls)
            result = await self._process_response(response, contents, tools)
            
            # Update conversation history
            self.conversation_history.append(types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)]
            ))
            self.conversation_history.append(types.Content(
                role="model",
                parts=[types.Part.from_text(text=result["response"])]
            ))
            
            # Keep history limited to avoid token limits
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return result
            
        except Exception as e:
            return {
                "response": f"Désolé, une erreur s'est produite: {str(e)}",
                "tool_calls": [],
                "error": str(e)
            }
    
    async def _process_response(self, response, contents: List[types.Content], tools: List[types.Tool]) -> Dict[str, Any]:
        """Process the Gemini response, handling function calls if needed."""
        tool_calls = []
        
        # Check if the response contains function calls
        max_iterations = 10  # Prevent infinite loops
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Check for function call in response
            function_call = None
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        function_call = part.function_call
                        break
            
            if not function_call:
                # No function call, break
                break
            
            # Execute the function
            function_name = function_call.name
            function_args = dict(function_call.args) if function_call.args else {}
            
            # Execute tool
            tool_result = await self.tool_registry.execute(function_name, **function_args)
            
            tool_calls.append({
                "function": function_name,
                "arguments": function_args,
                "result": tool_result.to_dict()
            })
            
            # Add function call and response to contents
            contents.append(types.Content(
                role="model",
                parts=[types.Part.from_function_call(
                    name=function_name,
                    args=function_args
                )]
            ))
            
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_function_response(
                    name=function_name,
                    response={"result": tool_result.to_dict()}
                )]
            ))
            
            # Send function result back to the model
            response = self.client.models.generate_content(
                model="models/gemini-2.5-flash",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self.system_prompt,
                    tools=tools,
                )
            )
        
        # Extract final text response
        final_response = ""
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'text') and part.text:
                    final_response += part.text
        
        return {
            "response": final_response,
            "tool_calls": tool_calls
        }
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools and their descriptions."""
        return self.tool_registry.get_all_tool_definitions()
