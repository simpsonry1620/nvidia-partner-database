"""
MCP Tool Registry

Defines all available MCP tools with schemas, descriptions, and metadata for AI agents.
"""

from typing import Dict, Any
from app.models.enums import (
    PartnerType, PartnerTier, CustomerType, CompanySize, Industry
)


class MCPToolRegistry:
    """
    Registry of all available MCP tools
    
    Defines tool schemas, descriptions, and metadata for AI agents
    """
    
    def __init__(self):
        self.tools = self._initialize_tools()
    
    def _initialize_tools(self) -> Dict[str, Dict[str, Any]]:
        """Initialize all available tools with schemas"""
        return {
            # Partner Management Tools
            "get_partners": {
                "name": "get_partners",
                "description": "Retrieve NVIDIA partners with filtering and pagination options. Supports filtering by partner type, tier, industry, and competencies.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_type": {
                            "type": "string",
                            "enum": [pt.value for pt in PartnerType],
                            "description": "Filter by partner type (SP, OEM, ISV, etc.)"
                        },
                        "partner_tier": {
                            "type": "string", 
                            "enum": [pt.value for pt in PartnerTier],
                            "description": "Filter by partner tier (Elite, Preferred, Partner)"
                        },
                        "industry": {
                            "type": "string",
                            "description": "Filter by primary industry focus"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000,
                            "description": "Maximum number of partners to return"
                        },
                        "offset": {
                            "type": "integer",
                            "default": 0,
                            "minimum": 0,
                            "description": "Number of partners to skip for pagination"
                        }
                    },
                    "required": []
                }
            },
            
            "get_partner_by_id": {
                "name": "get_partner_by_id",
                "description": "Retrieve a specific NVIDIA partner by ID with complete details",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_id": {
                            "type": "integer",
                            "description": "Partner ID to retrieve"
                        }
                    },
                    "required": ["partner_id"]
                }
            },
            
            # Team of Four Tools
            "search_nvidia_employees": {
                "name": "search_nvidia_employees",
                "description": "Search NVIDIA employees by partial name (case-insensitive)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "active_only": {"type": "boolean", "default": True},
                        "limit": {"type": "integer", "default": 50, "minimum": 1, "maximum": 200}
                    },
                    "required": []
                }
            },
            "get_partner_team_of_four": {
                "name": "get_partner_team_of_four",
                "description": "Get the Team-of-Four roles for a partner (one per role)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_id": {"type": "integer"}
                    },
                    "required": ["partner_id"]
                }
            },
            "get_partners_by_employee": {
                "name": "get_partners_by_employee",
                "description": "List partners where an employee holds any specified team-of-four roles",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "employee_identifier": {"type": "string", "description": "Numeric id or name"},
                        "roles": {"type": "array", "items": {"type": "string"}, "description": "Team roles; defaults to all"},
                        "active_only": {"type": "boolean", "default": True}
                    },
                    "required": ["employee_identifier"]
                }
            },
            
            # Customer Management Tools
            "get_customers": {
                "name": "get_customers",
                "description": "Retrieve customers with industry classification, hierarchy filtering, and business metrics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "customer_type": {
                            "type": "string",
                            "enum": [ct.value for ct in CustomerType],
                            "description": "Filter by customer type"
                        },
                        "industry": {
                            "type": "string",
                            "enum": [i.value for i in Industry],
                            "description": "Filter by primary industry"
                        },
                        "hierarchy_level": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 3,
                            "description": "Filter by hierarchy depth (0=root, 1=child, etc.)"
                        },
                        "parent_customer_id": {
                            "type": "integer",
                            "description": "Filter by parent customer ID"
                        },
                        "company_size": {
                            "type": "string",
                            "enum": [cs.value for cs in CompanySize],
                            "description": "Filter by company size category"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000
                        },
                        "offset": {
                            "type": "integer",
                            "default": 0,
                            "minimum": 0
                        }
                    }
                }
            },
            
            "get_customer_by_id": {
                "name": "get_customer_by_id",
                "description": "Retrieve a specific customer by ID with complete details",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "integer",
                            "description": "Customer ID to retrieve"
                        }
                    },
                    "required": ["customer_id"]
                }
            },
            
            "get_customer_hierarchy": {
                "name": "get_customer_hierarchy",
                "description": "Retrieve complete customer hierarchy tree for a given customer",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "integer",
                            "description": "Customer ID to get hierarchy for"
                        },
                        "max_depth": {
                            "type": "integer",
                            "default": 3,
                            "minimum": 1,
                            "maximum": 5,
                            "description": "Maximum hierarchy depth to return"
                        },
                        "include_metrics": {
                            "type": "boolean",
                            "default": False,
                            "description": "Include business metrics for each customer"
                        }
                    },
                    "required": ["customer_id"]
                }
            },
            
            # Analytics and Reporting Tools
            "get_industry_analysis": {
                "name": "get_industry_analysis",
                "description": "Analyze partner and customer distribution across industries with metrics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "analysis_type": {
                            "type": "string",
                            "enum": ["partners", "customers", "both"],
                            "default": "both",
                            "description": "Type of analysis to perform"
                        },
                        "include_metrics": {
                            "type": "boolean",
                            "default": True,
                            "description": "Include revenue and growth metrics"
                        },
                        "hierarchy_level": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 3,
                            "description": "Industry hierarchy level for analysis"
                        }
                    }
                }
            },
            
            "get_partner_statistics": {
                "name": "get_partner_statistics",
                "description": "Get aggregate statistics about partners including counts by type, tier, and industry",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "group_by": {
                            "type": "string",
                            "enum": ["type", "tier", "industry", "all"],
                            "default": "all",
                            "description": "How to group the statistics"
                        }
                    }
                }
            },
            
            "get_customer_statistics": {
                "name": "get_customer_statistics",
                "description": "Get aggregate statistics about customers including counts by type, industry, and size",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "group_by": {
                            "type": "string",
                            "enum": ["type", "industry", "size", "all"],
                            "default": "all",
                            "description": "How to group the statistics"
                        }
                    }
                }
            },
            
            # Account Manager Tools
            "get_account_managers": {
                "name": "get_account_managers",
                "description": "Retrieve account managers with their assigned partners and customers",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "role": {
                            "type": "string",
                            "description": "Filter by account manager role"
                        },
                        "include_assignments": {
                            "type": "boolean",
                            "default": False,
                            "description": "Include partner and customer assignments"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000
                        }
                    }
                }
            },
            
            # GenAI Scorecard Tools
            "get_genai_scorecards": {
                "name": "get_genai_scorecards",
                "description": "Retrieve GenAI scorecards for partners with AI readiness and potential metrics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_id": {
                            "type": "integer",
                            "description": "Filter by specific partner ID"
                        },
                        "min_total_score": {
                            "type": "integer",
                            "minimum": 0,
                            "description": "Minimum total score threshold"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000
                        }
                    }
                }
            },
            
            # Event Tracking Tools
            "get_events": {
                "name": "get_events",
                "description": "Retrieve events with attendance and participation information",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Filter by event name (case-insensitive partial match)"
                        },
                        "event_type": {
                            "type": "string",
                            "description": "Filter by event type (Conference, Workshop, etc.)"
                        },
                        "start_date": {
                            "type": "string",
                            "format": "date",
                            "description": "Filter events starting from this date (YYYY-MM-DD)"
                        },
                        "end_date": {
                            "type": "string",
                            "format": "date",
                            "description": "Filter events ending before this date (YYYY-MM-DD)"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000
                        }
                    }
                }
            },
            
            "get_event_attendance": {
                "name": "get_event_attendance",
                "description": "Get attendance records for events including partner and customer participation",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "event_id": {
                            "type": "integer",
                            "description": "Filter by specific event ID"
                        },
                        "partner_id": {
                            "type": "integer",
                            "description": "Filter by specific partner ID"
                        },
                        "customer_id": {
                            "type": "integer",
                            "description": "Filter by specific customer ID"
                        },
                        "company_name": {
                            "type": "string",
                            "description": "Filter by company name (searches both company_name field and linked partner/customer names, case-insensitive partial match)"
                        },
                        "participation_type": {
                            "type": "string",
                            "description": "Filter by participation type (Attendee, Sponsor, etc.)"
                        }
                    }
                }
            }
        }
    
    def get_tools(self) -> Dict[str, Dict[str, Any]]:
        """Get all registered tools"""
        return self.tools
    
    def get_tool(self, tool_name: str) -> Dict[str, Any]:
        """Get specific tool definition"""
        return self.tools.get(tool_name, {})
    
    def add_tool(self, tool_name: str, tool_def: Dict[str, Any]):
        """Add a new tool to the registry"""
        self.tools[tool_name] = tool_def
    
    def list_tool_names(self) -> list:
        """Get list of all tool names"""
        return list(self.tools.keys())

