"""
TrendRadar MCP Server - FastMCP 2.0 Implementation

Provides a production-grade MCP tool server using FastMCP 2.0.
Supports both stdio and HTTP transport modes.
"""

import json
from typing import List, Optional, Dict

from fastmcp import FastMCP

from .tools.data_query import DataQueryTools
from .tools.analytics import AnalyticsTools
from .tools.search_tools import SearchTools
from .tools.config_mgmt import ConfigManagementTools
from .tools.system import SystemManagementTools


# Create FastMCP 2.0 app
mcp = FastMCP('trendradar-news')

# Global tool instances (initialized on first request)
_tools_instances = {}


def _get_tools(project_root: Optional[str] = None):
    """Get or create tool instances (singleton pattern)."""
    if not _tools_instances:
        _tools_instances['data'] = DataQueryTools(project_root)
        _tools_instances['analytics'] = AnalyticsTools(project_root)
        _tools_instances['search'] = SearchTools(project_root)
        _tools_instances['config'] = ConfigManagementTools(project_root)
        _tools_instances['system'] = SystemManagementTools(project_root)
    return _tools_instances


# ==================== Data Query Tools ====================

@mcp.tool
async def get_latest_news(
    platforms: Optional[List[str]] = None,
    limit: int = 50,
    include_url: bool = False
) -> str:
    """
    Get the latest batch of crawled news data to quickly understand current trending topics.

    Args:
        platforms: List of platform IDs, e.g., ['zhihu', 'weibo', 'douyin'].
                   - If not specified, all platforms configured in config.yaml will be used.
                   - Supported platforms are from the platforms configuration in config/config.yaml.
                   - Each platform has a corresponding name field (e.g., "Zhihu", "Weibo") for AI recognition.
        limit: Limit on the number of items to return, default 50, max 1000.
               Note: The actual number of returned items may be less than the requested value, depending on the total number of available news items.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        A JSON-formatted list of news.

    **Important: Data Display Recommendation**
    This tool will return the complete list of news (usually 50 items) to you. But please note:
    - **Tool Return**: Complete 50 data items ✅
    - **Recommended Display**: Show the user all the data, unless the user explicitly asks for a summary.
    - **User Expectation**: The user may need the complete data, so summarize with caution.

    **When to Summarize**:
    - The user explicitly says "summarize for me" or "give me the highlights."
    - When the data volume exceeds 100 items, you can show a part and ask if they want to see the rest.

    **Note**: If the user asks "why only a part is displayed," it means they need the complete data.
    """
    tools = _get_tools()
    result = tools['data'].get_latest_news(platforms=platforms, limit=limit, include_url=include_url)
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def get_trending_topics(
    top_n: int = 10,
    mode: str = 'current'
) -> str:
    """
    Get frequency statistics for personally followed words (based on config/frequency_words.txt).

    Note: This tool does not automatically extract trending topics from the news, but rather counts
    the frequency of appearance of the user-defined words in config/frequency_words.txt.
    You can customize this list of followed words.

    Args:
        top_n: Return the top N followed words, default 10.
        mode: Mode selection.
            - daily: Statistics for cumulative data of the day.
            - current: Statistics for the latest batch of data (default).

    Returns:
        A JSON-formatted list of frequency statistics for followed words.
    """
    tools = _get_tools()
    result = tools['data'].get_trending_topics(top_n=top_n, mode=mode)
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def get_news_by_date(
    date_query: Optional[str] = None,
    platforms: Optional[List[str]] = None,
    limit: int = 50,
    include_url: bool = False
) -> str:
    """
    Get news data for a specific date, for historical data analysis and comparison.

    Args:
        date_query: Date query, optional formats:
            - Natural language: "today", "yesterday", "the day before yesterday", "3 days ago".
            - Standard date: "2024-01-15", "2024/01/15".
            - Default value: "today" (to save tokens).
        platforms: List of platform IDs, e.g., ['zhihu', 'weibo', 'douyin'].
                   - If not specified, all platforms configured in config.yaml will be used.
                   - Supported platforms are from the platforms configuration in config/config.yaml.
                   - Each platform has a corresponding name field (e.g., "Zhihu", "Weibo") for AI recognition.
        limit: Limit on the number of items to return, default 50, max 1000.
               Note: The actual number of returned items may be less than the requested value, depending on the total number of news items for the specified date.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        A JSON-formatted list of news, including title, platform, rank, etc.

    **Important: Data Display Recommendation**
    This tool will return the complete list of news (usually 50 items) to you. But please note:
    - **Tool Return**: Complete 50 data items ✅
    - **Recommended Display**: Show the user all the data, unless the user explicitly asks for a summary.
    - **User Expectation**: The user may need the complete data, so summarize with caution.

    **When to Summarize**:
    - The user explicitly says "summarize for me" or "give me the highlights."
    - When the data volume exceeds 100 items, you can show a part and ask if they want to see the rest.

    **Note**: If the user asks "why only a part is displayed," it means they need the complete data.
    """
    tools = _get_tools()
    result = tools['data'].get_news_by_date(
        date_query=date_query,
        platforms=platforms,
        limit=limit,
        include_url=include_url
    )
    return json.dumps(result, ensure_ascii=False, indent=2)



# ==================== Advanced Data Analysis Tools ====================

@mcp.tool
async def analyze_topic_trend(
    topic: str,
    analysis_type: str = "trend",
    date_range: Optional[Dict[str, str]] = None,
    granularity: str = "day",
    threshold: float = 3.0,
    time_window: int = 24,
    lookahead_hours: int = 6,
    confidence_threshold: float = 0.7
) -> str:
    """
    Unified topic trend analysis tool - integrates multiple trend analysis modes.

    Args:
        topic: Topic keyword (required).
        analysis_type: Type of analysis, options:
            - "trend": Popularity trend analysis (tracks the popularity change of a topic).
            - "lifecycle": Lifecycle analysis (from appearance to disappearance).
            - "viral": Abnormal popularity detection (identifies suddenly viral topics).
            - "predict": Topic prediction (predicts future potential hot topics).
        date_range: Date range (for trend and lifecycle modes), optional.
                    - **Format**: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"} (must be standard date format).
                    - **Note**: The AI must automatically calculate and fill in the specific date based on the current date, and cannot use natural language like "today".
                    - **Calculation Example**:
                      - User says "last 7 days" → AI calculates: {"start": "2025-11-11", "end": "2025-11-17"} (assuming today is 11-17).
                      - User says "last week" → AI calculates: {"start": "2025-11-11", "end": "2025-11-17"} (from last Monday to last Sunday).
                      - User says "this month" → AI calculates: {"start": "2025-11-01", "end": "2025-11-17"} (from November 1st to today).
                    - **Default**: Analyzes the last 7 days if not specified.
        granularity: Time granularity (for trend mode), default "day" (only "day" is supported as underlying data is aggregated daily).
        threshold: Threshold for sudden increase in popularity (for viral mode), default 3.0.
        time_window: Detection time window in hours (for viral mode), default 24.
        lookahead_hours: Number of hours to predict into the future (for predict mode), default 6.
        confidence_threshold: Confidence threshold (for predict mode), default 0.7.

    Returns:
        JSON-formatted trend analysis results.

    **AI Usage Note:**
    When the user uses relative time expressions (e.g., "last 7 days," "past week," "last month"),
    the AI must calculate the specific YYYY-MM-DD format date based on the current date (obtained from the <env>).

    **Important**: `date_range` does not accept natural language like "today" or "yesterday," it must be in YYYY-MM-DD format!

    Examples (assuming today is 2025-11-17):
        - User: "Analyze the trend of AI in the last 7 days"
          → analyze_topic_trend(topic="AI", analysis_type="trend", date_range={"start": "2025-11-11", "end": "2025-11-17"})
        - User: "Check the popularity of Tesla this month"
          → analyze_topic_trend(topic="Tesla", analysis_type="lifecycle", date_range={"start": "2025-11-01", "end": "2025-11-17"})
        - analyze_topic_trend(topic="Bitcoin", analysis_type="viral", threshold=3.0)
        - analyze_topic_trend(topic="ChatGPT", analysis_type="predict", lookahead_hours=6)
    """
    tools = _get_tools()
    result = tools['analytics'].analyze_topic_trend_unified(
        topic=topic,
        analysis_type=analysis_type,
        date_range=date_range,
        granularity=granularity,
        threshold=threshold,
        time_window=time_window,
        lookahead_hours=lookahead_hours,
        confidence_threshold=confidence_threshold
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def analyze_data_insights(
    insight_type: str = "platform_compare",
    topic: Optional[str] = None,
    date_range: Optional[Dict[str, str]] = None,
    min_frequency: int = 3,
    top_n: int = 20
) -> str:
    """
    Unified data insight analysis tool - integrates multiple data analysis modes.

    Args:
        insight_type: Type of insight, options:
            - "platform_compare": Platform comparison analysis (compares attention to a topic across different platforms).
            - "platform_activity": Platform activity statistics (analyzes publishing frequency and active times of each platform).
            - "keyword_cooccur": Keyword co-occurrence analysis (analyzes patterns of keywords appearing together).
        topic: Topic keyword (optional, applicable for platform_compare mode).
        date_range: **[Object type]** Date range (optional).
                    - **Format**: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}.
                    - **Example**: {"start": "2025-01-01", "end": "2025-01-07"}.
                    - **Important**: Must be an object, cannot be an integer.
        min_frequency: Minimum co-occurrence frequency (for keyword_cooccur mode), default 3.
        top_n: Return top N results (for keyword_cooccur mode), default 20.

    Returns:
        JSON-formatted data insight analysis results.

    Examples:
        - analyze_data_insights(insight_type="platform_compare", topic="AI")
        - analyze_data_insights(insight_type="platform_activity", date_range={"start": "2025-01-01", "end": "2025-01-07"})
        - analyze_data_insights(insight_type="keyword_cooccur", min_frequency=5, top_n=15)
    """
    tools = _get_tools()
    result = tools['analytics'].analyze_data_insights_unified(
        insight_type=insight_type,
        topic=topic,
        date_range=date_range,
        min_frequency=min_frequency,
        top_n=top_n
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def analyze_sentiment(
    topic: Optional[str] = None,
    platforms: Optional[List[str]] = None,
    date_range: Optional[Dict[str, str]] = None,
    limit: int = 50,
    sort_by_weight: bool = True,
    include_url: bool = False
) -> str:
    """
    Analyze the sentiment and popularity trend of news.

    Args:
        topic: Topic keyword (optional).
        platforms: List of platform IDs, e.g., ['zhihu', 'weibo', 'douyin'].
                   - If not specified, all platforms configured in config.yaml will be used.
                   - Supported platforms are from the platforms configuration in config/config.yaml.
                   - Each platform has a corresponding name field (e.g., "Zhihu", "Weibo") for AI recognition.
        date_range: **[Object type]** Date range (optional).
                    - **Format**: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}.
                    - **Example**: {"start": "2025-01-01", "end": "2025-01-07"}.
                    - **Important**: Must be an object, cannot be an integer.
        limit: Number of news items to return, default 50, max 100.
               Note: This tool deduplicates news titles (the same title on different platforms is kept only once),
               so the actual number of returned items may be less than the requested limit.
        sort_by_weight: Whether to sort by popularity weight, default True.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        JSON-formatted analysis results, including sentiment distribution, popularity trend, and related news.

    **Important: Data Display Strategy**
    - This tool returns the complete analysis results and news list.
    - **Default Display**: Show the complete analysis results (including all news).
    - Only filter when the user explicitly asks to "summarize" or "show highlights."
    """
    tools = _get_tools()
    result = tools['analytics'].analyze_sentiment(
        topic=topic,
        platforms=platforms,
        date_range=date_range,
        limit=limit,
        sort_by_weight=sort_by_weight,
        include_url=include_url
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def find_similar_news(
    reference_title: str,
    threshold: float = 0.6,
    limit: int = 50,
    include_url: bool = False
) -> str:
    """
    Find other news articles similar to a given news title.

    Args:
        reference_title: The news title (full or partial).
        threshold: Similarity threshold, between 0 and 1, default 0.6.
                   Note: A higher threshold means stricter matching and fewer results.
        limit: Limit on the number of items to return, default 50, max 100.
               Note: The actual number of returned items depends on the similarity matching results and may be less than the requested value.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        A JSON-formatted list of similar news articles, including similarity scores.

    **Important: Data Display Strategy**
    - This tool returns the complete list of similar news.
    - **Default Display**: Show all returned news (including similarity scores).
    - Only filter when the user explicitly asks to "summarize" or "show highlights."
    """
    tools = _get_tools()
    result = tools['analytics'].find_similar_news(
        reference_title=reference_title,
        threshold=threshold,
        limit=limit,
        include_url=include_url
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def generate_summary_report(
    report_type: str = "daily",
    date_range: Optional[Dict[str, str]] = None
) -> str:
    """
    Daily/Weekly Summary Generator - automatically generates a summary report of trending topics.

    Args:
        report_type: Type of report (daily/weekly).
        date_range: **[Object type]** Custom date range (optional).
                    - **Format**: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}.
                    - **Example**: {"start": "2025-01-01", "end": "2025-01-07"}.
                    - **Important**: Must be an object, cannot be an integer.

    Returns:
        A JSON-formatted summary report, including content in Markdown format.
    """
    tools = _get_tools()
    result = tools['analytics'].generate_summary_report(
        report_type=report_type,
        date_range=date_range
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


# ==================== Smart Search Tools ====================

@mcp.tool
async def search_news(
    query: str,
    search_mode: str = "keyword",
    date_range: Optional[Dict[str, str]] = None,
    platforms: Optional[List[str]] = None,
    limit: int = 50,
    sort_by: str = "relevance",
    threshold: float = 0.6,
    include_url: bool = False
) -> str:
    """
    Unified search interface, supports multiple search modes.

    Args:
        query: Search keyword or content snippet.
        search_mode: Search mode, options:
            - "keyword": Exact keyword matching (default, suitable for searching specific topics).
            - "fuzzy": Fuzzy content matching (suitable for searching content snippets, filters results below the similarity threshold).
            - "entity": Entity name search (suitable for searching people/places/organizations).
        date_range: Date range (optional).
                    - **Format**: {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}.
                    - **Example**: {"start": "2025-01-01", "end": "2025-01-07"}.
                    - **Note**: The AI needs to automatically calculate the date range based on the user's natural language (e.g., "last 7 days").
                    - **Default**: Queries today's news if not specified.
                    - **Note**: start and end can be the same (for single-day query).
        platforms: List of platform IDs, e.g., ['zhihu', 'weibo', 'douyin'].
                   - If not specified, all platforms configured in config.yaml will be used.
                   - Supported platforms are from the platforms configuration in config/config.yaml.
                   - Each platform has a corresponding name field (e.g., "Zhihu", "Weibo") for AI recognition.
        limit: Limit on the number of items to return, default 50, max 1000.
               Note: The actual number of returned items depends on the search match results (especially in fuzzy mode, low-similarity results are filtered).
        sort_by: Sorting method, options:
            - "relevance": Sort by relevance (default).
            - "weight": Sort by news weight.
            - "date": Sort by date.
        threshold: Similarity threshold (only for fuzzy mode), between 0 and 1, default 0.6.
                   Note: A higher threshold means stricter matching and fewer results.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        A JSON-formatted list of search results, including title, platform, rank, etc.

    **Important: Data Display Strategy**
    - This tool returns the complete list of search results.
    - **Default Display**: Show all returned news, no need to summarize or filter.
    - Only filter when the user explicitly asks to "summarize" or "show highlights."

    **AI Usage Note:**
    When the user uses relative time expressions (e.g., "last 7 days," "past week," "last half month"),
    the AI must calculate the specific YYYY-MM-DD format date based on the current date (obtained from the <env>).

    **Important**: `date_range` does not accept natural language like "today" or "yesterday," it must be in YYYY-MM-DD format!

    **Calculation Rules** (assuming today is 2025-11-17 from <env>):
    - "today" → do not pass `date_range` (defaults to today).
    - "last 7 days" → {"start": "2025-11-11", "end": "2025-11-17"}.
    - "past week" → {"start": "2025-11-11", "end": "2025-11-17"}.
    - "last week" → calculate last Monday to last Sunday, e.g., {"start": "2025-11-11", "end": "2025-11-17"}.
    - "this month" → {"start": "2025-11-01", "end": "2025-11-17"}.
    - "last 30 days" → {"start": "2025-10-19", "end": "2025-11-17"}.


    Examples (assuming today is 2025-11-17):
        - User: "Today's AI news" → search_news(query="AI")
        - User: "AI news from the last 7 days" → search_news(query="AI", date_range={"start": "2025-11-11", "end": "2025-11-17"})
        - Exact date: search_news(query="AI", date_range={"start": "2025-01-01", "end": "2025-01-07"})
        - Fuzzy search: search_news(query="Tesla price cut", search_mode="fuzzy", threshold=0.4)
    """
    tools = _get_tools()
    result = tools['search'].search_news_unified(
        query=query,
        search_mode=search_mode,
        date_range=date_range,
        platforms=platforms,
        limit=limit,
        sort_by=sort_by,
        threshold=threshold,
        include_url=include_url
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def search_related_news_history(
    reference_text: str,
    time_preset: str = "yesterday",
    threshold: float = 0.4,
    limit: int = 50,
    include_url: bool = False
) -> str:
    """
    Search for related news in historical data based on a seed news item.

    Args:
        reference_text: The reference news title (full or partial).
        time_preset: Time range preset, options:
            - "yesterday": Yesterday.
            - "last_week": Last week (7 days).
            - "last_month": Last month (30 days).
            - "custom": Custom date range (requires `start_date` and `end_date`).
        threshold: Relevance threshold, between 0 and 1, default 0.4.
                   Note: This is a composite similarity score (70% keyword overlap + 30% text similarity).
                   A higher threshold means stricter matching and fewer results.
        limit: Limit on the number of items to return, default 50, max 100.
               Note: The actual number of returned items depends on the relevance matching results and may be less than the requested value.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        A JSON-formatted list of related news, including relevance scores and time distribution.

    **Important: Data Display Strategy**
    - This tool returns the complete list of related news.
    - **Default Display**: Show all returned news (including relevance scores).
    - Only filter when the user explicitly asks to "summarize" or "show highlights."
    """
    tools = _get_tools()
    result = tools['search'].search_related_news_history(
        reference_text=reference_text,
        time_preset=time_preset,
        threshold=threshold,
        limit=limit,
        include_url=include_url
    )
    return json.dumps(result, ensure_ascii=False, indent=2)


# ==================== Configuration and System Management Tools ====================

@mcp.tool
async def get_current_config(
    section: str = "all"
) -> str:
    """
    Get the current system configuration.

    Args:
        section: Configuration section, options:
            - "all": All configurations (default).
            - "crawler": Crawler configuration.
            - "push": Push notification configuration.
            - "keywords": Keyword configuration.
            - "weights": Weight configuration.

    Returns:
        JSON-formatted configuration information.
    """
    tools = _get_tools()
    result = tools['config'].get_current_config(section=section)
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def get_system_status() -> str:
    """
    Get the system's operational status and health check information.

    Returns system version, data statistics, cache status, etc.

    Returns:
        JSON-formatted system status information.
    """
    tools = _get_tools()
    result = tools['system'].get_system_status()
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool
async def trigger_crawl(
    platforms: Optional[List[str]] = None,
    save_to_local: bool = False,
    include_url: bool = False
) -> str:
    """
    Manually trigger a crawl task (with optional persistence).

    Args:
        platforms: List of platform IDs to crawl, e.g., ['zhihu', 'weibo', 'douyin'].
                   - If not specified, all platforms configured in config.yaml will be used.
                   - Supported platforms are from the platforms configuration in config/config.yaml.
                   - Each platform has a corresponding name field (e.g., "Zhihu", "Weibo") for AI recognition.
                   - Note: Failed platforms will be listed in the `failed_platforms` field of the response.
        save_to_local: Whether to save to the local `output` directory, default False.
        include_url: Whether to include URL links, default False (to save tokens).

    Returns:
        JSON-formatted task status information, including:
        - platforms: List of successfully crawled platforms.
        - failed_platforms: List of failed platforms (if any).
        - total_news: Total number of news items crawled.
        - data: News data.

    Examples:
        - Temporary crawl: trigger_crawl(platforms=['zhihu'])
        - Crawl and save: trigger_crawl(platforms=['weibo'], save_to_local=True)
        - Use default platforms: trigger_crawl()  # Crawls all platforms configured in config.yaml
    """
    tools = _get_tools()
    result = tools['system'].trigger_crawl(platforms=platforms, save_to_local=save_to_local, include_url=include_url)
    return json.dumps(result, ensure_ascii=False, indent=2)


# ==================== Server Entry Point ====================

def run_server(
    project_root: Optional[str] = None,
    transport: str = 'stdio',
    host: str = '0.0.0.0',
    port: int = 3333
):
    """
    Start the MCP server.

    Args:
        project_root: The root directory path of the project.
        transport: The transport mode, 'stdio' or 'http'.
        host: The listening address for HTTP mode, default 0.0.0.0.
        port: The listening port for HTTP mode, default 3333.
    """
    # Initialize tool instances
    _get_tools(project_root)

    # Print startup information
    print()
    print("=" * 60)
    print("  TrendRadar MCP Server - FastMCP 2.0")
    print("=" * 60)
    print(f"  Transport Mode: {transport.upper()}")

    if transport == 'stdio':
        print("  Protocol: MCP over stdio (standard input/output)")
        print("  Description: Communication with MCP client via standard I/O")
    elif transport == 'http':
        print(f"  Listening Address: http://{host}:{port}")
        print(f"  HTTP Endpoint: http://{host}:{port}/mcp")
        print("  Protocol: MCP over HTTP (production environment)")

    if project_root:
        print(f"  Project Directory: {project_root}")
    else:
        print("  Project Directory: Current directory")

    print()
    print("  Registered Tools:")
    print("    === Basic Data Query (P0 Core) ===")
    print("    1. get_latest_news        - Get the latest news")
    print("    2. get_news_by_date       - Query news by date (supports natural language)")
    print("    3. get_trending_topics    - Get trending topics")
    print()
    print("    === Smart Search Tools ===")
    print("    4. search_news                  - Unified news search (keyword/fuzzy/entity)")
    print("    5. search_related_news_history  - Historical related news search")
    print()
    print("    === Advanced Data Analysis ===")
    print("    6. analyze_topic_trend      - Unified topic trend analysis (popularity/lifecycle/viral/prediction)")
    print("    7. analyze_data_insights    - Unified data insight analysis (platform comparison/activity/keyword co-occurrence)")
    print("    8. analyze_sentiment        - Sentiment analysis")
    print("    9. find_similar_news        - Find similar news")
    print("    10. generate_summary_report - Daily/weekly summary generation")
    print()
    print("    === Configuration and System Management ===")
    print("    11. get_current_config      - Get the current system configuration")
    print("    12. get_system_status       - Get the system's operational status")
    print("    13. trigger_crawl           - Manually trigger a crawl task")
    print("=" * 60)
    print()

    # Run the server based on the transport mode
    if transport == 'stdio':
        mcp.run(transport='stdio')
    elif transport == 'http':
        # HTTP mode (recommended for production)
        mcp.run(
            transport='http',
            host=host,
            port=port,
            path='/mcp'  # HTTP endpoint path
        )
    else:
        raise ValueError(f"Unsupported transport mode: {transport}")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='TrendRadar MCP Server - News and Trending Topics Aggregator MCP Tool Server',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
For detailed configuration instructions, please see: README-Cherry-Studio-EN.md
        """
    )
    parser.add_argument(
        '--transport',
        choices=['stdio', 'http'],
        default='stdio',
        help='Transport mode: stdio (default) or http (production environment)'
    )
    parser.add_argument(
        '--host',
        default='0.0.0.0',
        help='The listening address for HTTP mode, default 0.0.0.0'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=3333,
        help='The listening port for HTTP mode, default 3333'
    )
    parser.add_argument(
        '--project-root',
        help='The root directory path of the project'
    )

    args = parser.parse_args()

    run_server(
        project_root=args.project_root,
        transport=args.transport,
        host=args.host,
        port=args.port
    )
