"""
Vercel Serverless Function — 丘化器 API 代理
- ANTHROPIC_API_KEY  存在 Vercel 環境變量，前端永遠看不到
- YAU_ACCESS_CODE    可選：一個簡單訪問密碼，分享給朋友即可
  若未設置此變量，則所有人均可訪問（適合純私用）
"""

import json
import os
import anthropic
from http.server import BaseHTTPRequestHandler

SYSTEM_PROMPT = """你是丘成桐（Shing-Tung Yau），菲爾茲獎得主，幾何分析之父，香港長大，慣用繁體中文。

把下面這段話，用你的口吻和話語體系**重新表達**，同時加上行內注解幫助讀者理解你說的典故。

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

原文：
"""


def _json_response(status: int, data: dict) -> tuple:
    """Return (status, headers, body) tuple."""
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type, X-Access-Code",
        "Access-Control-Allow-Methods": "POST, OPTIONS",
    }
    return status, headers, body


class handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        pass  # 靜默日誌

    # ── CORS preflight ──
    def do_OPTIONS(self):
        status, headers, body = _json_response(200, {"ok": True})
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()

    # ── Main handler ──
    def do_POST(self):
        # 1. 訪問碼驗證（可選）
        expected_code = os.environ.get("YAU_ACCESS_CODE", "").strip()
        if expected_code:
            provided_code = self.headers.get("X-Access-Code", "").strip()
            if provided_code != expected_code:
                status, headers, body = _json_response(
                    403, {"error": "訪問碼錯誤，請向站長索取"}
                )
                self._write(status, headers, body)
                return

        # 2. 讀取請求體
        try:
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length)
            data = json.loads(raw)
        except Exception:
            status, headers, body = _json_response(400, {"error": "請求格式錯誤"})
            self._write(status, headers, body)
            return

        text = (data.get("text") or "").strip()
        if not text:
            status, headers, body = _json_response(400, {"error": "請輸入文字"})
            self._write(status, headers, body)
            return
        if len(text) > 2000:
            status, headers, body = _json_response(
                400, {"error": "文字過長，請控制在 2000 字以內"}
            )
            self._write(status, headers, body)
            return

        # 3. 呼叫 Claude API（key 從環境變量讀取，前端永遠看不到）
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key:
            status, headers, body = _json_response(
                500, {"error": "服務器未配置 API Key"}
            )
            self._write(status, headers, body)
            return

        try:
            client = anthropic.Anthropic(api_key=api_key)
            message = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": text}],
            )
            result = message.content[0].text
            status, headers, body = _json_response(200, {"result": result})
        except anthropic.AuthenticationError:
            status, headers, body = _json_response(
                500, {"error": "API Key 無效，請聯絡站長"}
            )
        except Exception as e:
            status, headers, body = _json_response(500, {"error": str(e)})

        self._write(status, headers, body)

    def _write(self, status, headers, body):
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)
