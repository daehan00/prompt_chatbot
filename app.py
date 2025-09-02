import streamlit as st
import os
from llm_service import PromptChatbot

def main():
    st.set_page_config(
        page_title="프롬프트 작성 챗봇",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 프롬프트 작성 챗봇")
    st.markdown("""
    간단한 요구사항을 입력하면, 필요한 정보를 수집하여 최적화된 프롬프트를 생성해드립니다.
    
    **사용법:**
    1. 원하는 작업을 간단히 설명해주세요
    2. 챗봇의 질문에 답변해주세요
    3. 완성된 프롬프트를 받아보세요!
    """)
    
    # API 키 확인
    if not os.getenv("GOOGLE_API_KEY"):
        st.error("⚠️ Google API 키가 설정되지 않았습니다. .env 파일을 확인해주세요.")
        st.stop()
    
    # 세션 상태 초기화
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = PromptChatbot()
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'current_questions' not in st.session_state:
        st.session_state.current_questions = []
    if 'step' not in st.session_state:
        st.session_state.step = 'initial'
    
    chatbot = st.session_state.chatbot
    
    # 사이드바에 현재 상태 표시
    with st.sidebar:
        st.header("📊 진행 상황")
        if chatbot.task_type:
            st.write(f"**작업 유형:** {chatbot.task_type}")
        if chatbot.conversation_context:
            st.write("**수집된 정보:**")
            for key, value in chatbot.conversation_context.items():
                st.write(f"- {key}: {value}")
        
        if st.button("🔄 새로 시작"):
            st.session_state.chatbot = PromptChatbot()
            st.session_state.conversation_history = []
            st.session_state.current_questions = []
            st.session_state.step = 'initial'
            st.rerun()
    
    # 대화 히스토리 표시
    for msg in st.session_state.conversation_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    
    # 단계별 처리
    if st.session_state.step == 'initial':
        # 초기 요구사항 입력
        if prompt := st.chat_input("어떤 작업을 위한 프롬프트가 필요하신가요? 간단히 설명해주세요."):
            # 사용자 메시지 추가
            st.session_state.conversation_history.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.write(prompt)
            
            # 요구사항 분석
            with st.chat_message("assistant"):
                with st.spinner("요구사항을 분석하고 있습니다..."):
                    analysis = chatbot.analyze_initial_request(prompt)
                    chatbot.required_info = analysis
                    chatbot.task_type = analysis.get('task_type')
                    
                    response = f"**{analysis.get('task_type')}** 작업을 위한 프롬프트를 만들어드리겠습니다!\n\n"
                    response += f"{analysis.get('task_description', '')}\n\n"
                    response += "더 정확한 프롬프트를 만들기 위해 몇 가지 질문을 드리겠습니다."
                    
                    st.write(response)
                    st.session_state.conversation_history.append({"role": "assistant", "content": response})
            
            # 다음 단계로 이동
            st.session_state.step = 'questions'
            st.session_state.current_questions = chatbot.generate_follow_up_questions()
            st.rerun()
    
    elif st.session_state.step == 'questions':
        # 후속 질문 단계
        if st.session_state.current_questions:
            current_question = st.session_state.current_questions[0]
            
            # 질문 표시 (아직 표시되지 않았으면)
            if not st.session_state.conversation_history or st.session_state.conversation_history[-1]["content"] != current_question:
                with st.chat_message("assistant"):
                    st.write(current_question)
                st.session_state.conversation_history.append({"role": "assistant", "content": current_question})
            
            # 사용자 답변 입력
            if answer := st.chat_input("답변을 입력해주세요..."):
                # 사용자 답변 추가
                st.session_state.conversation_history.append({"role": "user", "content": answer})
                
                with st.chat_message("user"):
                    st.write(answer)
                
                # 컨텍스트 업데이트
                chatbot.update_context(current_question, answer)
                
                # 현재 질문 제거
                st.session_state.current_questions.pop(0)
                
                # 충분한 정보가 수집되었는지 확인
                if chatbot.is_information_sufficient() or not st.session_state.current_questions:
                    st.session_state.step = 'final'
                    st.rerun()
                else:
                    st.rerun()
        else:
            # 질문이 더 없으면 최종 단계로
            st.session_state.step = 'final'
            st.rerun()
    
    elif st.session_state.step == 'final':
        # 최종 프롬프트 생성
        if not chatbot.is_complete:
            with st.chat_message("assistant"):
                with st.spinner("최적화된 프롬프트를 생성하고 있습니다..."):
                    final_prompt = chatbot.generate_final_prompt()
                    
                    response = "✅ **최적화된 프롬프트가 완성되었습니다!**\n\n"
                    response += "아래 프롬프트를 복사해서 ChatGPT, Claude, Gemini 등 원하는 AI 모델에 사용하세요.\n\n"
                    response += "---\n\n"
                    response += final_prompt
                    response += "\n\n---\n\n"
                    response += "💡 **팁**: 프롬프트를 사용할 때 구체적인 예시나 추가 요구사항을 함께 제공하면 더 좋은 결과를 얻을 수 있습니다!"

                    
                    st.write(response)
                    st.session_state.conversation_history.append({"role": "assistant", "content": response})
                    
                    # 프롬프트 복사 영역
                    st.subheader("📋 생성된 프롬프트")
                    st.code(final_prompt, language="text")
                    
                    # 다운로드 버튼 추가
                    st.download_button(
                        label="📥 프롬프트 텍스트 파일로 다운로드",
                        data=final_prompt,
                        file_name=f"{chatbot.task_type}_prompt.txt",
                        mime="text/plain"
                    )
                    
            chatbot.is_complete = True

if __name__ == "__main__":
    main()
