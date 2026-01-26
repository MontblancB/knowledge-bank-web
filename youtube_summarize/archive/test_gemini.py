#!/usr/bin/env python3
"""
Gemini API 테스트 스크립트
"""

import os
import google.generativeai as genai

# API 키 설정
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("❌ GOOGLE_API_KEY 환경변수가 설정되지 않았습니다.")
    exit(1)

print(f"✅ API 키 확인: {api_key[:10]}...")

# Gemini 설정
genai.configure(api_key=api_key)

# 사용 가능한 모델 확인
print("\n📋 사용 가능한 Gemini 모델:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")

# gemini-1.5-flash 테스트
print("\n🧪 Gemini 1.5 Flash 테스트 중...")
model = genai.GenerativeModel('gemini-1.5-flash')

response = model.generate_content("안녕하세요! 간단하게 자기소개를 해주세요.")

print("\n✅ 응답:")
print(response.text)
print("\n🎉 Gemini API가 정상적으로 작동합니다!")
