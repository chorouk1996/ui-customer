"""Base tool interface for MCP-style tool architecture."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import json


class ToolStatus(Enum):
    """Status of a tool execution."""
    SUCCESS = "success"
    ERROR = "error"
    PENDING = "pending"


@dataclass
class ToolResult:
    """Result from a tool execution."""
    status: ToolStatus
    data: Any = None
    message: Optional[str] = None
    
    @property
    def success(self) -> bool:
        """Check if the tool execution was successful."""
        return self.status == ToolStatus.SUCCESS
    
    def to_dict(self) -> Dict:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "status": self.status.value,
            "data": self.data,
            "message": self.message
        }
    
    def to_json(self) -> str:
        """Convert result to JSON string."""
        return json.dumps(self.to_dict(), default=str)


@dataclass
class ToolDefinition:
    """Definition of a tool for the LLM."""
    name: str
    description: str
    parameters: Dict[str, Any]
    required_params: List[str] = field(default_factory=list)
    
    def to_function_declaration(self) -> Dict:
        """Convert to Gemini function declaration format."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": self.parameters,
                "required": self.required_params
            }
        }


class BaseTool(ABC):
    """Base class for all tools in the MCP-style architecture."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description."""
        pass
    
    @abstractmethod
    def get_tools(self) -> List[ToolDefinition]:
        """Get all tool definitions provided by this service."""
        pass
    
    @abstractmethod
    async def execute(self, function_name: str, **kwargs) -> ToolResult:
        """Execute a tool function."""
        pass


class ToolRegistry:
    """Registry for managing all available tools."""
    
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        self._function_map: Dict[str, BaseTool] = {}
    
    def register(self, tool: BaseTool) -> None:
        """Register a tool service."""
        self._tools[tool.name] = tool
        # Map each function to its parent tool
        for tool_def in tool.get_tools():
            self._function_map[tool_def.name] = tool
    
    def get_all_tool_definitions(self) -> List[Dict]:
        """Get all tool definitions for the LLM."""
        definitions = []
        for tool in self._tools.values():
            for tool_def in tool.get_tools():
                definitions.append(tool_def.to_function_declaration())
        return definitions
    
    async def execute(self, function_name: str, **kwargs) -> ToolResult:
        """Execute a function by name."""
        if function_name not in self._function_map:
            return ToolResult(
                status=ToolStatus.ERROR,
                message=f"Unknown function: {function_name}"
            )
        
        tool = self._function_map[function_name]
        return await tool.execute(function_name, **kwargs)
    
    def get_tools_description(self) -> str:
        """Get a human-readable description of all tools."""
        descriptions = []
        for tool in self._tools.values():
            descriptions.append(f"## {tool.name}\n{tool.description}\n")
            for tool_def in tool.get_tools():
                descriptions.append(f"  - {tool_def.name}: {tool_def.description}")
        return "\n".join(descriptions)
