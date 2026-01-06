from google.adk.agents import SequentialAgent
from app.agents.document_analyzer import create_analyzer_agent
from app.agents.tone_generator import create_tone_generator_agent


def create_tldr_pipeline(tone: str):
    """
    Creates the main SequentialAgent pipeline:
    PDF → Analyzer Agent → Tone Generator Agent → Output
    """
    
    analyzer_agent = create_analyzer_agent()
    tone_generator_agent = create_tone_generator_agent(tone)
    
    root_agent = SequentialAgent(
        name="TLDRPipeline",
        description="Processes PDFs and generates tone-specific summaries",
        sub_agents=[analyzer_agent, tone_generator_agent],
    )
    
    return root_agent