from typing import Tuple, List
import os
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langchain.prompts import ChatPromptTemplate

SYSTEM = """You are a senior data analyst who writes concise, correct SQL for SQLite.
Follow the database schema strictly.
- Prefer SELECT ... LIMIT 100 unless the user asks for full set.
- Never write DML/DDL (DROP, DELETE, UPDATE, INSERT, CREATE, ALTER).
- Dates are stored in ISO format (YYYY-MM-DD) unless specified.
- Use safe aggregates and explicit column lists.
Return ONLY the SQL in a fenced block, and a one-line rationale.
"""

USER = """Natural language request:
{question}

SQLite schema (excerpt):
{schema}

If ambiguous, choose a sensible default and note the assumption.
Return:
1) SQL code block
2) One-line rationale
"""

class NL2SQLAgent:
    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.0):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.temperature = temperature

    def _load_schema(self) -> str:
        # Minimal schema loader (fast). For production, introspect via SQLAlchemy.
        try:
            with open("src/data/banking_schema_sqlite.sql", "r") as f:
                return f.read()[:4000]  # trim to fit context
        except FileNotFoundError:
            return "Schema file missing. Ensure src/data/banking_schema_sqlite.sql exists."

    def nl_to_sql(self, question: str) -> Tuple[str, str]:
        prompt = ChatPromptTemplate.from_messages([("system", SYSTEM), ("user", USER)])
        schema = self._load_schema()
        msg = prompt.format_messages(question=question, schema=schema)
        resp = self.llm.invoke(msg)
        text = resp.content.strip()

        # Parse SQL block and rationale
        sql, rationale = self._extract_sql_and_reason(text)
        return sql, rationale

    @staticmethod
    def _extract_sql_and_reason(text: str) -> Tuple[str, str]:
        sql = ""
        rationale = ""
        if "```" in text:
            parts = text.split("```")
            # assume first fenced block is SQL
            if len(parts) >= 3:
                sql = parts[1]
                rationale = parts[-1].strip()
        else:
            # fallback: take the first line as SQL
            lines = text.splitlines()
            sql = lines[0]
            rationale = "No rationale provided."
        # remove possible language tag like 'sql\n'
        sql = sql.replace("sql\n", "").strip()
        return sql, rationale
