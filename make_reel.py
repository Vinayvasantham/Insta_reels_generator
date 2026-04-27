# import os, base64, subprocess, requests, pickle
# from newsdataapi import NewsDataApiClient
# from kokoro_onnx import Kokoro
# import soundfile as sf
# import ollama
# from datetime import datetime
# from PIL import Image, ImageDraw
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from googleapiclient.discovery import build
# from googleapiclient.http import MediaFileUpload

# # ─── CONFIG ───────────────────────────────────────────────
# NEWSDATA_API_KEY = "pub_f8391cd7d40c433f85793505b97f460e"
# KOKORO_MODEL     = "kokoro-v1.0.onnx"
# KOKORO_VOICES    = "voices-v1.0.bin"
# VOICE            = "am_adam"
# VOICE_SPEED      = 0.88
# DRAWTHINGS_URL   = "http://127.0.0.1:7888/sdapi/v1/txt2img"
# DRIVE_FOLDER     = "Reels"
# # ──────────────────────────────────────────────────────────

# OUT = f"reels/{datetime.now().strftime('%Y%m%d_%H%M')}"
# os.makedirs(OUT, exist_ok=True)

# # 1. Fetch trending news
# print("Fetching trending news...")
# all_articles = []
# categories = ["technology", "science", "business", "world"]
# api = NewsDataApiClient(apikey=NEWSDATA_API_KEY)
# for cat in categories:
#     try:
#         response = api.latest_api(language="en", category=cat, size=3)
#         all_articles.extend(response.get("results", []))
#     except Exception as e:
#         print(f"  Skipping {cat}: {e}")

# if not all_articles:
#     print("No articles found, check your API key")
#     exit()

# # 2. Filter for best story
# print(f"Found {len(all_articles)} articles, filtering...")

# REJECT_KEYWORDS = [
#     "vs ", "review", "comparison", "best phone", "smartphone", "specs",
#     "price", "launch", "unboxing", "hands on", "first look", "gaming",
#     "youtuber", "influencer", "creator", "streamer", "tiktok", "instagram",
#     "celebrity", "actor", "actress", "movie", "series", "ott", "netflix",
#     "cricket", "ipl", "football", "sports", "match", "score", "team",
#     "recipe", "fashion", "style", "beauty", "makeup", "diet", "fitness",
#     "deals", "discount", "sale", "offer", "coupon", "buy", "purchase"
# ]

# filtered_articles = []
# for article in all_articles:
#     if not any(kw in article['title'].lower() for kw in REJECT_KEYWORDS):
#         filtered_articles.append(article)

# print(f"  After keyword filter: {len(filtered_articles)} articles remain")
# if not filtered_articles:
#     print("No suitable articles — try again later")
#     exit()

# headlines_list = "\n".join([f"{i+1}. {a['title']}" for i, a in enumerate(filtered_articles[:10])])
# print(f"\nFiltered headlines:\n{headlines_list}\n")

# filter_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""You are a strict editor for a serious global news channel like BBC or Reuters.

# ONLY pick a story if it is about:
# - Artificial Intelligence or major tech company decisions (Google, Apple, Microsoft, Meta, OpenAI)
# - Scientific discovery or space exploration
# - Global economy, stock market crash, major policy change
# - Geopolitical event, war, diplomatic crisis
# - Climate or environmental disaster
# - Major government decision affecting millions

# IMMEDIATELY REJECT anything about:
# - Phone specs, reviews, comparisons
# - Gadget launches or unboxings
# - YouTube, TikTok, Instagram creators
# - Sports, cricket, movies, OTT shows
# - Shopping deals or product prices
# - Local celebrity gossip

# If NO story qualifies, reply: 0
# Otherwise reply with ONLY the number. Nothing else.

# Headlines:
# {headlines_list}"""}])

# try:
#     raw = filter_res['message']['content'].strip()
#     num = ''.join(filter(str.isdigit, raw.split()[0]))
#     pick = int(num) - 1
#     if pick < 0 or pick >= len(filtered_articles):
#         print("No qualifying story found — try again later.")
#         exit()
# except Exception as e:
#     print(f"Filter error: {e}")
#     exit()

# story       = filtered_articles[pick]
# title       = story["title"]
# description = story.get("description") or story.get("content") or title
# source      = story.get("source_id", "News")

# print(f"\nSelected: {title}")
# print(f"Source:   {source}")
# with open(f"{OUT}/headline.txt", "w") as f:
#     f.write(f"{title}\nSource: {source}")

# # 3. Generate script — NO length limit, explain fully
# print("\nGenerating script...")
# script_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""You are a scriptwriter for a global news Instagram Reels channel called Events of Globe.

# Write a complete voiceover script about this news story.

# Headline: {title}
# Details: {description}

# RULES:
# - Natural conversational speech — no bullet points, no numbers, no headers
# - Start with a strong hook that makes people stop scrolling
# - Explain the full story clearly — what happened, why it matters, what comes next
# - Cover every important detail from the story — do not cut short
# - Use simple language anyone can understand
# - End EXACTLY with this sentence: "Follow Events of Globe for daily news that matters — and comment TOP TEN to get today's full news PDF in your DMs."
# - Do NOT write "Here's the script" or any preamble
# - Write ONLY the voiceover text, nothing else

# The script can be as long as needed to fully explain the story."""}])

# script = script_res['message']['content'].strip()
# for unwanted in ["Here's the script:", "Script:", "Here is the script:", "Voiceover:", '"']:
#     if script.startswith(unwanted):
#         script = script[len(unwanted):].strip()

# with open(f"{OUT}/script.txt", "w") as f:
#     f.write(script)
# print(f"\nScript:\n{script}\n")

# # 4. Split script into sentences for image matching
# print("Splitting script into scenes...")
# import re

# # Split on sentence boundaries
# raw_sentences = re.split(r'(?<=[.!?])\s+', script.strip())
# sentences = [s.strip() for s in raw_sentences if len(s.strip()) > 10]
# print(f"  {len(sentences)} sentences → generating {len(sentences)} matched images")

# # 5. Generate image prompt for EACH sentence — context matched
# print("Generating image prompts...")
# prompts_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""You are a professional image prompt writer for AI image generation.

# The following are sentences from a news voiceover script. For EACH sentence, write ONE image prompt that visually matches what is being said in that specific sentence.

# News context: {title}

# Sentences:
# {chr(10).join([f"{i+1}. {s}" for i, s in enumerate(sentences)])}

# Rules for each prompt:
# - Match the SPECIFIC sentence meaning — not just the general topic
# - Describe a visual scene with location, lighting, mood, objects or people
# - Photorealistic — like a news photograph
# - No text or words in the image
# - One prompt per line, no numbering, no bullets

# Output ONLY {len(sentences)} prompts, one per line, in the same order as the sentences."""}])

# raw_prompts   = prompts_res['message']['content'].strip().split('\n')
# image_prompts = [p.strip() for p in raw_prompts if len(p.strip()) > 15]

# # Ensure we have exactly one prompt per sentence
# while len(image_prompts) < len(sentences):
#     image_prompts.append(f"cinematic dramatic news scene, {title}, photorealistic, 4k")
# image_prompts = image_prompts[:len(sentences)]

# print("Image prompts:")
# for i, p in enumerate(image_prompts):
#     print(f"  {i+1}. {p[:80]}...")

# # 6. Generate images — one per sentence
# print(f"\nGenerating {len(sentences)} images...")
# generated_frames = []

# for i, prompt in enumerate(image_prompts):
#     frame_path = f"{OUT}/frame_{i+1:02d}.png"
#     full_prompt = f"RAW photo, {prompt}, photorealistic, DSLR photography, dramatic lighting, sharp focus, 8k uhd, news editorial"
#     negative    = "cartoon, anime, painting, blurry, watermark, text, logo, low quality, CGI, illustration, drawing, nsfw, explicit"
#     payload = {
#         "prompt":          full_prompt,
#         "negative_prompt": negative,
#         "width":           768,
#         "height":          1344,
#         "steps":           25,
#         "cfg_scale":       6,
#         "sampler_name":    "DPM++ 2M Karras"
#     }
#     try:
#         r = requests.post(DRAWTHINGS_URL, json=payload, timeout=180)
#         r.raise_for_status()
#         img_data = r.json().get("images", [])
#         if img_data:
#             with open(frame_path, "wb") as f:
#                 f.write(base64.b64decode(img_data[0]))
#             print(f"  Image {i+1}/{len(sentences)} done")
#         else:
#             raise ValueError("No image in response")
#     except Exception as e:
#         print(f"  Image {i+1} failed ({e}) — placeholder")
#         img  = Image.new('RGB', (768, 1344), color=(10, 10, 35))
#         draw = ImageDraw.Draw(img)
#         draw.text((384, 672), prompt[:60], fill=(220, 220, 255), anchor='mm')
#         img.save(frame_path)
#     generated_frames.append(frame_path)

# print("Images ready")

# # 7. Generate voiceover
# print("Generating voiceover...")
# k = Kokoro(KOKORO_MODEL, KOKORO_VOICES)
# samples, rate = k.create(script, voice=VOICE, speed=VOICE_SPEED, lang="en-us")
# sf.write(f"{OUT}/voice.wav", samples, rate)

# # Get actual audio duration
# audio_duration = len(samples) / rate
# print(f"Voice ready — duration: {audio_duration:.1f}s")

# # 8. Calculate per-frame duration based on audio length
# num_frames     = len(generated_frames)
# frame_duration = audio_duration / num_frames
# print(f"Video: {num_frames} frames × {frame_duration:.1f}s each = {audio_duration:.1f}s total")

# # 9. Assemble video — dynamic framerate matched to audio
# print("Assembling video...")

# # FFmpeg framerate is 1/duration_per_frame
# # e.g. if each frame shows for 4.5s, framerate = 1/4.5
# framerate_str = f"1/{frame_duration:.3f}"

# subprocess.run([
#     "ffmpeg", "-y",
#     "-framerate", framerate_str,
#     "-pattern_type", "glob", "-i", f"{OUT}/frame_*.png",
#     "-i", f"{OUT}/voice.wav",
#     "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
#     "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
#     "-shortest",
#     "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
#     f"{OUT}/reel_final.mp4"
# ], check=True)
# print(f"Video assembled — {audio_duration:.1f}s, {num_frames} scenes")

# # 10. Auto-generate Instagram caption
# print("\nGenerating Instagram caption...")
# caption_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""Write an Instagram Reel caption for this news story.

# Story: {title}
# Hook: {sentences[0] if sentences else script[:100]}

# Rules:
# - Line 1: Shocking hook under 100 chars (no emoji yet)
# - Line 2: blank
# - Line 3: One sentence expanding the hook
# - Line 4: blank
# - Line 5: Comment TOP10 for today's full news PDF in your DMs! 📰
# - Line 6: Follow @eventsofglobe for daily news that matters 🌍
# - Output ONLY the caption, no preamble or explanation"""}])

# caption = caption_res['message']['content'].strip()
# with open(f"{OUT}/caption.txt", "w") as f:
#     f.write(caption)
# print(f"\n--- CAPTION ---\n{caption}\n--- END ---")

# # 11. Upload to Google Drive
# print("\nUploading to Google Drive...")

# def get_drive_service():
#     SCOPES = ['https://www.googleapis.com/auth/drive.file']
#     creds  = None
#     if os.path.exists("token.pickle"):
#         with open("token.pickle", "rb") as f:
#             creds = pickle.load(f)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow  = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
#             creds = flow.run_local_server(port=0)
#         with open("token.pickle", "wb") as f:
#             pickle.dump(creds, f)
#     return build("drive", "v3", credentials=creds)

# def get_or_create_folder(service, name):
#     q   = f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
#     res = service.files().list(q=q, fields="files(id)").execute()
#     fls = res.get("files", [])
#     if fls:
#         return fls[0]["id"]
#     folder = service.files().create(
#         body={"name": name, "mimeType": "application/vnd.google-apps.folder"},
#         fields="id"
#     ).execute()
#     print(f"  Created Drive folder: {name}")
#     return folder["id"]

# def upload_file(service, path, folder_id, mime="video/mp4"):
#     name  = os.path.basename(path)
#     size  = os.path.getsize(path)
#     print(f"  Uploading {name} ({size/1024/1024:.1f} MB)...")
#     media = MediaFileUpload(path, mimetype=mime, resumable=True, chunksize=5*1024*1024)
#     req   = service.files().create(
#         body={"name": name, "parents": [folder_id]},
#         media_body=media,
#         fields="id,webViewLink"
#     )
#     res = None
#     while res is None:
#         status, res = req.next_chunk()
#         if status:
#             print(f"  Progress: {int(status.progress()*100)}%", end="\r")
#     print()
#     return res.get("id"), res.get("webViewLink")

# try:
#     service   = get_drive_service()
#     folder_id = get_or_create_folder(service, DRIVE_FOLDER)

#     # Upload video
#     vid_id, vid_link = upload_file(service, f"{OUT}/reel_final.mp4", folder_id)

#     # Upload caption
#     upload_file(service, f"{OUT}/caption.txt",  folder_id, "text/plain")
#     upload_file(service, f"{OUT}/headline.txt", folder_id, "text/plain")
#     upload_file(service, f"{OUT}/script.txt",   folder_id, "text/plain")

#     with open(f"{OUT}/drive_link.txt", "w") as f:
#         f.write(f"Video: {vid_link}\nFile ID: {vid_id}\n")

#     print(f"\n  Uploaded! Drive link:")
#     print(f"  {vid_link}")
#     subprocess.run(["open", vid_link])

# except FileNotFoundError:
#     print("  credentials.json not found — skipping Drive upload")
#     print("  Set up Google Cloud credentials to enable auto-upload")
# except Exception as e:
#     print(f"  Drive upload failed: {e}")

# print(f"\nALL DONE!")
# print(f"Story:    {title}")
# print(f"Duration: {audio_duration:.1f}s | Scenes: {num_frames}")
# print(f"Local:    {OUT}/reel_final.mp4")
# print(f"Caption:  {OUT}/caption.txt")
# EOF

# import os, base64, subprocess, requests, pickle
# from newsdataapi import NewsDataApiClient
# from kokoro_onnx import Kokoro
# import soundfile as sf
# import ollama
# from datetime import datetime
# from PIL import Image, ImageDraw
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from googleapiclient.discovery import build
# from googleapiclient.http import MediaFileUpload

# # ─── CONFIG ───────────────────────────────────────────────
# NEWSDATA_API_KEY = "pub_f8391cd7d40c433f85793505b97f460e"
# KOKORO_MODEL     = "kokoro-v1.0.onnx"
# KOKORO_VOICES    = "voices-v1.0.bin"
# VOICE            = "am_adam"
# VOICE_SPEED      = 0.88
# DRAWTHINGS_URL   = "http://127.0.0.1:7888/sdapi/v1/txt2img"
# DRIVE_FOLDER     = "Reels"
# # ──────────────────────────────────────────────────────────

# OUT = f"reels/{datetime.now().strftime('%Y%m%d_%H%M')}"
# os.makedirs(OUT, exist_ok=True)

# # 1. Fetch trending news
# print("Fetching trending news...")
# all_articles = []
# categories = ["technology", "science", "business", "world"]
# api = NewsDataApiClient(apikey=NEWSDATA_API_KEY)
# for cat in categories:
#     try:
#         response = api.latest_api(
#             language="en",
#             category=cat,
#             size=3
#         )
#         all_articles.extend(response.get("results", []))
#     except Exception as e:
#         print(f"  Skipping {cat}: {e}")

# if not all_articles:
#     print("No articles found, check your API key")
#     exit()

# # 2. Filter for best story
# print(f"Found {len(all_articles)} articles, filtering...")

# REJECT_KEYWORDS = [
#     "vs ", "review", "comparison", "best phone", "smartphone", "specs",
#     "price", "launch", "unboxing", "hands on", "first look", "gaming",
#     "youtuber", "influencer", "creator", "streamer", "tiktok", "instagram",
#     "celebrity", "actor", "actress", "movie", "series", "ott", "netflix",
#     "cricket", "ipl", "football", "sports", "match", "score", "team",
#     "recipe", "fashion", "style", "beauty", "makeup", "diet", "fitness",
#     "deals", "discount", "sale", "offer", "coupon", "buy", "purchase"
# ]

# filtered_articles = []
# for article in all_articles:
#     title_lower = article['title'].lower()
#     if not any(kw in title_lower for kw in REJECT_KEYWORDS):
#         filtered_articles.append(article)

# print(f"  After keyword filter: {len(filtered_articles)} articles remain")

# if not filtered_articles:
#     print("No suitable articles after filtering — try again later")
#     exit()

# headlines_list = "\n".join([f"{i+1}. {a['title']}" for i, a in enumerate(filtered_articles[:10])])
# print(f"\nFiltered headlines:\n{headlines_list}\n")

# filter_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""You are a strict editor for a serious global news channel like BBC or Reuters.

# ONLY pick a story if it is about:
# - Artificial Intelligence or major tech company decisions (Google, Apple, Microsoft, Meta, OpenAI)
# - Scientific discovery or space exploration
# - Global economy, stock market crash, major policy change
# - Geopolitical event, war, diplomatic crisis
# - Climate or environmental disaster
# - Major government decision affecting millions

# IMMEDIATELY REJECT anything about:
# - Phone specs, reviews, comparisons
# - Gadget launches or unboxings
# - YouTube, TikTok, Instagram creators
# - Sports, cricket, movies, OTT shows
# - Shopping deals or product prices
# - Local celebrity gossip

# If NO story qualifies, reply: 0
# Otherwise reply with ONLY the number. Nothing else.

# Headlines:
# {headlines_list}"""}])

# try:
#     raw = filter_res['message']['content'].strip()
#     num = ''.join(filter(str.isdigit, raw.split()[0]))
#     pick = int(num) - 1
#     if pick < 0 or pick >= len(filtered_articles):
#         print("No qualifying story found today — try again in a few hours.")
#         exit()
# except Exception as e:
#     print(f"Filter error: {e} — exiting")
#     exit()

# story = filtered_articles[pick]
# title = story["title"]
# description = story.get("description") or story.get("content") or title
# source = story.get("source_id", "News")

# print(f"\nSelected: {title}")
# print(f"Source: {source}")
# with open(f"{OUT}/headline.txt", "w") as f:
#     f.write(f"{title}\nSource: {source}")

# # 3. Generate script
# print("\nGenerating script...")
# script_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""Write a 30-second Instagram Reel voiceover script about this news.

# Headline: {title}
# Details: {description}

# STRICT RULES:
# - Write as NATURAL SPEECH — no numbers, no bullet points, no headers
# - Start with a shocking one-sentence hook
# - Explain what happened in 2-3 simple sentences
# - End with: "Follow events of globe for daily news that matters and Comment TOP ten for today's full news PDF in your DMs."
# - Under 100 words total
# - Tone: like a friend telling you shocking news
# - Output ONLY the script, no preamble"""}])

# script = script_res['message']['content'].strip()
# for unwanted in ["Here's the script:", "Script:", "Here is the script:", "Voiceover:", '"']:
#     if script.startswith(unwanted):
#         script = script[len(unwanted):].strip()

# with open(f"{OUT}/script.txt", "w") as f:
#     f.write(script)
# print(f"\nScript:\n{script}\n")

# # 4. Generate image prompts
# print("Generating image prompts...")
# prompts_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
#     'content': f"""You are a professional image prompt writer for AI image generation.

# Based on this news story, write exactly 6 image prompts that visually represent the story.

# News: {title}
# Details: {description}

# Rules:
# - Describe a VISUAL SCENE — no text, no words in the image
# - Specific location, lighting, mood, objects
# - Photorealistic — like a news photograph
# - Each prompt on its own line
# - No numbering, no bullets
# - Different angles: wide shot, close up, detail, reaction, context, aftermath

# Output ONLY 6 prompts, one per line."""}])

# raw_prompts = prompts_res['message']['content'].strip().split('\n')
# image_prompts = [p.strip() for p in raw_prompts if len(p.strip()) > 20][:6]
# while len(image_prompts) < 6:
#     image_prompts.append(f"dramatic cinematic news scene, {title}, photorealistic, 4k")

# print("Image prompts:")
# for i, p in enumerate(image_prompts):
#     print(f"  {i+1}. {p}")

# # 5. Generate images
# print("\nGenerating images...")
# for i, prompt in enumerate(image_prompts):
#     full_prompt = f"RAW photo, {prompt}, photorealistic, DSLR photography, dramatic lighting, sharp focus, 8k uhd, news editorial"
#     negative = "cartoon, anime, painting, blurry, watermark, text, logo, low quality, CGI, illustration, drawing, lolicon, nsfw, explicit"
#     payload = {
#         "prompt": full_prompt,
#         "negative_prompt": negative,
#         "width": 768, "height": 1344,
#         "steps": 25, "cfg_scale": 6,
#         "sampler_name": "DPM++ 2M Karras"
#     }
#     try:
#         r = requests.post(DRAWTHINGS_URL, json=payload, timeout=180)
#         r.raise_for_status()
#         img_data = r.json().get("images", [])
#         if img_data:
#             with open(f"{OUT}/frame_{i+1:02d}.png", "wb") as f:
#                 f.write(base64.b64decode(img_data[0]))
#             print(f"  Image {i+1}/6 done")
#         else:
#             raise ValueError("No image in response")
#     except Exception as e:
#         print(f"  Image {i+1}/6 failed — placeholder")
#         img = Image.new('RGB', (768, 1344), color=(10, 10, 35))
#         draw = ImageDraw.Draw(img)
#         draw.text((384, 672), prompt[:60], fill=(220, 220, 255), anchor='mm')
#         img.save(f"{OUT}/frame_{i+1:02d}.png")

# print("Images ready")

# # 6. Voiceover
# print("Generating voiceover...")
# k = Kokoro(KOKORO_MODEL, KOKORO_VOICES)
# samples, rate = k.create(script, voice=VOICE, speed=VOICE_SPEED, lang="en-us")
# sf.write(f"{OUT}/voice.wav", samples, rate)
# print("Voice ready")

# # 7. Assemble video
# print("Assembling video...")
# subprocess.run([
#     "ffmpeg", "-y",
#     "-framerate", "1/5",
#     "-pattern_type", "glob", "-i", f"{OUT}/frame_*.png",
#     "-i", f"{OUT}/voice.wav",
#     "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
#     "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
#     "-shortest",
#     "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
#     f"{OUT}/reel_final.mp4"
# ], check=True)
# print("Video assembled")

# # 8. Upload to Google Drive
# print("\nUploading to Google Drive...")

# def get_drive_service():
#     SCOPES = ['https://www.googleapis.com/auth/drive.file']
#     creds = None
#     if os.path.exists("token.pickle"):
#         with open("token.pickle", "rb") as f:
#             creds = pickle.load(f)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
#             creds = flow.run_local_server(port=0)
#         with open("token.pickle", "wb") as f:
#             pickle.dump(creds, f)
#     return build("drive", "v3", credentials=creds)

# def get_or_create_folder(service, name):
#     q = f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
#     res = service.files().list(q=q, fields="files(id)").execute()
#     files = res.get("files", [])
#     if files:
#         return files[0]["id"]
#     meta = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
#     folder = service.files().create(body=meta, fields="id").execute()
#     print(f"  Created Drive folder: {name}")
#     return folder["id"]

# def upload_file(service, file_path, folder_id, mimetype="video/mp4"):
#     name = os.path.basename(file_path)
#     size = os.path.getsize(file_path)
#     print(f"  Uploading {name} ({size/1024/1024:.1f} MB)...")
#     meta  = {"name": name, "parents": [folder_id]}
#     media = MediaFileUpload(file_path, mimetype=mimetype, resumable=True, chunksize=5*1024*1024)
#     req   = service.files().create(body=meta, media_body=media, fields="id,webViewLink")
#     res   = None
#     while res is None:
#         status, res = req.next_chunk()
#         if status:
#             print(f"  Progress: {int(status.progress()*100)}%", end="\r")
#     print()
#     return res.get("id"), res.get("webViewLink")

# try:
#     service   = get_drive_service()
#     folder_id = get_or_create_folder(service, DRIVE_FOLDER)

#     # Upload video
#     file_id, link = upload_file(service, f"{OUT}/reel_final.mp4", folder_id)

#     # Upload script as reference
#     upload_file(service, f"{OUT}/script.txt", folder_id, "text/plain")

#     # Upload headline as reference
#     upload_file(service, f"{OUT}/headline.txt", folder_id, "text/plain")

#     # Save link locally
#     with open(f"{OUT}/drive_link.txt", "w") as f:
#         f.write(f"Video: {link}\nFile ID: {file_id}\n")

#     print(f"\n  Uploaded! View on Drive:")
#     print(f"  {link}")
#     subprocess.run(["open", link])

# except FileNotFoundError:
#     print("  credentials.json not found!")
#     print("  Follow these steps:")
#     print("  1. Go to https://console.cloud.google.com")
#     print("  2. Create project → Enable Drive API")
#     print("  3. Create OAuth credentials → Desktop App")
#     print("  4. Download JSON → save as credentials.json here")
# except Exception as e:
#     print(f"  Drive upload failed: {e}")


import os, base64, subprocess, requests, pickle
from newsdataapi import NewsDataApiClient
from kokoro_onnx import Kokoro
import soundfile as sf
import ollama, re
from datetime import datetime
from PIL import Image, ImageDraw
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# ─── CONFIG ───────────────────────────────────────────────
NEWSDATA_API_KEY = "pub_f8391cd7d40c433f85793505b97f460e"
KOKORO_MODEL     = "kokoro-v1.0.onnx"
KOKORO_VOICES    = "voices-v1.0.bin"
VOICE            = "am_adam"
VOICE_SPEED      = 0.88
DRAWTHINGS_URL   = "http://127.0.0.1:7888/sdapi/v1/txt2img"
DRIVE_FOLDER     = "Reels"
END_NOTE         = "Follow Events of Globe for daily news that matters — and comment TOP TEN to get today's full news PDF in your DMs."
TARGET_MIN_SECS  = 30
TARGET_MAX_SECS  = 40
# ──────────────────────────────────────────────────────────

OUT = f"reels/{datetime.now().strftime('%Y%m%d_%H%M')}"
os.makedirs(OUT, exist_ok=True)

# 1. Fetch trending news
print("Fetching trending news...")
all_articles = []
categories = ["technology", "science", "business", "world"]
api = NewsDataApiClient(apikey=NEWSDATA_API_KEY)
for cat in categories:
    try:
        response = api.latest_api(language="en", category=cat, size=3)
        all_articles.extend(response.get("results", []))
    except Exception as e:
        print(f"  Skipping {cat}: {e}")

if not all_articles:
    print("No articles found, check your API key")
    exit()

# 2. Filter for best story
print(f"Found {len(all_articles)} articles, filtering...")

REJECT_KEYWORDS = [
    "vs ", "review", "comparison", "best phone", "smartphone", "specs",
    "price", "launch", "unboxing", "hands on", "first look", "gaming",
    "youtuber", "influencer", "creator", "streamer", "tiktok", "instagram",
    "celebrity", "actor", "actress", "movie", "series", "ott", "netflix",
    "cricket", "ipl", "football", "sports", "match", "score", "team",
    "recipe", "fashion", "style", "beauty", "makeup", "diet", "fitness",
    "deals", "discount", "sale", "offer", "coupon", "buy", "purchase"
]

filtered_articles = []
for article in all_articles:
    if not any(kw in article['title'].lower() for kw in REJECT_KEYWORDS):
        filtered_articles.append(article)

print(f"  After keyword filter: {len(filtered_articles)} articles remain")
if not filtered_articles:
    print("No suitable articles — try again later")
    exit()

headlines_list = "\n".join([f"{i+1}. {a['title']}" for i, a in enumerate(filtered_articles[:10])])
print(f"\nFiltered headlines:\n{headlines_list}\n")

filter_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
    'content': f"""You are a strict editor for a serious global news channel like BBC or Reuters.

ONLY pick a story if it is about:
- Artificial Intelligence or major tech company decisions (Google, Apple, Microsoft, Meta, OpenAI)
- Scientific discovery or space exploration
- Global economy, stock market crash, major policy change
- Geopolitical event, war, diplomatic crisis
- Climate or environmental disaster
- Major government decision affecting millions

IMMEDIATELY REJECT anything about:
- Phone specs, reviews, comparisons
- Gadget launches or unboxings
- YouTube, TikTok, Instagram creators
- Sports, cricket, movies, OTT shows
- Shopping deals or product prices
- Local celebrity gossip

If NO story qualifies, reply: 0
Otherwise reply with ONLY the number. Nothing else.

Headlines:
{headlines_list}"""}])

try:
    raw = filter_res['message']['content'].strip()
    num = ''.join(filter(str.isdigit, raw.split()[0]))
    pick = int(num) - 1
    if pick < 0 or pick >= len(filtered_articles):
        print("No qualifying story found — try again later.")
        exit()
except Exception as e:
    print(f"Filter error: {e}")
    exit()

story       = filtered_articles[pick]
title       = story["title"]
description = story.get("description") or story.get("content") or title
source      = story.get("source_id", "News")

print(f"\nSelected: {title}")
print(f"Source:   {source}")
with open(f"{OUT}/headline.txt", "w") as f:
    f.write(f"{title}\nSource: {source}")

# 3. Generate script — targets 30-40 seconds
# At speed 0.88, Kokoro reads ~2.3 words/second
# 30s = ~69 words body, 40s = ~92 words body
# END_NOTE is ~28 words (~12 seconds)
# So body should be 57-80 words to land in 30-40s total

print("\nGenerating script...")
script_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
    'content': f"""You are a scriptwriter for a global news Instagram Reels channel called Events of Globe.

Write a voiceover script about this news story. The script MUST be spoken in 18-28 seconds 
(the ending note will add 12 more seconds to reach 30-40 seconds total).

Headline: {title}
Details: {description}

STRICT RULES:
- Natural conversational speech only — no bullet points, no numbers, no headers
- Start with a strong shocking hook (1 sentence)
- Explain what happened and why it matters (2-4 sentences)
- Body must be between 55 and 75 words total — count carefully
- Do NOT include any ending or CTA — that will be added separately
- Do NOT write "Here's the script" or any preamble
- Output ONLY the body script, nothing else

Count your words before outputting. Stay between 55-75 words."""}])

body_script = script_res['message']['content'].strip()
for unwanted in ["Here's the script:", "Script:", "Here is the script:", "Voiceover:", '"']:
    if body_script.startswith(unwanted):
        body_script = body_script[len(unwanted):].strip()

# Strip any accidental end notes the model may have added
for strip_phrase in ["Follow", "Comment", "Subscribe", "Like and"]:
    lines = body_script.split('\n')
    lines = [l for l in lines if not l.strip().startswith(strip_phrase)]
    body_script = '\n'.join(lines).strip()

# Append the fixed end note
full_script = f"{body_script}\n\n{END_NOTE}"

word_count = len(full_script.split())
print(f"\nScript ({word_count} words):\n{full_script}\n")

with open(f"{OUT}/script.txt", "w") as f:
    f.write(full_script)

# 4. Generate voiceover first to check duration
print("Generating voiceover...")
k = Kokoro(KOKORO_MODEL, KOKORO_VOICES)
samples, rate = k.create(full_script, voice=VOICE, speed=VOICE_SPEED, lang="en-us")
audio_duration = len(samples) / rate
print(f"  Voice duration: {audio_duration:.1f}s")

# Auto-adjust if too short or too long
attempts = 0
while (audio_duration < TARGET_MIN_SECS or audio_duration > TARGET_MAX_SECS) and attempts < 2:
    attempts += 1
    if audio_duration < TARGET_MIN_SECS:
        diff = TARGET_MIN_SECS - audio_duration
        extra_words = int(diff * 2.3) + 5
        print(f"  Too short by {diff:.1f}s — asking for {extra_words} more words...")
        expand_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
            'content': f"""This news script is too short. Add exactly {extra_words} more words to expand it.
Keep the same natural tone. Do not add an ending or CTA. Output ONLY the expanded body script.

Current script:
{body_script}

Expand it by adding more context, impact, or explanation. Output ONLY the new script."""}])
        body_script = expand_res['message']['content'].strip()

    elif audio_duration > TARGET_MAX_SECS:
        diff = audio_duration - TARGET_MAX_SECS
        remove_words = int(diff * 2.3) + 3
        print(f"  Too long by {diff:.1f}s — trimming {remove_words} words...")
        trim_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
            'content': f"""This news script is too long. Remove exactly {remove_words} words to shorten it.
Keep the hook and key facts. Do not add an ending or CTA. Output ONLY the trimmed body script.

Current script:
{body_script}

Trim it. Output ONLY the new script."""}])
        body_script = trim_res['message']['content'].strip()

    full_script = f"{body_script}\n\n{END_NOTE}"
    samples, rate = k.create(full_script, voice=VOICE, speed=VOICE_SPEED, lang="en-us")
    audio_duration = len(samples) / rate
    print(f"  Adjusted duration: {audio_duration:.1f}s")

sf.write(f"{OUT}/voice.wav", samples, rate)
print(f"Voice ready — final duration: {audio_duration:.1f}s")

with open(f"{OUT}/script.txt", "w") as f:
    f.write(full_script)

# 5. Split script into sentences for image matching
sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', full_script.strip()) if len(s.strip()) > 10]
print(f"\n{len(sentences)} sentences → {len(sentences)} matched images")

# 6. Generate image prompts — one per sentence
print("Generating image prompts...")
prompts_res = ollama.chat(model='llama3.1', messages=[{'role': 'user',
    'content': f"""You are a professional image prompt writer for AI image generation.

For EACH sentence below, write ONE image prompt that visually matches what is being said.

News context: {title}

Sentences:
{chr(10).join([f"{i+1}. {s}" for i, s in enumerate(sentences)])}

Rules:
- Match the SPECIFIC sentence — not just the general topic
- Describe a visual scene: location, lighting, mood, objects or people
- Photorealistic — like a news photograph
- No text or words in the image
- One prompt per line, no numbering, no bullets

Output ONLY {len(sentences)} prompts, one per line, same order as sentences."""}])

raw_prompts   = [p.strip() for p in prompts_res['message']['content'].strip().split('\n') if len(p.strip()) > 15]
image_prompts = raw_prompts[:len(sentences)]
while len(image_prompts) < len(sentences):
    image_prompts.append(f"dramatic cinematic news scene, {title}, photorealistic, 4k")

print("Image prompts:")
for i, p in enumerate(image_prompts):
    print(f"  {i+1}. {p[:80]}")

# 7. Generate images — one per sentence
print(f"\nGenerating {len(sentences)} images...")
for i, prompt in enumerate(image_prompts):
    frame_path  = f"{OUT}/frame_{i+1:02d}.png"
    full_prompt = f"RAW photo, {prompt}, photorealistic, DSLR photography, dramatic lighting, sharp focus, 8k uhd, news editorial"
    negative    = "cartoon, anime, painting, blurry, watermark, text, logo, low quality, CGI, illustration, drawing, nsfw, explicit"
    payload = {
        "prompt":          full_prompt,
        "negative_prompt": negative,
        "width":           768,
        "height":          1344,
        "steps":           25,
        "cfg_scale":       6,
        "sampler_name":    "DPM++ 2M Karras"
    }
    try:
        r = requests.post(DRAWTHINGS_URL, json=payload, timeout=180)
        r.raise_for_status()
        img_data = r.json().get("images", [])
        if img_data:
            with open(frame_path, "wb") as f:
                f.write(base64.b64decode(img_data[0]))
            print(f"  Image {i+1}/{len(sentences)} done")
        else:
            raise ValueError("No image in response")
    except Exception as e:
        print(f"  Image {i+1} failed ({e}) — placeholder")
        img  = Image.new('RGB', (768, 1344), color=(10, 10, 35))
        draw = ImageDraw.Draw(img)
        draw.text((384, 672), prompt[:60], fill=(220, 220, 255), anchor='mm')
        img.save(frame_path)

print("Images ready")

# 8. Assemble video — dynamic frame duration matched to audio
num_frames     = len(sentences)
frame_duration = audio_duration / num_frames
framerate_str  = f"1/{frame_duration:.3f}"

print(f"\nAssembling video: {num_frames} frames × {frame_duration:.1f}s = {audio_duration:.1f}s")
subprocess.run([
    "ffmpeg", "-y",
    "-framerate", framerate_str,
    "-pattern_type", "glob", "-i", f"{OUT}/frame_*.png",
    "-i", f"{OUT}/voice.wav",
    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
    "-shortest",
    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
    f"{OUT}/reel_final.mp4"
], check=True)
print("Video assembled ✓")

# 9. Upload to Google Drive
print("\nUploading to Google Drive...")
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    import pickle

    SCOPES = ['https://www.googleapis.com/auth/drive.file']
    creds  = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow  = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.pickle", "wb") as f:
            pickle.dump(creds, f)

    service = build("drive", "v3", credentials=creds)

    def get_or_create_folder(service, name):
        q   = f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        res = service.files().list(q=q, fields="files(id)").execute()
        fls = res.get("files", [])
        if fls:
            print(f"  Found folder: {name}")
            return fls[0]["id"]
        folder = service.files().create(
            body={"name": name, "mimeType": "application/vnd.google-apps.folder"},
            fields="id"
        ).execute()
        print(f"  Created folder: {name}")
        return folder["id"]

    def upload_file(service, path, folder_id, mime="video/mp4"):
        name = os.path.basename(path)
        size = os.path.getsize(path)
        print(f"  Uploading {name} ({size/1024/1024:.1f} MB)...")
        media = MediaFileUpload(
            path, mimetype=mime,
            resumable=True, chunksize=5*1024*1024
        )
        req = service.files().create(
            body={"name": name, "parents": [folder_id]},
            media_body=media,
            fields="id,webViewLink"
        )
        res = None
        while res is None:
            status, res = req.next_chunk()
            if status:
                print(f"  Progress: {int(status.progress()*100)}%", end="\r")
        print()
        return res.get("id"), res.get("webViewLink")

    folder_id = get_or_create_folder(service, DRIVE_FOLDER)

    # Meaningful filename: date + sanitised story title
    safe_title = re.sub(r'[^\w\s-]', '', title)   # remove special chars
    safe_title = re.sub(r'\s+', '_', safe_title)   # spaces to underscores
    safe_title = safe_title[:60]                    # max 60 chars
    date_str   = datetime.now().strftime('%Y%m%d_%H%M')
    video_name = f"{date_str}_{safe_title}.mp4"

    # Rename local file to meaningful name before uploading
    named_path = f"{OUT}/{video_name}"
    os.rename(f"{OUT}/reel_final.mp4", named_path)

    # Upload only the video — no txt files
    vid_id, vid_link = upload_file(service, named_path, folder_id)

    with open(f"{OUT}/drive_link.txt", "w") as f:
        f.write(f"Video: {vid_link}\nFile ID: {vid_id}\n")

    print(f"\n  Upload complete!")
    print(f"  File: {video_name}")
    print(f"  Drive link: {vid_link}")
    # subprocess.run(["open", vid_link])

except Exception as e:
    print(f"  Drive upload failed: {e}")
    print(f"  Video saved locally: {OUT}/reel_final.mp4")

print(f"\n{'='*50}")
print(f"ALL DONE!")
print(f"Story:    {title}")
print(f"Duration: {audio_duration:.1f}s  |  Scenes: {num_frames}")
print(f"Local:    {OUT}/{video_name}")
print(f"Drive:    {vid_link}")
print(f"{'='*50}")
