import argparse
import asyncio
from html import escape
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from answer import ask
from ingest import Chunk, load_chunks
from library import DB, search_library
from retrieve import Retriever

PAGE = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>reference-rag · 论文指南问答</title>
<style>body{max-width:50rem;margin:3rem auto;padding:0 1rem;font:17px/1.75 'Microsoft YaHei',sans-serif;color:#23332c}
input{box-sizing:border-box;width:100%;font:inherit;padding:.65rem}button{font:inherit;margin:.6rem .4rem .6rem 0}
article{border-top:1px solid #ccd4cf;padding:.6rem 0}small{color:#495d53}pre{white-space:pre-wrap}</style>
<main><h1>reference-rag · 论文指南问答</h1><form method="post"><label>你想查什么？
<input name="q" value="{question}" maxlength="1000" required></label>
<button name="action" value="search">查原文</button><button name="action" value="ask">根据原文回答</button>
</form>{result}</main></html>"""


def location(c: Chunk) -> str:
    pages = "，第 " + "、".join(map(str, c.pages)) + " 页" if c.pages else ""
    return escape(f"{c.source} / {c.heading}{pages}")


def make_app(db: Path | None):
    engine = None if db else Retriever(load_chunks())

    def app(environ, start_response):
        question = result = ""
        if environ["REQUEST_METHOD"] == "POST":
            size = int(environ.get("CONTENT_LENGTH") or 0)
            if size > 20000:
                start_response("413 Payload Too Large", [("Content-Type", "text/plain")])
                return [b"Request too large"]
            fields = parse_qs(environ["wsgi.input"].read(size).decode())
            question = fields.get("q", [""])[0].strip()[:1000]
            if question:
                try:
                    if db is None:
                        assert engine is not None
                        hits = engine.search(question, "bm25", 3)
                    else:
                        hits = asyncio.run(search_library(db, question))
                    if fields.get("action") == ["ask"]:
                        answer = ask(question, hits)
                        result = "<h2>回答</h2>"
                        if answer["status"] == "insufficient":
                            result += "<p>现有资料不足以回答这个问题。</p>"
                        for claim in answer.get("claims", []):
                            result += (f"<p>{escape(claim['fact'])} <small>[{escape(claim['id'])}]</small>"
                                       f"<br>原文：{escape(claim['quote'])}</p>")
                    result += "<h2>原文片段</h2>"
                    if not hits:
                        result += "<p>没有找到匹配的原文。</p>"
                    for c, _ in hits:
                        result += (f"<article><strong>{location(c)}</strong><br><small>{escape(c.id)}</small>"
                                   f"<pre>{escape(c.text)}</pre></article>")
                except (ValueError, OSError) as error:
                    result = f"<p>本次处理未完成。{escape(str(error))}</p>"
                except Exception as error:
                    result = f"<p>本次处理未完成。请检查模型服务和数据库。{escape(type(error).__name__)}</p>"
        before, _, after = PAGE.partition("{result}")
        body = before.replace("{question}", escape(question, quote=True)) + result + after
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [body.encode()]

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--library", action="store_true", help="使用持久化知识库")
    parser.add_argument("--db", type=Path, default=DB)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    with make_server("127.0.0.1", args.port, make_app(args.db if args.library else None)) as server:
        print(f"在浏览器中打开 http://127.0.0.1:{args.port}，按 Ctrl+C 停止。", flush=True)
        server.serve_forever()
