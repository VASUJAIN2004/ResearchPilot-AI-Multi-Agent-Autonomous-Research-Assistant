from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
load_dotenv()

#model setup
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0, reasoning_effort="low")

#1st agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt=(
            "Call web_search only once. Start your answer with the exact source URLs "
            "from the tool result, then summarise in under 300 words. "
            "Never invent facts or URLs."
        ),
        middleware=[ToolCallLimitMiddleware(tool_name="web_search", run_limit=1)],
    )

#2nd agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt=(
            "Call scrape_url only once, on one URL from the search results. "
            "Then summarise the page in under 250 words and include the URL. "
            "If scraping fails, say so. Do not try another URL."
        ),
        middleware=[ToolCallLimitMiddleware(tool_name="scrape_url", run_limit=1)],
    )

#writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list only URLs found in the research)

Be factual and professional. Keep it under 600 words."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

#critic chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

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
..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()
