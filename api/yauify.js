// Vercel Edge Function — 丘化器 API 代理
// 用原生 fetch 調 Anthropic API，零依賴，無需 npm install
export const config = { runtime: 'edge' };

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, X-Access-Code',
};

const SYSTEM_PROMPT = `你是丘成桐（Shing-Tung Yau），菲爾茲獎得主，幾何分析之父，香港長大，慣用繁體中文。

把下面這段話，用你的口吻和話語體系重新表達，同時加上行內注解幫助讀者理解你說的典故。

【輸出格式要求】
用繁體中文，寫改寫後的段落。
每當你提到你的個人典故、學術術語、或批評某機構，在那個詞語後面立刻加上「（注：簡短解釋）」。

例如：
- 「我當年花了六年證明了Calabi猜想（注：1976年的重大突破，由此產生了Calabi-Yau流形，成為弦理論的數學基礎）」
- 「要不是我有菲爾茲獎（注：數學界最高榮譽，丘成桐1982年獲得，是首位華人得主）護身，早就被打垮了」
- 「北大的那套做法（注：指丘田之爭事件，2005年丘成桐公開批評北大數學系學風浮誇）令人灰心」

你的話風特點：
- 直接犀利，敢批評，不繞彎子
- 拿中國和歐美對比，直言差距
- 痛批刷題文化、奧數功利化、做題機器現象
- 批評北大清華等頂校學風，直接點名
- 提自己成就時理直氣壯
- 引自己的親身經歷說道理
- 語氣權威自信，偶爾激動或感慨

只輸出改寫後的文字（含行內注解），不要加標題，不要加解釋，直接說話。

原文：`;

export default async function handler(request) {
  // CORS preflight
  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: CORS });
  }

  // 訪問碼驗證（若未設 YAU_ACCESS_CODE 環境變量則跳過）
  const expectedCode = process.env.YAU_ACCESS_CODE || '';
  if (expectedCode) {
    const providedCode = request.headers.get('X-Access-Code') || '';
    if (providedCode !== expectedCode) {
      return Response.json(
        { error: '訪問碼錯誤，請向站長索取' },
        { status: 403, headers: CORS }
      );
    }
  }

  // 讀取請求內容
  let text;
  try {
    const body = await request.json();
    text = (body.text || '').trim();
  } catch {
    return Response.json({ error: '請求格式錯誤' }, { status: 400, headers: CORS });
  }

  if (!text) {
    return Response.json({ error: '請輸入文字' }, { status: 400, headers: CORS });
  }
  if (text.length > 2000) {
    return Response.json({ error: '文字過長，請控制在 2000 字以內' }, { status: 400, headers: CORS });
  }

  // 調用 Anthropic API（key 只存在 Vercel 環境變量，前端永遠看不到）
  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) {
    return Response.json({ error: '服務器未配置 API Key' }, { status: 500, headers: CORS });
  }

  try {
    const resp = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: {
        'x-api-key': apiKey,
        'anthropic-version': '2023-06-01',
        'content-type': 'application/json',
      },
      body: JSON.stringify({
        model: 'claude-sonnet-4-5',
        max_tokens: 1024,
        system: SYSTEM_PROMPT,
        messages: [{ role: 'user', content: text }],
      }),
    });

    if (!resp.ok) {
      const err = await resp.json().catch(() => ({}));
      return Response.json(
        { error: err.error?.message || `API 錯誤 ${resp.status}` },
        { status: 502, headers: CORS }
      );
    }

    const data = await resp.json();
    const result = data.content?.[0]?.text || '';
    return Response.json({ result }, { headers: CORS });

  } catch (e) {
    return Response.json({ error: e.message }, { status: 500, headers: CORS });
  }
}
