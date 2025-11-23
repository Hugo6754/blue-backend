from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
import google.generativeai as genai
import os

app = FastAPI()

# 1. Setup Gemini using the Environment Variable
# (We will set this key in the Vercel Dashboard later)
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

# 2. Define the Model
# Note: Update this string if "gemini-2.5-flash" is the exact API name. 
# If it fails, fallback to "gemini-1.5-flash"
MODEL_NAME = "gemini-2.5-flash" 

class FixRequest(BaseModel):
    code: str
    error_log: str = ""

@app.get("/")
def home():
    return {"status": "BlueGuard Backend is Online"}

@app.post("/fix")
def fix_code(request: FixRequest, x_secret_token: str = Header(None)):
    
    # SECURITY: Only allow Your CLI to talk to this
    # We will set this password in Vercel too.
    if x_secret_token != os.environ.get("MY_CLI_PASSWORD"):
        raise HTTPException(status_code=401, detail="Unauthorized Minion")

    try:
        model = genai.GenerativeModel(MODEL_NAME)
        
        prompt = f"""
        You are a Senior Python Developer. 
        Fix the following code. 
        Error Log (if any): {request.error_log}
        
        Return ONLY the fixed code. No markdown. No explanations.
        
        Code:
        {request.code}
        """
        
        response = model.generate_content(prompt)
        return {"fixed_code": response.text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))