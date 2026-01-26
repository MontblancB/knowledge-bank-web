#!/usr/bin/env python3
import os
import google.generativeai as genai

api_key = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=api_key)

print("🧪 Gemini 3 Flash Preview 테스트 중...")
model = genai.GenerativeModel('gemini-3-flash-preview')
response = model.generate_content("한국어로 '안녕하세요'라고 인사해주세요.")
print("\n✅ 응답:", response.text)
print("\n🎉 Gemini 3 Flash Preview가 정상 작동합니다!")
