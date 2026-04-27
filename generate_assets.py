import requests, base64, os
from kokoro_onnx import Kokoro
import soundfile as sf

DRAWTHINGS_API = "http://127.0.0.1:7888"

def generate_image(prompt, filename):
    payload = {
        "prompt": f"{prompt}, cinematic, dramatic lighting, news broadcast style, 8k",
        "negative_prompt": "blurry, low quality, text, watermark",
        "width": 768, "height": 1344,
        "steps": 20, "cfg_scale": 7
    }
    r = requests.post(f"{DRAWTHINGS_API}/sdapi/v1/txt2img", json=payload)
    img_data = r.json()["images"][0]
    with open(filename, "wb") as f:
        f.write(base64.b64decode(img_data))
    print(f"Image saved: {filename}")

def generate_voice(text, filename):
    k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
    samples, rate = k.create(text, voice="af_bella", speed=1.05, lang="en-us")
    sf.write(filename, samples, rate)
    print(f"Voice saved: {filename}")

def process_script(script_file, output_folder):
    os.makedirs(output_folder, exist_ok=True)
    with open(script_file) as f:
        script = f.read()
    sentences = [s.strip() for s in script.split(".") if len(s.strip()) > 10]
    for i, sentence in enumerate(sentences[:6]):
        generate_image(sentence, f"{output_folder}/frame_{i+1:02d}.png")
    generate_voice(script, f"{output_folder}/voiceover.wav")
    print("All assets ready!")

if __name__ == "__main__":
    process_script("script_artificial_intelligence.txt", "reel_output")
