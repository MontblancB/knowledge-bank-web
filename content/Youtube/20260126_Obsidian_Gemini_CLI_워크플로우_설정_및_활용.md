---
title: 'My Obsidian And Gemini CLI Workflow'
short_title: "Obsidian_Gemini_CLI_워크플로우_설정_및_활용"
date: 2026-01-26 15:54:54
source: https://youtube.com/watch?v=JGwFsyyewYc&si=jS8DctOrgTKJHy8d
source_type: youtube
content_category: tutorial
language: en
tags: [obsidian, gemini_cli, 개인_지식_관리, workflow, ai_agent, obsidian_plugin, 자동화, terminal]
saved_via: telegram
---

# My Obsidian And Gemini CLI Workflow

> 📹 **YouTube 영상** | 🏷️ Tutorial

**출처**: [My Obsidian And Gemini CLI Workflow](https://youtube.com/watch?v=JGwFsyyewYc&si=jS8DctOrgTKJHy8d)
**저장 날짜**: 2026년 01월 26일
**자막 언어**: en

---

## 개요

이 튜토리얼은 Obsidian과 Gemini CLI를 결합하여 개인적인 지식 관리 시스템을 구축하는 방법을 안내합니다. Obsidian의 기능을 활용하여 AI 에이전트(Gemini CLI)를 효율적으로 통합하고, 정보 구성 및 일상 업무 자동화를 위한 구조화된 워크플로우를 구축하는 것을 목표로 합니다. 특히, Gemini CLI의 'skills' 기능을 활용하여 Obsidian과 AI 에이전트 간의 상호작용을 표준화하고 확장 가능한 시스템을 구축하는 데 중점을 둡니다.

## 사전 준비사항

*   Obsidian 설치 및 기본적인 사용법 숙지
*   Gemini CLI 설치 및 구성
*   터미널 사용 경험 (심볼릭 링크 생성 등)
*   Obsidian 플러그인 설치 및 사용 경험 (Terminal, Templater, Calendar)
*   Git 사용 경험 (선택 사항, 백업 및 버전 관리에 유용)

## 단계별 가이드

### 1. Obsidian 볼트(Vault) 초기 설정

-   **내용**: 새로운 Obsidian 볼트 생성 및 이름 지정 (예: coding with ADHD).
-   **주의사항**: 볼트 위치를 신중하게 선택하고, 필요에 따라 Git으로 초기화하여 백업 및 버전 관리 준비.

### 2. 필수 플러그인 설치 및 설정

-   **내용**: Obsidian에서 커뮤니티 플러그인 사용을 허용하고, Terminal, Templater, Calendar 플러그인을 설치하고 활성화합니다.
-   **주의사항**: Terminal 플러그인은 'integrated' 옵션을 선택하여 Obsidian 내에서 터미널 명령어를 실행할 수 있도록 설정합니다.

### 3. Gemini CLI를 이용한 폴더 구조 생성

-   **내용**: Terminal 플러그인을 사용하여 Gemini CLI를 실행하고, 소프트웨어 엔지니어를 위한 폴더 구조를 생성하는 프롬프트를 입력합니다. (프롬프트는 영상 설명 참조)
-   **주의사항**: Gemini CLI가 볼트에 접근할 수 있도록 권한을 부여합니다. 생성된 'archive' 폴더를 'system'으로 이름을 변경하고, 'attachments' 폴더를 그 안에 생성하여 파일을 정리합니다.

### 4. Gemini CLI 초기화

-   **내용**: Terminal에서 `/init` 명령어를 실행하여 Gemini CLI를 볼트에 초기화합니다.
-   **주의사항**: `gemini.md` 파일이 생성되는 것을 확인합니다. 이 파일은 Gemini의 '메모리' 역할을 하며, 볼트 내의 규칙 및 컨벤션을 AI에게 알려주는 데 사용됩니다.

### 5. 첨부 파일 폴더 설정

-   **내용**: Obsidian 설정에서 첨부 파일의 기본 저장 위치를 'attachments' 폴더로 설정합니다.
-   **주의사항**: 이렇게 하면 Obsidian에 추가하는 모든 파일이 자동으로 'attachments' 폴더로 이동하여 볼트의 루트 폴더를 깔끔하게 유지할 수 있습니다.

### 6. Daily Notes 플러그인 설정

-   **내용**: Daily Notes 플러그인 설정을 조정하여 Daily Notes 템플릿을 자동으로 적용하고, Daily Notes를 지정된 폴더에 저장하도록 설정합니다.
-   **주의사항**: 템플릿 경로는 Templater 플러그인에서 생성된 템플릿을 사용하도록 설정합니다.

### 7. Gemini 설정 파일 접근을 위한 심볼릭 링크 생성

-   **내용**: Gemini 설정을 수정하기 위해 `agents` 폴더를 `system`폴더 안에 생성하고, `gemini` 폴더를 `agents`폴더로 옮긴 다음, 루트 폴더에서 `agents/gemini` 폴더를 가리키는 심볼릭 링크를 생성합니다.
-   **주의사항**: 터미널 명령어를 사용하여 심볼릭 링크를 올바르게 생성해야 합니다. 이렇게 하면 Gemini 설정 파일에 Obsidian 내에서 접근하고 수정할 수 있습니다.

### 8. Skills(기술) 설정 및 활용

-   **내용**: Gemini CLI의 'skills' 기능을 사용하여 Obsidian과 AI 에이전트 간의 상호작용을 표준화합니다.  예를 들어, "Obsidian Daily Journal"이라는 스킬을 생성하여 Gemini가 일일 저널에 접근하고 상호 작용할 수 있도록 합니다.
-   **주의사항**: skills 디렉토리를 다른 에이전트에서도 사용할 수 있도록 공유 디렉토리로 관리하면 효율적입니다.

## 핵심 포인트

*   **자동화**: Templater 플러그인을 사용하여 Daily Notes 생성을 자동화하고, Gemini CLI를 통해 폴더 구조를 자동 생성하여 시간을 절약합니다.
*   **표준화**: Gemini CLI의 'skills' 기능을 활용하여 AI 에이전트와 Obsidian 간의 상호작용을 표준화하고, 일관된 워크플로우를 구축합니다.
*   **구조화**: 폴더 구조를 체계적으로 관리하고, 첨부 파일을 별도의 폴더에 저장하여 볼트를 깔끔하게 유지합니다.
*   **확장성**: 'agents' 폴더를 통해 다양한 AI 에이전트를 통합할 수 있도록 설계하여, 시스템의 확장성을 확보합니다.
*   **통합**: Obsidian과 Gemini CLI를 긴밀하게 통합하여, AI 기능을 Obsidian 내에서 원활하게 사용할 수 있도록 합니다.

## 실전 활용

*   소프트웨어 개발 프로젝트 관리: Gemini CLI를 사용하여 프로젝트 구조를 생성하고, Daily Notes를 통해 진행 상황을 추적합니다.
*   개인 지식 관리 시스템 구축: Obsidian과 Gemini CLI를 활용하여 연구 자료를 정리하고, 아이디어를 발전시키며, 장기적인 학습 목표를 관리합니다.
*   일상 업무 자동화: Gemini CLI의 'skills' 기능을 활용하여 반복적인 작업을 자동화하고, 생산성을 향상시킵니다.

## 추가 리소스

*   Anthropic Skills Documentation: [https://example.com/anthropic-skills](https://example.com/anthropic-skills) (실제 링크로 대체)
*   Obsidian 공식 문서: [https://help.obsidian.md/](https://help.obsidian.md/)
*   Gemini CLI 관련 문서: [https://example.com/gemini-cli-docs](https://example.com/gemini-cli-docs) (실제 링크로 대체)


---

## 📝 나의 메모

-

## 🔗 관련 링크

-

