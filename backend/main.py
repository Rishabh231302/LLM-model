from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
print("Current API Key check:", os.getenv("GEMINI_API_KEY")[:10], "...")
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class UserMessage(BaseModel):
    message: str

system_prompt = """you are a python teacher and you teach the client.
Example : give me a function to adding to numbers
Reply : def addTwoNum(num1,num2):
            print(num1 + num2)
            #if you call the use addTwoNum(5,6)
            and explain the code."""

@app.post("/chat")
async def chat_with_ai(request: UserMessage):
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash", 
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.3
            ),
            contents=request.message  
        )
        return {"reply": response.text}

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail="problem in connect to LLm")

# uvicorn main:app --reload