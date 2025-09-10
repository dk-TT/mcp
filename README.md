# MCPRadar
## TL;DR
MCPRadar is a framework for evaluating the ability and efficiency of MCPs with large models in code tasks, math tasks, and general purpose tasks.
## Repo Structure

    - MCPRadar
        - Coding/
        - GAIA/
        - MATH/
    - configs
        - mcp_config_code.json
        - mcp_config_gaia.json
        - mcp_config_math.json
    - README.md
    - evaluation_coding.sh
    - evaluation_gaia.sh
    - evaluation_math.sh
    - launch_mcps_as_sse.sh
## Setup
    conda create -n mcpradar python=3.11 -y
    conda activate mcpradar
    pip install -r requirements.txt
## Launch stdio MCP as SSE
For local MCP Server, write the config like:
``` 
{
    "mcp_pool": [
        {
            "name": "FireCrawl",
            "description": "A Model Context Protocol (MCP) server implementation that integrates with Firecrawl for web scraping capabilities.",
            "tools": [
                {
                    "tool_name": "firecrawl_search",
                    "tool_description": "Search the web and optionally extract content from search results.",
                    "inputs": [
                        {
                            "name": "query",
                            "type": "string",
                            "required": true,
                            "description": "your search query"
                        }
                    ]
                }
            ],
            "run_config": [
                {
                    "command": "npx -y firecrawl-mcp",
                    "args": "FIRECRAWL_API_KEY=xxx",
                    "port": 8005
                }
            ]
        }
    ]
}
```
Save this config file in the configs folder
## Launch SSE MCP
For SSE-supported MCP Server, write the config like:
```
{
    "mcp_pool": [
        {
            "name": "browser_use",
            "description": "AI-driven browser automation server implementing the Model Context Protocol (MCP) for natural language browser control and web research.",
            "tools": [
                {
                    "tool_name": "browser_use",
                    "tool_description": "Executes a browser automation task based on natural language instructions and waits for it to complete.",
                    "inputs": [
                        {
                            "name": "query",
                            "type": "string",
                            "required": true,
                            "description": "Your query"
                        }
                    ]
                }
            ],
            "url": "http://0.0.0.0:8001/sse"
        }
    ]
}
```
## Launch Evaluation

- Use `sh launch_mcps_as_sse.sh mcp_config_gaia.json` to turn on the server
- Open a new terminal
- Use `sh evaluation_gaia.sh mcp_config_gaia.json` to start the test
- After the test is complete, use `python get_metrics.py <path_to_results_json> --toollist_type <math|gaia|code>` to get evaluation metrics.

For example: `python get_metrics.py MCPRadar/GAIA/data/gaia_dev_part.jsonl --toollist_type gaia`

