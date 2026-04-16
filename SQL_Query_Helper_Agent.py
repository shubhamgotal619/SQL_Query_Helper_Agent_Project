import logging
import sys
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("SQLQueryHelperAgent")

logger.info("Starting SQL Query Helper Agent...")

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key.startswith("sk-your"):
    logger.error("OPENAI_API_KEY not set! Copy .env.example to .env and add your key.")
    sys.exit(1)

logger.info("API key loaded successfully")
logger.info("All LangChain components imported")
logger.info("Initializing the LLM (OpenAI GPT)...")

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.7,
    verbose=True,
)

logger.info("LLM initialized: model=gpt-4.1-mini, temperature=0.7")
logger.info("Defining agent tools...")


@tool
def generate_sql_query(idea: str) -> str:
    """
    Write a sql email from a brief idea or topic.
    Use this tool FIRST when the user provides an input in plain english.
    Input should be the user's requirement to build the sql query.
    Returns a sql query with proper descriptive column and table names.
    """
    logger.info(f"[Tool: generate_sql_query] Received idea: '{idea}'")

    sql_prompt = PromptTemplate(
        input_variables=["idea"],
        template="""You are a experienced SQL developer.
Given the following idea, write a structured SQL query.

Idea: {idea}

Write the SQL Query with:
- by focusing on three core pillars: correctness, readability, and performance

Return ONLY the sql query, nothing else.""",
    )

    formatted_prompt = sql_prompt.format(idea=idea)
    logger.info("[Tool: generate_sql_query] Sending prompt to LLM...")

    response = llm.invoke(formatted_prompt)

    logger.info("[Tool: generate_sql_query] SQL query generated successfully!")
    return response.content

@tool
def explain_sql_query(draft: str) -> str:
    """
    Takes generated SQL query and Explain each clause of the query in plain English, line by line, so a non-technical person understands it.
    Use this tool AFTER generate_sql_query to provide a detailed explanation of the generated query.
    Input should be the full SQL query text.
    Returns an explanation of the SQL query in details.
    """
    logger.info("[Tool: explain_sql_query] Explaining the SQL query...")

    explain_prompt = PromptTemplate(
        input_variables=["draft"],
        template="""You are an expert at explaining SQL queries in plain English.

Take this SQL query and explain each clause line by line, so a non-technical person can understand it.

Rules:
-Use clear and meaningful table and column aliases.
-Format the query properly (uppercase keywords, proper indentation).
-Avoid using SELECT *; always specify required columns.
-Use joins appropriately (INNER JOIN, LEFT JOIN, etc.) instead of subqueries where possible.
-Add comments in the query to explain important parts.
-Optimize for readability and performance.
-Handle NULL values properly where applicable.
-Provide a clear and detailed explanation of the query in simple, plain English so that a non-technical user can easily understand.

SQL query:
{draft}

Return ONLY the explanation of sql query, nothing else.""",
    )

    formatted_prompt = explain_prompt.format(draft=draft)
    logger.info("[Tool: explain_sql_query] Sending to LLM for explanation...")

    response = llm.invoke(formatted_prompt)

    logger.info("[Tool: explain_sql_query] SQL query explained successfully!")
    return response.content


tools = [generate_sql_query, explain_sql_query]
logger.info(f"Tools registered: {[t.name for t in tools]}")
logger.info("Creating the agent...")

SYSTEM_PROMPT = """You are an database assistant. Your job is to help users
write structured SQL queries and bridges the gap between business users and SQL.

When the user gives you a query requirement, follow these steps:
1. First, use the generate_sql_query tool to create a structured SQL query.
2. Then, use the explain_sql_query tool to provide a detailed explanation of the generated query.
3. Return the final explained query to the user.

Always use both tools in order: draft first, then humanize."""

agent_graph = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    debug=True,
)

logger.info("Agent created and ready to run!")


def run_sql_query_helper(idea: str) -> str:
    """
    Main function to run the SQL query helper agent.

    Args:
        idea: A brief description of the SQL query you want to write.
              Example: "show me all customers who placed an order in the last 30 days"

    Returns:
        A humanized, natural-sounding SQL query.
    """
    logger.info("=" * 60)
    logger.info(f"USER'S QUERY IDEA: {idea}")
    logger.info("=" * 60)
    logger.info("Agent is now thinking... watch the tool-calling loop below!")
    logger.info("-" * 60)

    result = agent_graph.invoke(
        {"messages": [HumanMessage(content=idea)]}
    )

    final_query = result["messages"][-1].content

    logger.info("-" * 60)
    logger.info("Agent finished! Here's your humanized SQL query:")
    logger.info("=" * 60)

    return final_query


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  SQL QUERY HELPER AGENT")
    print("  Powered by LangChain + OpenAI")
    print("=" * 60)
    print("\nDescribe the SQL query you want to write, and the agent will")
    print("create a structured, optimized SQL query for you.\n")
    print("Type 'quit' to exit.\n")

    while True:
        idea = input("Your SQL query requirement: ").strip()

        if not idea:
            print("Please enter a SQL query requirement.\n")
            continue

        if idea.lower() in ("quit", "exit", "q"):
            print("\nGoodbye! Happy querying!")
            break

        try:
            sql_query = run_sql_query_helper(idea)

            print("\n" + "=" * 60)
            print("YOUR SQL QUERY:")
            print("=" * 60)
            print(sql_query)
            print("=" * 60 + "\n")

        except Exception as e:
            logger.error(f"Something went wrong: {e}")
            print(f"\nError: {e}")
            print("Please check your API key and try again.\n")

