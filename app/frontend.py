import streamlit as st
import os
import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.apps.app import App
from google.genai import types
from app.agents.orchestrator import create_tldr_pipeline
from app.clients.llama_client import LlamaPDFParser
from app.config import get_langfuse_client
from app.evaluation.evaluator import SummaryEvaluator
from google.adk.sessions import InMemorySessionService
import uuid
from app.config import SessionConfig

load_dotenv()


def run_app() -> None:
    st.set_page_config(page_title="Explain My PDF", layout="centered")
    st.title("📄 Explain My PDF")
    
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=['pdf'],
        help="Upload contracts, academic papers, terms & conditions, etc."
    )
    
    tone = st.radio(
        "Select one tone:",
        options=["tldr", "brainrot", "eli5"],
        format_func=lambda x: {
            "tldr": "🔷 TL;DR - Professional summary",
            "brainrot": "🧠 Brain Rot - Gen-Z style",
            "eli5": "👶 ELI5 - Simple explanation"
        }[x],
        index=0,
        horizontal=True
    )
    
    if st.button("🚀 Generate Summary", type="primary", disabled=not uploaded_file):
        with st.spinner("Processing document..."):
            temp_path = f"temp_{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            pipeline = create_tldr_pipeline(tone)
            result = asyncio.run(run_pipeline(pipeline, temp_path, tone, uploaded_file.name))
            
            os.remove(temp_path)
            
            st.markdown("---")
            st.markdown("### 📊 Summary")
            st.success("✅ Summary Generated!")
            st.markdown(result)


async def run_pipeline(pipeline, pdf_path: str, tone: str, filename: str):
    """Run the agent pipeline with Langfuse tracing"""

    langfuse = get_langfuse_client()
    evaluator = SummaryEvaluator()
    APP_NAME = SessionConfig.APP_NAME
    USER_ID = SessionConfig.USER_ID

    with langfuse.start_as_current_span(
        name="pdf_summarization",
        metadata={"filename": filename, "tone": tone}
    ) as trace:

        # Parse PDF
        with langfuse.start_as_current_span(name="parse_pdf") as parse_span:
            pdf_content = LlamaPDFParser().parse(pdf_path)
            parse_span.update(
                input={"pdf_path": pdf_path},
                output={"text_length": len(pdf_content)}
            )

        # Setup runner
        app = App(name=APP_NAME, root_agent=pipeline)
        session_service = InMemorySessionService()
        runner = Runner(app=app, session_service=session_service)

        # Build message
        message = types.Content(
            role="user",
            parts=[types.Part(text=pdf_content)]
        )

        # Create session FIRST
        session_id = str(uuid.uuid4())
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=session_id,
        )

        # Run agents
        with langfuse.start_as_current_span(name="run_agents") as agent_span:
            final_response = ""
            async for event in runner.run_async(
                new_message=message,
                user_id=USER_ID,
                session_id=session_id
            ):
                if event.content and event.content.parts and event.content.parts[0].text:
                    final_response = event.content.parts[0].text

            agent_span.update(
                output={"response_length": len(final_response)}
            )

        # Trace preview
        trace.update(output={"summary_preview": final_response[:500]})

        # Evaluate
        if trace.trace_id:
            evaluator.evaluate(
                langfuse_client=langfuse,
                trace_id=trace.trace_id,
                original_text=pdf_content,
                summary=final_response,
                tone=tone
            )

    langfuse.flush()
    return final_response
