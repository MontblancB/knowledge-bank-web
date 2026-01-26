#!/usr/bin/env node
/**
 * YouTube Summary - Claude Code Skill
 *
 * YouTube 영상을 요약하고 Obsidian에 저장하는 Claude Agent
 */

import { query } from "@anthropic-ai/claude-agent-sdk";
import { config } from "dotenv";
import { existsSync } from "fs";
import { join } from "path";

// 환경변수 로드
config();

interface SummaryOptions {
  youtubeUrl: string;
  obsidianVault?: string;
  model?: string;
}

/**
 * YouTube 영상을 요약하고 Obsidian에 저장하는 메인 함수
 */
async function summarizeYouTubeVideo(options: SummaryOptions) {
  const { youtubeUrl, obsidianVault, model = "claude-sonnet-4-5-20250929" } = options;

  console.log("🎬 YouTube 요약 에이전트를 시작합니다...\n");
  console.log(`📹 URL: ${youtubeUrl}`);
  if (obsidianVault) {
    console.log(`📔 Obsidian Vault: ${obsidianVault}`);
  }
  console.log();

  // API 키 확인
  const googleApiKey = process.env.GOOGLE_API_KEY;
  if (!googleApiKey) {
    throw new Error(
      "GOOGLE_API_KEY 환경변수가 설정되지 않았습니다.\n" +
      "API 키 발급: https://aistudio.google.com/app/apikey"
    );
  }

  // ANTHROPIC_API_KEY는 Claude Agent SDK가 자동으로 사용
  // 별도 확인 불필요 (SDK가 처리함)

  // 시스템 프롬프트 (에이전트 지시사항)
  const systemPrompt = `
당신은 YouTube 영상 요약 전문가입니다. 다음 작업을 수행하세요:

1. **YouTube 자막 추출**
   - Python 스크립트를 사용하여 자막 추출
   - 한국어 또는 영어 자막 우선 (없으면 자동 생성 자막)

2. **Google Gemini로 내용 요약**
   - API 키: 환경변수 GOOGLE_API_KEY 사용
   - 모델: gemini-2.5-flash
   - 다음 형식으로 정리:
     * 개요: 동영상의 주제와 목적 요약 (2-3문장)
     * 주요 내용: 핵심 포인트를 구조화하여 정리
     * 핵심 요약: 가장 중요한 takeaway (3-5개)
     * 추가 노트: 특별히 주목할 만한 인사이트

3. **Markdown 파일 생성**
   - 위치: ./Youtube/YYYYMMDD_제목.md
   - 메타데이터 포함 (frontmatter):
     * title: 영상 제목
     * date: 정리 날짜
     * source: YouTube URL
     * tags: [youtube, notes]

4. **Obsidian Vault에 복사** (선택사항, 경로가 제공되면)

**중요:**
- youtube-transcript-api가 설치되지 않았다면 pip로 설치하세요
- google-generativeai가 설치되지 않았다면 pip로 설치하세요
- 오류가 발생하면 명확하게 설명하세요
- 완료 후 저장된 파일 경로를 알려주세요
`.trim();

  // 사용자 입력 (작업 대상)
  const userPrompt = `
YouTube URL: ${youtubeUrl}${obsidianVault ? `\nObsidian Vault 경로: ${obsidianVault}` : ''}
`.trim();

  try {
    let sessionId: string | undefined;
    let finalResult: string | undefined;

    // Claude 에이전트 실행
    for await (const message of query({
      prompt: userPrompt,
      options: {
        systemPrompt,
        model,
        allowedTools: [
          "Bash",          // pip install, Python 스크립트 실행
          "Write",         // 파일 생성
          "Read",          // 파일 읽기
        ],
        env: {
          ...process.env,
          GOOGLE_API_KEY: googleApiKey,
        },
        permissionMode: "acceptEdits",
        maxTurns: 20,
        maxBudgetUsd: 2.0,  // 비용 제한 ($2)
      }
    })) {
      // 세션 ID 캡처
      if (message.type === "system" && message.subtype === "init") {
        sessionId = message.session_id;
        console.log(`📝 세션 시작: ${sessionId}\n`);
      }

      // 어시스턴트 메시지 출력
      if (message.type === "assistant") {
        for (const content of message.message.content) {
          if (content.type === "text") {
            console.log(content.text);
          } else if (content.type === "tool_use") {
            console.log(`\n🔧 도구 사용: ${content.name}`);
          }
        }
      }

      // 최종 결과
      if (message.type === "result") {
        if (message.subtype === "success") {
          finalResult = message.result;
          console.log("\n" + "=".repeat(60));
          console.log("✅ 완료!");
          console.log("=".repeat(60));
          console.log(`\n${finalResult}\n`);
          console.log(`💰 비용: $${message.total_cost_usd.toFixed(4)}`);
          console.log(`⏱️  소요 시간: ${(message.duration_ms / 1000).toFixed(2)}초`);
          console.log(`🔄 턴 수: ${message.num_turns}`);
        } else {
          console.error("\n❌ 오류 발생:");
          if ("errors" in message) {
            message.errors.forEach((error) => console.error(`  - ${error}`));
          }
          process.exit(1);
        }
      }
    }

    return { sessionId, result: finalResult };
  } catch (error) {
    console.error("\n❌ 에이전트 실행 중 오류:", error);
    throw error;
  }
}

/**
 * CLI 인터페이스
 */
async function main() {
  const args = process.argv.slice(2);

  if (args.length === 0 || args.includes("--help") || args.includes("-h")) {
    console.log(`
YouTube Summary - Claude Code Skill

사용법:
  npm start <YouTube_URL> [Obsidian_Vault경로]

예제:
  npm start https://www.youtube.com/watch?v=VIDEO_ID
  npm start https://youtu.be/VIDEO_ID ~/Documents/Obsidian

환경변수:
  GOOGLE_API_KEY    - Google Gemini API 키 (필수)
  ANTHROPIC_API_KEY - Claude API 키 (필수)
  OBSIDIAN_VAULT    - 기본 Obsidian vault 경로 (선택)

API 키 발급:
  Google: https://aistudio.google.com/app/apikey
  Claude: https://console.anthropic.com/
    `);
    process.exit(0);
  }

  const youtubeUrl = args[0];
  const obsidianVault = args[1] || process.env.OBSIDIAN_VAULT;

  // URL 유효성 검사
  if (!youtubeUrl.includes("youtube.com") && !youtubeUrl.includes("youtu.be")) {
    console.error("❌ 유효하지 않은 YouTube URL입니다.");
    process.exit(1);
  }

  // Obsidian vault 경로 검증
  if (obsidianVault && !existsSync(obsidianVault)) {
    console.warn(`⚠️  경고: Obsidian vault 경로를 찾을 수 없습니다: ${obsidianVault}`);
    console.warn("   로컬 Youtube 폴더에만 저장됩니다.\n");
  }

  await summarizeYouTubeVideo({
    youtubeUrl,
    obsidianVault,
  });
}

// 프로그램 실행
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    console.error("Fatal error:", error);
    process.exit(1);
  });
}

export { summarizeYouTubeVideo };
