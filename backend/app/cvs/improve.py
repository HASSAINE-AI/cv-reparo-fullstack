from agents import Runner


from app.cvs.utils.parsers import smart_write_md
from app.cvs.agents.agents import cv_context_agent, reparo_agent
from app.cvs.agents.types import CVContext


async def improve_cv(pdf_path: str, cv_context: CVContext | None = None):
    # Use provided CVContext or create a new one
    if cv_context is None:
        cv_context = CVContext()
    
    task = f"Improve every section of this CV ({pdf_path}). Return improved text only."

    
    result = await Runner.run(reparo_agent, task, context=cv_context.model_dump())
    print("result", result.final_output)
    smart_write_md(result.final_output, cv_context.custom_path)
    return result.final_output


# async def generate_cv_context(context: str, pdf_path: str):
#     task = f"Generate a CVContext object based on the following context: {context}. Return the context only."

#     result = await Runner.run(cv_context_agent, task)
#     cv_context = CVContext.model_validate_json(result.final_output, strict=False)
    
#     task = f"Improve every section of this CV ({pdf_path}). Return improved text only."
    
#     final_result = await Runner.run(reparo_agent, task, context=cv_context.model_dump())

#     print("result", final_result.final_output)
#     return final_result.final_output


async def generate_cv_context(context: str) -> CVContext:
    task = f"Generate a CVContext object based on the following context: {context}. Return the context only."

    result = await Runner.run(cv_context_agent, task)
    cv_context = CVContext.model_validate_json(result.final_output, strict=False)
    
    return cv_context



