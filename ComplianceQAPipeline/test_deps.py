import fastapi
import pydantic
import streamlit
import langchain
import firecrawl

print(f"FastAPI version: {fastapi.__version__}")
print(f"Pydantic version: {pydantic.__version__}")
print(f"Streamlit version: {streamlit.__version__}")
# Langchain doesn't always have a __version__ at top level easily or it might be different
print("Imported dependencies successfully!")
