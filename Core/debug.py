import google.generativeai as genai

# REPLACE THE TEXT BELOW WITH YOUR REAL API KEY
api_key = "AIzaSyCBJ7xpAM521x5bI5zM45DVyKmQMD3P8FQ"

genai.configure(api_key=api_key)

print("Checking available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"FOUND: {m.name}")
except Exception as e:
    print(f"Error: {e}")