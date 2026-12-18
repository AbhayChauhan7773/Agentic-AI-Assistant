#Import libraries

import os
import certifi
from dotenv import load_dotenv,find_dotenv
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain_classic import hub
from langchain .tools import tool
import requests
import streamlit as st

from langchain_classic.agents import create_react_agent, AgentExecutor

#Load API Keys
os.environ["SSL_CERT_FILE"]=certifi.where()
load_dotenv()
GEMINI_API_KEY= os.getenv("GEMINI_API_KEY")
GROQ_API_KEY=os.getenv("GROQ_API_KEY")
TAVILY_API_KEY=os.getenv("TAVILY_API_KEY")
WEATHERSTACK_API_KEY=os.getenv("WEATHER_API_KEY")

@tool
def get_weather_data(city: str) -> str:
    """
    Fetch current weather information for a city.
    """

    url = (
        f"https://api.weatherstack.com/current?"
        f"access_key={WEATHERSTACK_API_KEY}&query={city}"
    )

    response = requests.get(url)

    data = response.json()

    if "current" not in data:
        return f"Could not fetch weather data for {city}"
    
    return (
        f"City: {city}\n"
        f"Temperature: {data['current']['temperature']}°C\n"
        f"Weather: {data['current']['weather_descriptions'][0]}\n"
        f"Humidity: {data['current']['humidity']}%"
    )
    

#Initialize Groq LLM

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)

st.set_page_config(
    page_title="Agentic AI Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Agentic AI Assistant")
st.markdown("Search + Weather AI Agent using LangChain")

#Initialize Tavily Search Tool
search_tool = TavilySearch(
    max_results=2
)

tools = [search_tool,get_weather_data]

# CREATE The Modern Agent 
from langchain.agents import create_agent

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="You are a helpful assistant. Use the search tool when necessary."
)
#Execute The Agent
# response = agent.invoke({
#     "messages": [
#         {"role": "user", "content": "Find the capital of India and find the current weather."}
#     ]
# })

# UI INPUT
user_query=st.text_input(
    "Enter Your Query:",placeholder="Example: Find the richest man on earth"
)


 

# RUN AGENT
# ==================================================

# RUN AGENT

if st.button("Run Agent"):

    if user_query.strip():

        with st.spinner("Agent is thinking..."):

            try:
                response = agent.invoke({
                    "messages": [
                        {"role": "user", "content": user_query}
                    ]
                })

                st.success("Response Generated")

                st.markdown("## Final Response")

                st.write(response["messages"][-1].content)

            except Exception as e:
                st.error(f"Error: {str(e)}")

    else:
        st.warning("Please enter a query")
# print(response[{output}])
