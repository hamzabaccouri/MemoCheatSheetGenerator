import os
import time
import base64
from openai import OpenAI
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Model IDs (Verified from official docs)
MODEL_OPENAI = "gpt-image-1.5"
MODEL_GEMINI = "gemini-3-pro-image-preview"

def generate_image_openai(prompt, size="1024x1024", quality="medium"):
    """
    Generates an image using OpenAI's GPT Image 1.5 model.
    
    Parameters (verified from OpenAI docs Dec 2025):
    - size: "1024x1024", "1024x1536", "1536x1024"
    - quality: "low", "medium", "high" (default for gpt-image-1.5 is "high")
    - output_format: "png", "jpeg", "webp" (default: "png")
    
    NOTE: gpt-image-1.5 always returns b64_json, response_format parameter is NOT used.
    """
    print(f"Generating with OpenAI ({MODEL_OPENAI})...")
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    start_time = time.time()
    try:
        # FIXED: Removed deprecated 'response_format' parameter
        # gpt-image-1.5 returns b64_json by default
        response = client.images.generate(
            model=MODEL_OPENAI,
            prompt=prompt,
            size=size,
            quality=quality,
            n=1,
            output_format="png"  # FIXED: Use output_format instead of response_format
        )
        duration = time.time() - start_time
        
        # The response contains b64_json in data[0].b64_json
        image_b64 = response.data[0].b64_json
        
        # Pricing estimation (from OpenAI docs Dec 2025):
        # Low: $0.009, Medium: $0.034, High: $0.133 (for 1024x1024)
        pricing = {"low": 0.009, "medium": 0.034, "high": 0.133}
        cost = pricing.get(quality, 0.034)
        # Multiply for larger sizes
        if size != "1024x1024":
            cost *= 1.5
        
        return {
            "image_b64": image_b64,
            "cost": cost,
            "duration": duration,
            "model": MODEL_OPENAI
        }
    except Exception as e:
        print(f"OpenAI Error: {e}")
        return None

def generate_image_gemini(prompt, aspect_ratio="3:4", resolution="2K"):
    """
    Generates an image using Google's Nano Banana Pro (Gemini 3 Pro Image).
    
    Parameters (verified from Google docs Dec 2025):
    - aspect_ratio: "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"
    - image_size (resolution): "1K", "2K", "4K"
    
    CRITICAL: Must include response_modalities=['TEXT', 'IMAGE'] to get image output.
    """
    print(f"Generating with Gemini ({MODEL_GEMINI})...")
    
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    start_time = time.time()
    try:
        # Safety settings to reduce false-positive blocks on educational content
        safety_settings = [
            types.SafetySetting(
                category="HARM_CATEGORY_HARASSMENT",
                threshold="BLOCK_ONLY_HIGH"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_HATE_SPEECH",
                threshold="BLOCK_ONLY_HIGH"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                threshold="BLOCK_ONLY_HIGH"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_DANGEROUS_CONTENT",
                threshold="BLOCK_ONLY_HIGH"
            )
        ]
        
        response = client.models.generate_content(
            model=MODEL_GEMINI,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=['TEXT', 'IMAGE'],  # CRITICAL
                safety_settings=safety_settings,
                image_config=types.ImageConfig(
                    aspect_ratio=aspect_ratio,
                    image_size=resolution
                )
            )
        )
        duration = time.time() - start_time
        
        # Debug: Print response structure
        print(f"Response received in {duration:.2f}s")
        if hasattr(response, 'candidates') and response.candidates:
            print(f"Candidates: {len(response.candidates)}")
            if response.candidates[0].finish_reason:
                print(f"Finish reason: {response.candidates[0].finish_reason}")
        
        # Extract image from response.parts
        img_part = None
        if hasattr(response, 'parts') and response.parts:
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data is not None:
                    img_part = part
                    break
        
        # Alternative: try candidates structure
        if not img_part and hasattr(response, 'candidates') and response.candidates:
            for candidate in response.candidates:
                if hasattr(candidate, 'content') and candidate.content:
                    for part in candidate.content.parts:
                        if hasattr(part, 'inline_data') and part.inline_data is not None:
                            img_part = part
                            break
        
        if img_part:
            img_b64 = base64.b64encode(img_part.inline_data.data).decode('utf-8')
            
            # Pricing (from Google docs):
            # 2K: ~$0.139, 4K: ~$0.24
            pricing = {"1K": 0.07, "2K": 0.139, "4K": 0.24}
            cost = pricing.get(resolution, 0.139)
            
            return {
                "image_b64": img_b64,
                "cost": cost,
                "duration": duration,
                "model": MODEL_GEMINI
            }
        else:
            # Check if blocked by safety
            if hasattr(response, 'candidates') and response.candidates:
                finish_reason = getattr(response.candidates[0], 'finish_reason', None)
                if finish_reason:
                    print(f"Generation blocked. Finish reason: {finish_reason}")
                    if hasattr(response.candidates[0], 'safety_ratings'):
                        print(f"Safety ratings: {response.candidates[0].safety_ratings}")
            
            # Check for text response (model might have returned text instead of image)
            if hasattr(response, 'text') and response.text:
                print(f"Model returned text instead of image: {response.text[:200]}...")
            
            print("No image found in Gemini response. The prompt may need adjustment.")
            return None
            
    except Exception as e:
        print(f"Gemini Error: {e}")
        import traceback
        traceback.print_exc()
        return None

