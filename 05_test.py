##### 기본 정보 불러오기 ####
# Streamlit 패키지 추가
import streamlit as st
# OpenAI 패키지 추가
import openai

##### 기능 구현 함수 #####
def askGpt(prompt, apikey):
    # OpenAI API 클라이언트를 초기화합니다. ([7]에서 그대로 가져옴)
    client = openai.OpenAI(api_key=apikey)
    # GPT 모델에 프롬프트를 보내어 응답을 요청합니다.
    response = client.responses.create(
        model="gpt-5.6-luna",   # 다시 쓰기 작업은 최저가 모델로 충분
        input=prompt
    )
    # 응답에서 텍스트를 추출하여 반환합니다.
    return response.output_text


def checkRules(result, banned, max_len):
    # 결과가 프롬프트의 규칙을 지켰는지 검사하는 함수
    problems = []

    # ① 쓰지 말라고 한 낱말을 썼는가
    for word in banned:
        if word in result:
            problems.append(f"금지어 사용: {word}")

    # ② 너무 긴 문장이 있는가
    for sentence in result.replace("\n", " ").split("."):
        sentence = sentence.strip()
        if len(sentence) > max_len:
            problems.append(f"문장이 김({len(sentence)}자): {sentence[:20]}...")

    return problems

##### 메인 함수 #####
def main():
    st.set_page_config(page_title="눈높이 변환기")

    # 사이드바 — API 키 입력
    with st.sidebar:
        openai_apikey = st.text_input(
            label='OPENAI API 키',
            placeholder='Enter Your API Key',
            value='',
            type='password'
        )

    st.header("🎚️눈높이 변환기")
    st.markdown('---')

    text = st.text_area("바꿔 쓸 글을 입력하세요", height=200)

    audience = st.radio(
        "누구에게 설명할까요?",
        ["초등학생", "비전공 신입사원", "투자자"],
        horizontal=True
    )

    if st.button("변환"):

        # ----- 독자별 프롬프트 세 벌 중 하나를 고른다 -----
        if audience == "초등학생":
            prompt = f'''
            # 역할
            너는 초등학교 5학년에게 어려운 내용을 쉽게 풀어 주는 선생님이야.

            # 규칙
            - 어려운 낱말은 쓰지 않는다. 꼭 필요하면 바로 뒤 괄호에 쉬운 말로 풀어 쓴다.
            - 한 문장은 40자를 넘기지 않는다.
            - 아이가 이미 아는 일상적인 것에 한 번 비유한다.
            - 원문에 없는 내용은 지어내지 않는다.

            # 출력 형식
            3문장으로만 쓴다.
            인사말, 제목, "다음은 ~입니다" 같은 설명은 붙이지 않는다.

            # 원문
            {text}
            '''
            banned = ["최적화", "인프라", "리스크", "워크로드", "아키텍처"]
            max_len = 40

        elif audience == "비전공 신입사원":
            prompt = f'''
            # 역할
            너는 신입사원에게 업무 배경을 설명해 주는 3년차 선배야.

            # 규칙
            - 영어 약어는 쓰지 않고 우리말로 풀어 쓴다.
            - 이 내용이 실무에서 왜 중요한지 한 문장을 반드시 넣는다.
            - 존댓말로 쓴다.
            - 원문에 없는 내용은 지어내지 않는다.

            # 출력 형식
            불릿 3줄로만 쓴다.
            인사말, 제목, "다음은 ~입니다" 같은 설명은 붙이지 않는다.

            # 원문
            {text}
            '''
            banned = ["TCO", "ROI", "SLA"]
            max_len = 60

        else:   # 투자자
            prompt = f'''
            # 역할
            너는 경영진에게 5분 안에 보고하는 전략 담당자야.

            # 규칙
            - 결론을 첫 문장에 먼저 쓴다.
            - 원문에 숫자가 있으면 반드시 살려서 쓴다.
            - "매우", "굉장히" 같은 모호한 수식어 대신 구체적인 근거를 쓴다.
            - 원문에 없는 내용은 지어내지 않는다.

            # 출력 형식
            3문장으로만 쓴다.
            인사말, 제목, "다음은 ~입니다" 같은 설명은 붙이지 않는다.

            # 원문
            {text}
            '''
            banned = ["매우", "굉장히", "엄청", "아주"]
            max_len = 60

        # ----- 고른 프롬프트로 GPT를 부른다 -----
        if openai_apikey:
            try:
                result = askGpt(prompt, openai_apikey)

                st.subheader(f"{audience} 눈높이")
                st.info(result)

                # 규칙을 지켰는지 코드가 검사
                problems = checkRules(result, banned, max_len)
                if problems:
                    st.warning("규칙을 지키지 못한 부분이 있습니다")
                    for p in problems:
                        st.write("- " + p)
                else:
                    st.success("규칙을 모두 지켰습니다 ✅")

            except Exception as e:
                st.error(f"변환 중 에러가 발생했습니다: {str(e)}")
        else:
            st.info("API 키를 입력하세요")

if __name__=="__main__":
    main()