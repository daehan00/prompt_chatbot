import os
import json
from google.generativeai.client import configure
from google.generativeai.generative_models import GenerativeModel
from dotenv import load_dotenv
from typing import Dict, List, Any

# 환경변수 로드
load_dotenv()

class PromptChatbot:
    def __init__(self):
        self.conversation_context = {}
        self.required_info = {}
        self.task_type = None
        self.is_complete = False
        self.model = self._initialize_model()
        
    def _initialize_model(self):
        """Gemini 모델 초기화"""
        try:
            api_key = os.getenv("GOOGLE_API_KEY")
            model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            if not api_key:
                return None
            configure(api_key=api_key)
            return GenerativeModel(model_name)
        except Exception as e:
            print(f"모델 초기화 실패: {e}")
            return None

    def analyze_initial_request(self, user_input: str) -> Dict[str, Any]:
        """사용자의 초기 요구사항을 분석하여 작업 유형과 필요한 정보를 파악"""
        prompt = f"""
        사용자의 요구사항을 분석해주세요: "{user_input}"
        
        다음 JSON 형태로 응답해주세요:
        {{
            "task_type": "작업 유형 (예: 블로그 글쓰기, 코딩, 이메일 작성, 분석 등)",
            "task_description": "작업에 대한 간단한 설명",
            "required_info": [
                {{
                    "category": "정보 카테고리",
                    "question": "사용자에게 물어볼 구체적인 질문",
                    "importance": "high/medium/low"
                }}
            ]
        }}
        
        개발 프로젝트의 경우, 다음과 같은 추가 정보를 수집해주세요:
        - 사용하려는 프로그래밍 언어 또는 프레임워크
        - 프로젝트의 주요 기능 또는 목표
        - 예상되는 사용자 수 또는 규모
        - 배포 환경 (예: 클라우드, 온프레미스 등)
        
        갯수의 제한 없이 사용자가 제공한 프롬프트에 근거하여 질문을 생성해주세요.
        """
        
        try:
            if not self.model:
                return self._get_default_analysis()
            
            response = self.model.generate_content(prompt)
            # JSON 형태의 응답에서 코드 블록 제거
            text = response.text.strip()
            if text.startswith('```json'):
                text = text[7:]
            if text.endswith('```'):
                text = text[:-3]
            
            result = json.loads(text.strip())
            return result
        except Exception as e:
            print(f"분석 중 오류 발생: {e}")
            return self._get_default_analysis()
    
    def _get_default_analysis(self):
        """기본 분석 결과 반환"""
        return {
            "task_type": "일반 작업",
            "task_description": "사용자의 요구사항을 처리하는 작업",
            "required_info": [
                {
                    "category": "목적",
                    "question": "이 작업의 주요 목적이나 목표는 무엇인가요?",
                    "importance": "high"
                },
                {
                    "category": "대상",
                    "question": "결과물의 대상 독자나 사용자는 누구인가요?",
                    "importance": "high"
                },
                {
                    "category": "스타일",
                    "question": "어떤 톤앤매너나 스타일을 원하시나요?",
                    "importance": "medium"
                }
            ]
        }
    
    def generate_follow_up_questions(self) -> List[str]:
        """아직 수집되지 않은 중요한 정보에 대한 후속 질문 생성"""
        unanswered_info = [info for info in self.required_info.get('required_info', []) 
                          if info['category'] not in self.conversation_context]
        
        if not unanswered_info:
            return []
        
        # 중요도가 높은 것부터 질문
        unanswered_info.sort(key=lambda x: {'high': 3, 'medium': 2, 'low': 1}[x['importance']], reverse=True)
        
        return [info['question'] for info in unanswered_info[:3]]  # 최대 3개까지
    
    def update_context(self, question: str, answer: str):
        """사용자의 답변을 바탕으로 컨텍스트 업데이트"""
        # 질문에 해당하는 카테고리 찾기
        for info in self.required_info.get('required_info', []):
            if info['question'] == question:
                self.conversation_context[info['category']] = answer
                break
    
    def is_information_sufficient(self) -> bool:
        """충분한 정보가 수집되었는지 판단"""
        high_priority_info = [info for info in self.required_info.get('required_info', []) 
                             if info['importance'] == 'high']
        
        collected_high_priority = sum(1 for info in high_priority_info 
                                     if info['category'] in self.conversation_context)
        
        # 모든 높은 우선순위 정보가 수집되었거나, 전체 정보의 70% 이상이 수집되었으면 충분
        total_info = len(self.required_info.get('required_info', []))
        collected_info = len(self.conversation_context)
        
        return (collected_high_priority == len(high_priority_info)) or (collected_info / max(total_info, 1) >= 0.7)
    
    def generate_final_prompt(self) -> str:
        """수집된 정보를 바탕으로 최종 프롬프트 생성"""
        if not self.model:
            return "모델을 초기화할 수 없어 프롬프트를 생성할 수 없습니다. API 키를 확인해주세요."
        
        context_summary = "\n".join([f"- {key}: {value}" for key, value in self.conversation_context.items()])
        
        prompt = f"""
        다음 정보를 바탕으로 {self.task_type}를 위한 최적화된 프롬프트를 생성해주세요:
        
        작업 유형: {self.task_type}
        작업 설명: {self.required_info.get('task_description', '')}
        
        수집된 정보:
        {context_summary}
        
        생성할 프롬프트는 다음 조건을 만족해야 합니다:
        1. 명확하고 구체적이어야 함
        2. 실행 가능한 지시사항을 포함해야 함
        3. 예상되는 결과물의 형태를 명시해야 함
        4. 필요한 경우 제약사항이나 주의사항을 포함해야 함
        5. 한국어로 작성해야 함
        
        프롬프트 형식:
        [역할]: AI가 맡을 역할
        [작업]: 구체적인 작업 내용
        [조건]: 지켜야 할 조건들
        [결과물]: 기대하는 결과물의 형태
        
        최종 프롬프트를 명확하고 구체적으로 작성해주세요.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"프롬프트 생성 중 오류 발생: {e}")
            return f"""기본 프롬프트가 생성되었습니다:
            
**역할**: {self.task_type} 전문가
**작업**: {self.required_info.get('task_description', '사용자의 요구사항을 처리')}
**조건**: 
{context_summary}
**결과물**: 요구사항에 맞는 고품질의 결과물

위 조건을 바탕으로 {self.task_type}를 수행해주세요."""
