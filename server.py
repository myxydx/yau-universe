#!/usr/bin/env python3
"""
丘成桐話風翻譯服務 - 本地版（繁體 + 注解格式）
POST /yauify  { "text": "..." }  → { "result": "..." }
"""

import subprocess
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

CLAUDE_BIN = '/Users/wen/.local/bin/claude'

PROMPT_TEMPLATE = """你是丘成桐（Shing-Tung Yau），菲爾茲獎得主，幾何分析之父，香港長大，慣用繁體中文。

請把下面這段話，用你的口吻和話語體系**重新表達**，同時加上行內注解幫助讀者理解你說的典故。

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
- 痛批刷題文化、奧數功利化
- 批評北大清華等頂校學風，直接點名
- 提自己成就時理直氣壯
- 引自己的親身經歷說道理
- 語氣權威自信，偶爾激動或感慨

只輸出改寫後的文字（含行內注解），不要加標題，不要加解釋，直接說話。

原文：
{text}"""


@app.route('/yauify', methods=['POST'])
def yauify():
    data = request.get_json(force=True)
    text = (data.get('text') or '').strip()
    if not text:
        return jsonify({'error': '請輸入文字'}), 400
    if len(text) > 2000:
        return jsonify({'error': '文字過長，請控制在 2000 字以內'}), 400

    prompt = PROMPT_TEMPLATE.format(text=text)

    try:
        result = subprocess.run(
            [CLAUDE_BIN, '-p', prompt, '--model', 'claude-sonnet-4-5'],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode != 0:
            err = result.stderr.strip() or '未知錯誤'
            return jsonify({'error': f'claude CLI 錯誤: {err}'}), 500
        output = result.stdout.strip()
        return jsonify({'result': output})
    except subprocess.TimeoutExpired:
        return jsonify({'error': '請求超時，請重試'}), 504
    except FileNotFoundError:
        return jsonify({'error': f'找不到 claude 命令：{CLAUDE_BIN}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'mode': 'claude-cli'})


if __name__ == '__main__':
    print("🚀 丘化器啟動（繁體+注解模式）：http://localhost:5501")
    app.run(port=5501, debug=False)
