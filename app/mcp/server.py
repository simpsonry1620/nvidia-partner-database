"""
MCP Server Implementation

Provides standardized tool calling interface for AI agents to interact with
partner and customer data.
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from .tools import MCPToolRegistry
from .implementations import MCPToolImplementations
from .auth import MCPAuthManager


class NvidiaPartnerMCPServer:
    """
    MCP Server for NVIDIA Partner Database
    
    Provides standardized tool calling interface for AI agents
    to interact with partner and customer data.
    
    This is a simplified implementation that provides HTTP endpoints
    for MCP tool calls. For full MCP protocol support with stdio,
    additional dependencies and implementation would be needed.
    """
    
    def __init__(self):
        self.tool_registry = MCPToolRegistry()
        self.tool_implementations = MCPToolImplementations()
        self.auth_manager = MCPAuthManager()
        self.server_info = {
            "name": "nvidia-partner-db",
            "version": "1.0.0",
            "description": "MCP Server for NVIDIA Partner Database"
        }
    
    async def list_tools(self) -> Dict[str, Any]:
        """List available tools for AI agents"""
        try:
            tools = []
            for tool_id, tool_def in self.tool_registry.get_tools().items():
                tool = {
                    "name": tool_def["name"],
                    "description": tool_def["description"],
                    "inputSchema": tool_def["inputSchema"]
                }
                tools.append(tool)
            
            return {
                "success": True,
                "tools": tools,
                "count": len(tools)
            }
        except Exception as e:
            print(f"Error listing tools: {e}")
            return {
                "success": False,
                "error": str(e),
                "tools": []
            }
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any], 
                       request_context: Optional[Any] = None) -> Dict[str, Any]:
        """Execute a tool call from AI agent"""
        try:
            # Authenticate the request
            if request_context and not self.auth_manager.authenticate_request(request_context):
                return {
                    "success": False,
                    "error": {
                        "type": "authentication_error",
                        "message": "Authentication failed"
                    }
                }
            
            # Validate tool exists
            if not hasattr(self.tool_implementations, tool_name):
                return {
                    "success": False,
                    "error": {
                        "type": "tool_not_found",
                        "message": f"Tool '{tool_name}' not found",
                        "available_tools": self.tool_registry.list_tool_names()
                    }
                }
            
            # Execute tool
            method = getattr(self.tool_implementations, tool_name)
            result = await method(arguments)
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": {
                    "type": "execution_error",
                    "message": f"Tool execution error: {str(e)}",
                    "tool": tool_name
                }
            }
    
    async def get_tool_info(self, tool_name: str) -> Dict[str, Any]:
        """Get detailed information about a specific tool"""
        try:
            tool_def = self.tool_registry.get_tool(tool_name)
            if not tool_def:
                return {
                    "success": False,
                    "error": f"Tool '{tool_name}' not found"
                }
            
            return {
                "success": True,
                "tool": tool_def
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle generic MCP request
        
        Request format:
        {
            "method": "tools/list" | "tools/call" | "tools/info",
            "params": {...}
        }
        """
        try:
            method = request.get("method")
            params = request.get("params", {})
            
            if method == "tools/list":
                return await self.list_tools()
            
            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                return await self.call_tool(tool_name, arguments)
            
            elif method == "tools/info":
                tool_name = params.get("name")
                return await self.get_tool_info(tool_name)
            
            else:
                return {
                    "success": False,
                    "error": {
                        "type": "invalid_method",
                        "message": f"Unknown method: {method}",
                        "supported_methods": ["tools/list", "tools/call", "tools/info"]
                    }
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": {
                    "type": "request_error",
                    "message": str(e)
                }
            }
    
    def get_server_info(self) -> Dict[str, Any]:
        """Get server information"""
        return {
            "success": True,
            "server": self.server_info,
            "tools_available": len(self.tool_registry.get_tools()),
            "capabilities": [
                "tool_calling",
                "tool_listing",
                "tool_info",
                "partner_management",
                "customer_management",
                "analytics",
                "event_tracking"
            ]
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get server health status"""
        return {
            "status": "healthy",
            "service": "nvidia-partner-mcp",
            "version": self.server_info["version"],
            "tools_available": len(self.tool_registry.get_tools()),
            "ready": True
        }

