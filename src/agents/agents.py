import os

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.tools.tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY") or os.environ.get("GROK_API_KEY")

llm = ChatOpenAI(
    temperature=0,
    model="openai/gpt-oss-20b",
    api_key= GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)



#first agent that can search the web
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
    )


#second agent that can scrape a url
def build_scrape_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
    )



#writer chain

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed report on the following topic.

Topic: {topic}

Research gathered: {research}

Structure the report as:
- Introduction
- Key Findings
- Conclusion
- Sources

Be detailed, factual, and professional.""")
])


writer_chain = writer_prompt | llm | StrOutputParser()

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a sharp and constructive research critic. Be honest and specific.",
    ),
    (
        "human",
        """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
...""",
    ),
])

critic_chain = critic_prompt | llm | StrOutputParser()
