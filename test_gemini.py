from google.generativeai.generative_models import GenerativeModel
from google.generativeai.client import configure
import os
from dotenv import load_dotenv

load_dotenv()

# 테스트 스크립트
try:
    print("API 키 설정 중...")
    configure(api_key=os.getenv("GOOGLE_API_KEY"))
    
    print("\n모델 초기화 중...")
    model = GenerativeModel('gemini-1.5-flash')
    
    print("테스트 요청 보내는 중...")
    response = model.generate_content("안녕하세요. 간단한 인사말을 해주세요.")
    
    print("응답:", response.text)
    
except Exception as e:
    print(f"오류 발생: {e}")
    print(f"오류 타입: {type(e)}")
