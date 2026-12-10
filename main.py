from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from schemas import QuestionRequest, PolicyResponse
from llm import ask
import asyncio
import logging
import os
import uvicorn
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Invalid question. Provide 1 to 1000 characters."
        }
    )


@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask", response_model=PolicyResponse)
async def ask_question(request: QuestionRequest):
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(ask, request.question),
            timeout=55
        )

    except TimeoutError:
        return JSONResponse(
            status_code=500,
            content={"error": "Request timed out"}
        )

    except Exception as exc:
        logging.exception("Processing failed")

        return JSONResponse(
            status_code=500,
            content={"error": "Internal processing error"}
        )
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000"))
    )