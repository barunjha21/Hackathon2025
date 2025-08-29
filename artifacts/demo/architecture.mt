```mermaid
flowchart TD
    A[User Input<br/>Streamlit UI] --> B[NL→SQL Agent<br/>LangChain + OpenAI]
    B --> C[Query Validator<br/>Safe SQL Check]
    C -->|Valid Query| D[SQLite Database<br/>Banking Data]
    C -->|Invalid Query| E[Error Message<br/>Streamlit UI]
    D --> F[Results Returned<br/>Pandas DataFrame]
    F --> A
```