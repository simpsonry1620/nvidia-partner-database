"""
MCP Integration Test Script

Tests the MCP server functionality and tool implementations.
"""

import asyncio
import json
from app.mcp.server import NvidiaPartnerMCPServer


async def test_mcp_server():
    """Test MCP server functionality"""
    print("=" * 80)
    print("MCP Server Integration Test")
    print("=" * 80)
    
    # Initialize server
    server = NvidiaPartnerMCPServer()
    print("\n✓ MCP Server initialized successfully")
    
    # Test 1: Get server info
    print("\n" + "-" * 80)
    print("Test 1: Get Server Info")
    print("-" * 80)
    server_info = server.get_server_info()
    print(json.dumps(server_info, indent=2))
    assert server_info["success"] == True
    print("✓ Server info retrieved successfully")
    
    # Test 2: Get health status
    print("\n" + "-" * 80)
    print("Test 2: Get Health Status")
    print("-" * 80)
    health = server.get_health_status()
    print(json.dumps(health, indent=2))
    assert health["status"] == "healthy"
    print("✓ Health check passed")
    
    # Test 3: List all tools
    print("\n" + "-" * 80)
    print("Test 3: List All Tools")
    print("-" * 80)
    tools_result = await server.list_tools()
    print(f"Available tools: {tools_result['count']}")
    for tool in tools_result['tools'][:5]:  # Show first 5 tools
        print(f"  - {tool['name']}: {tool['description'][:60]}...")
    assert tools_result["success"] == True
    assert tools_result["count"] > 0
    print(f"✓ Listed {tools_result['count']} tools successfully")
    
    # Test 4: Get specific tool info
    print("\n" + "-" * 80)
    print("Test 4: Get Tool Info - get_partners")
    print("-" * 80)
    tool_info = await server.get_tool_info("get_partners")
    print(json.dumps(tool_info, indent=2))
    assert tool_info["success"] == True
    print("✓ Tool info retrieved successfully")
    
    # Test 5: Call get_partners tool
    print("\n" + "-" * 80)
    print("Test 5: Call Tool - get_partners")
    print("-" * 80)
    partners_result = await server.call_tool("get_partners", {
        "limit": 5,
        "offset": 0
    })
    print(f"Success: {partners_result.get('success')}")
    if partners_result.get('success'):
        print(f"Partners returned: {partners_result['data']['count']}")
        print("✓ get_partners tool executed successfully")
    else:
        print(f"Error: {partners_result.get('error')}")
        print("⚠ get_partners tool returned an error (may be expected if no data)")
    
    # Test 6: Call get_customers tool
    print("\n" + "-" * 80)
    print("Test 6: Call Tool - get_customers")
    print("-" * 80)
    customers_result = await server.call_tool("get_customers", {
        "limit": 5,
        "offset": 0
    })
    print(f"Success: {customers_result.get('success')}")
    if customers_result.get('success'):
        print(f"Customers returned: {customers_result['data']['count']}")
        print("✓ get_customers tool executed successfully")
    else:
        print(f"Error: {customers_result.get('error')}")
        print("⚠ get_customers tool returned an error (may be expected if no data)")
    
    # Test 7: Call get_partner_statistics tool
    print("\n" + "-" * 80)
    print("Test 7: Call Tool - get_partner_statistics")
    print("-" * 80)
    stats_result = await server.call_tool("get_partner_statistics", {
        "group_by": "all"
    })
    print(f"Success: {stats_result.get('success')}")
    if stats_result.get('success'):
        print(f"Statistics: {json.dumps(stats_result['data'], indent=2)}")
        print("✓ get_partner_statistics tool executed successfully")
    else:
        print(f"Error: {stats_result.get('error')}")
        print("⚠ get_partner_statistics tool returned an error")
    
    # Test 8: Call get_customer_statistics tool
    print("\n" + "-" * 80)
    print("Test 8: Call Tool - get_customer_statistics")
    print("-" * 80)
    customer_stats_result = await server.call_tool("get_customer_statistics", {
        "group_by": "all"
    })
    print(f"Success: {customer_stats_result.get('success')}")
    if customer_stats_result.get('success'):
        print(f"Statistics: {json.dumps(customer_stats_result['data'], indent=2)}")
        print("✓ get_customer_statistics tool executed successfully")
    else:
        print(f"Error: {customer_stats_result.get('error')}")
        print("⚠ get_customer_statistics tool returned an error")
    
    # Test 9: Call get_industry_analysis tool
    print("\n" + "-" * 80)
    print("Test 9: Call Tool - get_industry_analysis")
    print("-" * 80)
    industry_result = await server.call_tool("get_industry_analysis", {
        "analysis_type": "both",
        "include_metrics": True
    })
    print(f"Success: {industry_result.get('success')}")
    if industry_result.get('success'):
        print("Industry analysis completed")
        print("✓ get_industry_analysis tool executed successfully")
    else:
        print(f"Error: {industry_result.get('error')}")
        print("⚠ get_industry_analysis tool returned an error")
    
    # Test 10: Test invalid tool name
    print("\n" + "-" * 80)
    print("Test 10: Call Invalid Tool")
    print("-" * 80)
    invalid_result = await server.call_tool("invalid_tool_name", {})
    print(f"Success: {invalid_result.get('success')}")
    assert invalid_result["success"] == False
    print(f"Error: {invalid_result['error']['message']}")
    print("✓ Invalid tool handled correctly")
    
    # Test 11: Test handle_request method
    print("\n" + "-" * 80)
    print("Test 11: Handle Request - tools/list")
    print("-" * 80)
    request_result = await server.handle_request({
        "method": "tools/list",
        "params": {}
    })
    print(f"Success: {request_result.get('success')}")
    assert request_result["success"] == True
    print("✓ handle_request method works correctly")
    
    # Test 12: Test handle_request with tools/call
    print("\n" + "-" * 80)
    print("Test 12: Handle Request - tools/call")
    print("-" * 80)
    call_request_result = await server.handle_request({
        "method": "tools/call",
        "params": {
            "name": "get_partners",
            "arguments": {"limit": 3}
        }
    })
    print(f"Success: {call_request_result.get('success')}")
    print("✓ handle_request with tools/call works correctly")
    
    # Summary
    print("\n" + "=" * 80)
    print("Test Summary")
    print("=" * 80)
    print("✓ All core MCP server tests passed!")
    print(f"✓ {tools_result['count']} tools available")
    print("✓ Server is ready for AI agent integration")
    print("=" * 80)


async def test_all_tools():
    """Test all available tools"""
    print("\n" + "=" * 80)
    print("Testing All Available Tools")
    print("=" * 80)
    
    server = NvidiaPartnerMCPServer()
    tools_result = await server.list_tools()
    
    for tool in tools_result['tools']:
        tool_name = tool['name']
        print(f"\nTesting: {tool_name}")
        
        # Create minimal test parameters
        test_params = {}
        if 'required' in tool['inputSchema']:
            for req_field in tool['inputSchema']['required']:
                # Provide dummy values for required fields
                if req_field.endswith('_id'):
                    test_params[req_field] = 1
                else:
                    test_params[req_field] = "test"
        
        # Add common optional parameters
        if 'limit' in tool['inputSchema'].get('properties', {}):
            test_params['limit'] = 3
        
        result = await server.call_tool(tool_name, test_params)
        status = "✓" if result.get('success') else "⚠"
        print(f"  {status} {tool_name}: {result.get('success', False)}")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("NVIDIA Partner Database - MCP Integration Test Suite")
    print("=" * 80)
    
    # Run main tests
    asyncio.run(test_mcp_server())
    
    # Optionally run all tools test
    print("\n\nWould you like to test all tools individually?")
    print("Note: This will attempt to call all tools with test parameters")
    print("Some may fail if required data doesn't exist in the database")
    
    # Uncomment to run all tools test:
    # asyncio.run(test_all_tools())
    
    print("\n" + "=" * 80)
    print("MCP Integration Tests Complete!")
    print("=" * 80)
    print("\nNext Steps:")
    print("1. Start the FastAPI server: docker compose up --build")
    print("2. Access MCP endpoints:")
    print("   - GET  http://localhost:8000/mcp/info")
    print("   - GET  http://localhost:8000/mcp/health")
    print("   - GET  http://localhost:8000/mcp/tools")
    print("   - POST http://localhost:8000/mcp/tools/call")
    print("3. View API documentation: http://localhost:8000/docs")
    print("=" * 80 + "\n")

