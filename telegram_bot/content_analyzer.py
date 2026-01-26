"""
콘텐츠 분석 및 제목 생성 헬퍼
"""
import re
from config import gemini_model

# config에서 초기화된 Gemini 모델 사용
model = gemini_model


def generate_smart_title(original_title, content_preview, content_type):
    """AI 기반 스마트 제목 생성 (40자 이내)"""

    prompt = f"""다음 {content_type} 콘텐츠의 제목을 핵심만 추출해서 **40자 이내**로 축약해주세요.

원본 제목: {original_title}
내용 미리보기: {content_preview[:500]}

**요구사항**:
1. 핵심 주제만 담기
2. 불필요한 수식어 제거
3. 한글/영문 혼용 가능
4. 띄어쓰기 포함 40자 이내 (필수!)
5. 파일명으로 사용되므로 특수문자 제거

**예시**:
- "ChatGPT 활용법: 개발자를 위한 10가지 팁과 실전 예제" → "ChatGPT_개발자_활용_10가지_팁"
- "React 19 릴리즈: 새로운 기능과 변경사항 완벽 가이드" → "React_19_새기능_가이드"
- "AI 에이전트로 테스트 자동화 하는 방법 (실전 예제)" → "AI_에이전트_테스트_자동화"

축약된 제목만 출력하세요 (설명 없이):"""

    try:
        response = model.generate_content(prompt)
        short_title = response.text.strip()

        # 안전하게 파일명 변환
        short_title = re.sub(r'[^\w가-힣\s-]', '', short_title)
        short_title = short_title.replace(' ', '_')

        # 40자 초과 시 자르기
        if len(short_title) > 40:
            short_title = short_title[:40]

        return short_title

    except Exception as e:
        # AI 실패 시 기본 방식 사용
        safe_title = re.sub(r'[^\w가-힣\s-]', '', original_title)
        safe_title = safe_title.replace(' ', '_')[:40]
        return safe_title


def detect_content_structure(text, url):
    """콘텐츠 성향 자동 감지"""

    prompt = f"""다음 콘텐츠의 성향을 분석해서 가장 적합한 카테고리를 선택하세요.

URL: {url}
내용 미리보기:
{text[:1000]}

**카테고리**:
1. tutorial - 단계별 가이드, How-to, 실습 중심
2. technical_article - 기술 블로그, 개발 관련 설명
3. news - 뉴스, 업데이트, 발표문
4. opinion - 의견, 에세이, 칼럼
5. reference - 문서, API 레퍼런스, 가이드
6. video_lecture - 강의, 교육 영상
7. general - 일반 웹페이지

**출력**: 카테고리 하나만 출력 (설명 없이, 예: tutorial)"""

    try:
        response = model.generate_content(prompt)
        category = response.text.strip().lower()

        valid_categories = [
            'tutorial', 'technical_article', 'news',
            'opinion', 'reference', 'video_lecture', 'general'
        ]

        if category in valid_categories:
            return category
        else:
            return 'general'

    except:
        return 'general'


def generate_smart_tags(title, content, content_type):
    """AI 기반 태그 자동 생성"""

    prompt = f"""다음 콘텐츠를 분석해서 적절한 태그 5-8개를 생성하세요.

제목: {title}
타입: {content_type}
내용:
{content[:2000]}

**태그 규칙**:
1. 주제, 기술, 카테고리, 목적 등을 포함
2. 영문은 소문자, 한글은 그대로
3. 띄어쓰기 대신 언더스코어 사용
4. 5-8개 사이

**출력 형식**: 쉼표로 구분 (예: python, ai, 튜토리얼, 개발, automation, gpt, 실전_예제)

태그만 출력하세요:"""

    try:
        response = model.generate_content(prompt)
        tags_text = response.text.strip()

        # 쉼표로 분리
        tags = [tag.strip() for tag in tags_text.split(',')]

        # 태그 정리
        tags = [re.sub(r'[^\w가-힣_-]', '', tag) for tag in tags]
        tags = [tag for tag in tags if tag]  # 빈 태그 제거

        return tags[:8]  # 최대 8개

    except:
        # 기본 태그
        return [content_type]


def get_structure_prompt(content_category, title, url, text):
    """콘텐츠 카테고리별 맞춤 프롬프트 생성 (Obsidian Callout 형식)"""

    prompts = {
        'tutorial': f"""다음 튜토리얼/가이드를 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (이 튜토리얼의 핵심을 1-2문장으로 요약)

---

## 📚 개요

(이 튜토리얼이 다루는 내용을 2-3문장으로)

---

## 🔧 사전 준비사항

> [!info] 필요한 것들
> - (필요한 지식)
> - (필요한 도구)
> - (환경 설정)

---

## 📝 단계별 가이드

### Step 1: 제목
> [!note] 핵심 내용
> - 내용
> - 주의사항

### Step 2: 제목
> [!note] 핵심 내용
> - 내용

(필요한 만큼 단계 추가)

---

## ⚡ 핵심 포인트

> [!tip] 꼭 기억할 것
> - (중요한 개념이나 팁 1)
> - (중요한 개념이나 팁 2)
> - (중요한 개념이나 팁 3)

---

## 🎯 실전 활용

> [!example] 적용 방법
> (실무에서 어떻게 적용할 수 있는지)

---

## ✅ 액션 아이템

> [!todo] 실천 목록
> - [ ] (실천할 항목 1)
> - [ ] (실천할 항목 2)
> - [ ] (실천할 항목 3)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (이 튜토리얼의 분야 전문가 관점에서, 이 내용의 실용성, 정확성, 최신성, 장단점 등을 평가하고 추가 인사이트 제공)
""",

        'technical_article': f"""다음 기술 블로그/아티클을 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (글의 핵심을 1-2문장으로 요약)

---

## 🎯 문제 정의

(다루는 문제나 배경을 설명)

---

## 💡 해결 방법

> [!note] 핵심 솔루션
> (제시하는 솔루션이나 접근법)

---

## 🔧 기술적 세부사항

> [!example]- 상세 내용 (펼쳐서 보기)
> (중요한 기술적 내용, 코드가 있다면 코드 블록으로)

---

## ⚖️ 장단점

> [!success] 장점
> - (장점 1)
> - (장점 2)

> [!failure] 한계
> - (한계 1)
> - (한계 2)

---

## 🎯 실무 적용

> [!tip] 적용 가이드
> (실제 프로젝트에 어떻게 적용할 수 있는지)

---

## ⚡ 핵심 Takeaway

> [!important] 꼭 기억할 것
> - (실용적인 인사이트 1)
> - (실용적인 인사이트 2)
> - (실용적인 인사이트 3)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (이 기술 분야 전문가 관점에서, 제시된 솔루션의 적합성, 확장성, 성능, 보안, 유지보수성 등을 평가하고 대안이나 개선점 제시)
""",

        'news': f"""다음 뉴스/업데이트를 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (핵심 내용을 1-2문장으로 요약)

---

## 📰 주요 사실

> [!info] 5W1H
> | 항목 | 내용 |
> |------|------|
> | 무엇이 (What) | |
> | 누가 (Who) | |
> | 언제 (When) | |
> | 어디서 (Where) | |
> | 왜 (Why) | |

---

## 📋 상세 내용

(중요한 세부사항을 설명)

---

## 🌊 영향 및 의미

> [!warning] 주목할 점
> (이 소식이 가지는 의미와 영향)

---

## 🔮 향후 전망

> [!tip] 예상되는 변화
> (예상되는 변화나 후속 조치)

---

## 📚 관련 맥락

> [!note] 배경 지식
> (배경 지식이나 연관된 이슈)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (해당 분야 전문가 관점에서, 이 뉴스의 중요성, 신뢰성, 파급효과, 숨겨진 의미 등을 분석하고 심층 인사이트 제공)
""",

        'opinion': f"""다음 의견/칼럼을 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (저자의 핵심 주장을 1-2문장으로)

---

## 💡 핵심 주장

(저자의 메인 주장을 설명)

---

## 📋 논거

> [!note] 근거 1
> (주장을 뒷받침하는 첫 번째 근거)

> [!note] 근거 2
> (주장을 뒷받침하는 두 번째 근거)

---

## ⚖️ 반론 및 대응

> [!warning] 반대 의견
> (반대 의견이나 한계점이 언급되었다면)

---

## 🎯 결론

> [!success] 저자의 결론
> (저자가 내리는 결론)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (해당 주제 분야 전문가 관점에서, 저자의 주장과 논거의 타당성, 논리적 허점, 편향성, 대안적 관점 등을 비판적으로 분석)
""",

        'video_lecture': f"""다음 영상 강의를 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (이 강의의 핵심을 1-2문장으로 요약)

---

## 📚 강의 개요

(이 강의가 다루는 내용 2-3문장)

---

## 🎯 학습 목표

> [!tip] 이 강의를 통해 배울 것
> - (학습 목표 1)
> - (학습 목표 2)
> - (학습 목표 3)

---

## 📝 주요 내용

### 파트 1: 제목

> [!note] 핵심 내용
> - 핵심 내용
> - 중요 개념

### 파트 2: 제목

> [!note] 핵심 내용
> - 핵심 내용
> - 중요 개념

(필요한 만큼 파트 추가)

---

## ⚡ 핵심 개념 정리

> [!important] 꼭 기억할 개념
> - (핵심 개념 1)
> - (핵심 개념 2)
> - (핵심 개념 3)

---

## 🔧 실습/예제

> [!example]- 코드 예시 (펼쳐서 보기)
> (소개된 예제나 실습이 있다면)

---

## ✅ 액션 아이템

> [!todo] 실천 목록
> - [ ] (강의를 듣고 실천할 것 1)
> - [ ] (강의를 듣고 실천할 것 2)
> - [ ] (강의를 듣고 실천할 것 3)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (해당 주제 분야 전문가 관점에서, 강의 내용의 정확성, 실무 적용 가능성, 난이도 적절성, 빠진 부분이나 추가 학습이 필요한 영역 제시)
""",

        'reference': f"""다음 레퍼런스/문서를 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (이 문서의 핵심을 1-2문장으로 요약)

---

## 📚 문서 개요

(이 문서의 목적과 범위)

---

## 📋 주요 섹션

### 섹션 1: 제목

> [!note] 핵심 내용
> (내용 요약)

### 섹션 2: 제목

> [!note] 핵심 내용
> (내용 요약)

---

## 🔧 핵심 API/기능

> [!info] 주요 기능
> - (주요 기능이나 API 1)
> - (주요 기능이나 API 2)

---

## 💻 사용 예제

> [!example]- 코드 예시 (펼쳐서 보기)
> (언급된 예제가 있다면 코드 블록으로)

---

## ⚠️ 주의사항

> [!warning] 주의할 점
> - (중요한 제약사항 1)
> - (주의점 2)

---

## 📌 빠른 참조

> [!tip] 자주 찾아볼 내용
> (자주 참조할 내용 정리)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (해당 기술 분야 전문가 관점에서, 이 API/도구의 장단점, Best Practice, 흔한 실수, 더 나은 활용법 등을 제시)
""",

        'general': f"""다음 웹페이지를 분석해서 Obsidian에 최적화된 요약을 작성하세요.

제목: {title}
URL: {url}

내용:
{text}

**다음 형식으로 정확히 작성** (Obsidian Callout 문법 사용):

> [!abstract] TL;DR
> (핵심 내용을 1-2문장으로 요약)

---

## 📋 주요 내용

(중요한 내용을 설명)

---

## ⚡ 핵심 포인트

> [!tip] 꼭 기억할 것
> - (실용적인 정보 1)
> - (실용적인 정보 2)
> - (실용적인 정보 3)

---

## 💬 전문가 의견

> [!quote] AI 분석
> (이 콘텐츠가 다루는 주제의 전문가 관점에서, 내용의 신뢰성, 유용성, 보완할 점 등을 평가)
"""
    }

    return prompts.get(content_category, prompts['general'])
