"""
MCP Response Formatting and Error Handling Utilities

Provides standardized response formatting and error handling for MCP tool calls.
"""

from typing import Dict, Any, List
from datetime import datetime
import json


class MCPResponseFormatter:
    """
    Format responses for MCP compatibility
    
    Converts internal data structures to MCP-standard formats
    """
    
    def format_partners_response(self, partners_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format partners response for MCP"""
        return {
            "success": True,
            "data": {
                "partners": partners_data,
                "count": len(partners_data),
                "timestamp": datetime.utcnow().isoformat()
            },
            "metadata": {
                "source": "nvidia_partner_database",
                "version": "1.0.0"
            }
        }
    
    def format_customers_response(self, customers_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format customers response for MCP"""
        return {
            "success": True,
            "data": {
                "customers": customers_data,
                "count": len(customers_data),
                "timestamp": datetime.utcnow().isoformat()
            },
            "metadata": {
                "source": "nvidia_partner_database",
                "version": "1.0.0"
            }
        }
    
    def format_creation_response(self, created_entity: Dict[str, Any], entity_type: str) -> Dict[str, Any]:
        """Format entity creation response"""
        return {
            "success": True,
            "data": {
                "entity": created_entity,
                "entity_type": entity_type,
                "created_at": datetime.utcnow().isoformat()
            },
            "message": f"{entity_type.title()} created successfully"
        }
    
    def format_analysis_response(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format analysis response"""
        return {
            "success": True,
            "data": analysis_data,
            "timestamp": datetime.utcnow().isoformat(),
            "analysis_type": "industry_distribution"
        }
    
    def format_competency_analysis(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format competency analysis response"""
        return {
            "success": True,
            "data": analysis_data,
            "timestamp": datetime.utcnow().isoformat(),
            "analysis_type": "competency_levels"
        }
    
    def format_similarity_response(self, similar_partners: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format similarity search response"""
        return {
            "success": True,
            "data": {
                "similar_partners": similar_partners,
                "count": len(similar_partners),
                "search_method": "vector_similarity"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def format_hierarchy_response(self, hierarchy_tree: Dict[str, Any]) -> Dict[str, Any]:
        """Format customer hierarchy response"""
        return {
            "success": True,
            "data": hierarchy_tree,
            "timestamp": datetime.utcnow().isoformat(),
            "structure_type": "hierarchical_tree"
        }


class MCPErrorHandler:
    """Handle and format errors for MCP responses"""
    
    def handle_error(self, tool_name: str, error_message: str) -> Dict[str, Any]:
        """Format error response for MCP"""
        return {
            "success": False,
            "error": {
                "tool": tool_name,
                "message": error_message,
                "timestamp": datetime.utcnow().isoformat(),
                "error_type": "execution_error"
            }
        }
    
    def handle_validation_error(self, tool_name: str, field_errors: List[str]) -> Dict[str, Any]:
        """Format validation error response"""
        return {
            "success": False,
            "error": {
                "tool": tool_name,
                "message": "Validation failed",
                "field_errors": field_errors,
                "timestamp": datetime.utcnow().isoformat(),
                "error_type": "validation_error"
            }
        }
    
    def handle_auth_error(self, tool_name: str, reason: str) -> Dict[str, Any]:
        """Format authentication error response"""
        return {
            "success": False,
            "error": {
                "tool": tool_name,
                "message": "Authentication failed",
                "reason": reason,
                "timestamp": datetime.utcnow().isoformat(),
                "error_type": "authentication_error"
            }
        }

