from google.adk.agents import Agent
from app.prompts.loader import load_prompt
from app.config import LLMConfig

def create_analyzer_agent():
    """
    Creates the Document Analyzer Agent (Sequential Agent 1)
    Analyzes document structure and extracts key information
    
    Input: User message containing document text
    Output: analysis (structured analysis of the document)
    """
    
    model = LLMConfig.MODEL_NAME
    analyzer_prompt = load_prompt("document_analyzer")
    
    agent = Agent(
        name="DocumentAnalyzer",
        model=model,
        instruction=analyzer_prompt,
        output_key="analysis"
    )
    
    return agent