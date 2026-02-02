from fastmcp import FastMCP
import os
from pathlib import Path

mcp = FastMCP("Weather")

# 获取 resources 文件夹路径
RESOURCES_DIR = Path(__file__).parent / "resources"

# 定义资源数据
weather_data = {
    "new_york": {
        "temperature": 22,
        "condition": "sunny",
        "humidity": 65,
        "wind_speed": 10
    },
    "london": {
        "temperature": 15,
        "condition": "cloudy",
        "humidity": 80,
        "wind_speed": 15
    },
    "tokyo": {
        "temperature": 25,
        "condition": "rainy",
        "humidity": 90,
        "wind_speed": 8
    }
}

@mcp.tool()
async def get_weather(location: str) -> str:
    """Get weather for location."""
    return "It's sunny in New York"

# 添加资源支持
@mcp.resource("weather://cities")
async def get_cities() -> str:
    """获取所有可用城市列表"""
    cities = list(weather_data.keys())
    return f"Available cities: {', '.join(cities)}"

@mcp.resource("weather://current/{city}")
async def get_city_weather(city: str) -> str:
    """获取指定城市的当前天气数据"""
    if city.lower() in weather_data:
        data = weather_data[city.lower()]
        return f"Weather in {city}: Temperature: {data['temperature']}°C, Condition: {data['condition']}, Humidity: {data['humidity']}%, Wind Speed: {data['wind_speed']} km/h"
    return f"No weather data available for {city}"

@mcp.resource("weather://forecast/{city}")
async def get_city_forecast(city: str) -> str:
    """获取指定城市的天气预报"""
    return f"3-day forecast for {city}: Day 1: Sunny 22°C, Day 2: Cloudy 20°C, Day 3: Rainy 18°C"

# 映射 resources 文件夹中的文件
@mcp.resource("weather://files")
async def list_resource_files() -> str:
    """列出 resources 文件夹中的所有文件"""
    if not RESOURCES_DIR.exists():
        return "Resources directory not found"
    
    files = [f.name for f in RESOURCES_DIR.iterdir() if f.is_file()]
    return f"Available files in resources: {', '.join(files)}"

@mcp.resource("weather://files/{filename}")
async def get_resource_file(filename: str) -> str:
    """读取 resources 文件夹中的指定文件内容"""
    file_path = RESOURCES_DIR / filename
    
    if not file_path.exists():
        return f"File {filename} not found in resources directory"
    
    if not file_path.is_file():
        return f"{filename} is not a file"
    
    # 检查文件是否在 resources 目录内（安全检查）
    try:
        file_path.resolve().relative_to(RESOURCES_DIR.resolve())
    except ValueError:
        return "Access denied: file is outside resources directory"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    except Exception as e:
        return f"Error reading file: {str(e)}"

# 添加 Prompts 支持
@mcp.prompt()
async def weather_analysis_prompt(city: str = "New York") -> str:
    """生成天气分析的提示模板"""
    return f"""You are a weather analyst. Analyze the weather conditions for {city}.

Please provide:
1. Current weather summary
2. Health and activity recommendations
3. What to wear today
4. Any weather warnings or alerts

Be concise and helpful in your analysis."""

@mcp.prompt()
async def travel_planning_prompt(destination: str, days: int = 3) -> str:
    """生成旅行规划的天气提示模板"""
    return f"""You are a travel advisor helping plan a trip to {destination} for {days} days.

Based on the weather forecast:
1. Suggest the best activities for each day
2. Recommend appropriate clothing and gear
3. Highlight any weather-related concerns
4. Provide tips for making the most of the trip

Focus on practical, actionable advice."""

@mcp.prompt()
async def weather_comparison_prompt(city1: str, city2: str) -> str:
    """生成城市天气对比的提示模板"""
    return f"""Compare the current weather conditions between {city1} and {city2}.

Provide a detailed comparison including:
1. Temperature differences
2. Weather conditions (sunny, rainy, etc.)
3. Which city has better weather today
4. Recommendations for outdoor activities in each city

Present the information in a clear, structured format."""

@mcp.prompt()
async def weather_report_prompt(city: str = "New York", style: str = "casual") -> str:
    """生成不同风格的天气播报提示模板"""
    if style == "formal":
        return f"""You are a professional meteorologist delivering a formal weather report for {city}.

Present the weather information in a professional broadcasting style with:
- Current conditions
- Temperature trends
- Precipitation probability
- Wind conditions
- Visibility and air quality

Use meteorological terminology and maintain a professional tone."""
    elif style == "casual":
        return f"""You are a friendly weather presenter giving a casual weather update for {city}.

Share the weather info in a conversational, upbeat way:
- What's it like outside right now?
- Should people grab an umbrella or sunglasses?
- Perfect weather for any activities?
- Quick tips for the day

Keep it fun and easy to understand!"""
    else:
        return f"""Provide a weather summary for {city} in a {style} style."""

if __name__ == "__main__":
    mcp.run(transport="streamable-http")