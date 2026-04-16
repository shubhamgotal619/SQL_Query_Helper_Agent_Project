# SQL Query Helper Agent - LangChain Single Agent Project

A beginner-friendly project that teaches you how to build a **single agent** using **LangChain + OpenAI**. The agent accepts a brief SQL query requirement written in plain English, generates the corresponding SQL query, and provides a detailed explanation in simple terms so that a non-technical user can easily understand it.

## What You'll Learn

- How LangChain works (LLMs, prompts, tools, agents)
- How to create tools using the `@tool` decorator
- How an agent decides which tools to call and in what order
- How `PromptTemplate` shapes LLM output
- How the agent's tool-calling loop works (think -> act -> observe -> repeat)

## How It Works

```
User's sql query requirement
       |
       v
  [Agent thinks: "I need to understand the requirement first given in the plain text"]
       |
       v
  [Tool: generate_sql_query] --> creates a sql query
       |
       v
  [Agent thinks: "Now I need to explain the written query so non technical person can understand it"]
       |
       v
  [Tool: explain_sql_query] --> Write the proper explaination of query in plain english text
       |
       v
  Final sql query and its explaination returned to user
```

## Prerequisites

- Python 3.13 or higher
- An OpenAI API key ([get one here](https://platform.openai.com/api-keys))

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/shubhamgotal619/Langchain_sample_project.git
cd Langchain_sample_project
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Copy the example env file and add your real key:

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder with your actual OpenAI API key:

```
OPENAI_API_KEY=sk-your-actual-key-here
```

## Run

```bash
python SQL_Query_Helper_Agent.py
```

You'll see an interactive prompt:

```
============================================================
  SQL QUERY HELPER AGENT
  Powered by LangChain + OpenAI
============================================================

Describe the SQL query you want to write, and the agent will
create a structured, optimized SQL query for you.

Type 'quit' to exit.

Your SQL query requirement:
```

Your SQL query requirement: Write a SQL query to extracts the customer details who placed iphone order yesterday
 You'll also see detailed logs showing the agent's reasoning and tool calls.

## Example

**Input:**
```
Write a SQL query to extracts the customer details who placed iphone order yesterday       
```

**Output:**
```
============================================================
YOUR SQL QUERY:
============================================================
The SQL query below retrieves the unique details of customers who placed an order containing any iPhone product yesterday:

```sql
SELECT DISTINCT c.customer_id, c.customer_name, c.email, c.phone
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE p.product_name LIKE '%iPhone%'
  AND o.order_date = CURRENT_DATE - INTERVAL '1' DAY;
```

Explanation:
- It starts from the customers table and joins with orders to find their orders.
- Then it joins with order_items and products to identify products ordered.
- It filters to only include products with "iPhone" in their name.
- It further filters orders placed exactly yesterday.
- Finally, it selects distinct customer details (id, name, email, phone) to avoid duplicates if multiple iPhone products were ordered.

This way, you get a clean list of customers who bought iPhones yesterday along with their contact information.
============================================================

## Project Structure

```
.
├── SQL_Query_Helper_Agent.py   # Main agent code (fully commented)
├── requirements.txt     # Python dependencies
├── .env.example         # API key template
├── .gitignore           # Keeps secrets and venv out of git
└── README.md            # This file
```

## Tech Stack

- [LangChain](https://python.langchain.com/) - Framework for building LLM applications
- [OpenAI GPT-4o-mini](https://platform.openai.com/) - The LLM powering the agent
- [python-dotenv](https://pypi.org/project/python-dotenv/) - Environment variable management
