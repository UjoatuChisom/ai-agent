from fastapi import FastAPI, Header
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent import app as agent_app
from app.auth import verify_token


# ✅ NEW: Request model (this enables Swagger input)
class StreamRequest(BaseModel):
    input: str
    user_id: str


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("🔥 SERVER STARTED")


@app.post("/stream")
async def stream(request: StreamRequest, authorization: str = Header(None)):
    print("🔥 REQUEST RECEIVED")

    # 🔥 TEMP BYPASS AUTH (you can later replace with verify_token)
    user_id = request.user_id

    user_input = request.input

    print("👤 USER INPUT:", user_input)

    def generate():
        print("⚡ GENERATE STARTED")

        state = {
            "input": user_input,
            "memory": [],
            "user_id": user_id
        }

        try:
            print("🔥 CALLING AGENT STREAM...")

            full_output = ""

            for chunk in agent_app.stream(state):
                print("🔹 CHUNK:", chunk)

                # ✅ HANDLE LANGGRAPH STRUCTURE
                if "llm" in chunk and "output" in chunk["llm"]:
                    text = chunk["llm"]["output"]
                    full_output += text

                    yield text

            if not full_output:
                yield "⚠️ No output from agent"

        except Exception as e:
            print("❌ ERROR:", e)
            yield f"Error: {str(e)}"

        yield "\n"

    return StreamingResponse(generate(), media_type="text/plain")