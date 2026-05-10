import logging
import httpx
import base64

logger = logging.getLogger(__name__)

async def refine_prompt(api_key: str, scene: str, style: str) -> str:
    url = "https://router.huggingface.co/hf-inference/models/HuggingFaceH4/zephyr-7b-beta"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    style_instruction = ""
    if style and style.lower() != "none" and style.lower() != "default":
        style_instruction = f" Explicitly include '{style}' visual aesthetic."

    prompt_payload = f"<|system|>\nYou are an expert AI image prompt engineer. Convert the user's sentence into a highly detailed visual prompt describing lighting and subject (under 50 words).{style_instruction}</s>\n<|user|>\n{scene}</s>\n<|assistant|>\n"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json={"inputs": prompt_payload, "parameters": {"max_new_tokens": 75}}, timeout=15.0)
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result[0]['generated_text']
                refined = generated_text.split("<|assistant|>\n")[-1].strip()
                return refined
    except Exception as e:
        logger.error(f"Error refining prompt with Hugging Face: {e}")
        
    fallback = f"Detailed visual scene of: {scene}. High quality masterpiece."
    if style and style != "default":
        fallback += f" Style: {style}."
    return fallback

async def generate_image(api_key: str, refined_prompt: str) -> str:
    url = "https://router.huggingface.co/hf-inference/models/runwayml/stable-diffusion-v1-5"
    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {"inputs": refined_prompt}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload, timeout=20.0)
            
            if response.status_code == 200:
                image_bytes = response.content
                base64_encoded = base64.b64encode(image_bytes).decode('utf-8')
                return f"data:image/jpeg;base64,{base64_encoded}"
            else:
                logger.error(f"HF Image Gen Error: {response.status_code} - {response.text}")
                return "https://placehold.co/1024x1024/7c3aed/FFF?text=Hugging+Face+Limit+Reached"
                
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return "https://placehold.co/1024x1024/dc2626/FFF?text=Timeout+or+Error"
