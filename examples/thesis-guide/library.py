import argparse
import asyncio
import os
from pathlib import Path
from urllib.parse import unquote, urlparse

from ingest import ROOT, Chunk
from retrieve import MODEL, Hit

DB = ROOT / "work" / "guide.lancedb"


def client_for(db: Path, *, write: bool = False):
    from reference_rag.client import ReferenceRAG
    from reference_rag.config.models import AppConfig

    config = AppConfig.model_validate({
        "embeddings": {"model": {"provider": "sentence-transformers",
                                 "name": os.getenv("RAG_EMBED_MODEL", MODEL), "vector_dim": 512}},
        "processing": {"chunker_type": "hierarchical",
                       "conversion_options": {"do_ocr": False, "do_table_structure": False}},
        "storage": {"data_dir": str(db.parent)},
    })
    if write:
        db.parent.mkdir(parents=True, exist_ok=True)
    return ReferenceRAG(db, create=write, read_only=not write, config=config)


async def search_library(db: Path, question: str, k: int = 3, *, expand: bool = True) -> list[Hit]:
    async with client_for(db) as rag:
        found = await rag.search(question, limit=k, search_type="hybrid", include_images=False)
        evidence = await rag.expand_context(found) if expand else found
        hits = []
        for item in evidence:
            if item.chunk_id:
                uri = item.document_uri or ""
                name = Path(unquote(urlparse(uri).path)).name
                chunk = Chunk(item.chunk_id, item.document_title or name or "文档",
                              " / ".join(item.headings or []), item.content,
                              tuple(item.page_numbers or []), uri)
                hits.append((chunk, item.score))
        return hits


async def run(args: argparse.Namespace) -> None:
    db = args.db.resolve()
    if args.command == "search":
        for c, _ in await search_library(db, args.question, expand=not args.raw):
            print(f"[{c.id}] {c.source} / {c.heading}  页码 {list(c.pages)}\n{c.text[:240]}\n")
        return
    if args.command == "import":
        async with client_for(db, write=True) as rag:
            for path in args.files:
                await rag.create_document_from_source(path.resolve(strict=True))
            print("库中文档数", len(await rag.list_documents()))
        return
    if not db.exists():
        raise SystemExit("请先运行 import 创建练习库。")
    async with client_for(db, write=args.command == "delete") as rag:
        if args.command == "delete":
            print("已删除" if await rag.delete_document(args.id) else "未找到文档")
        else:
            for doc in await rag.list_documents():
                print(doc.id, doc.title or "", doc.uri)


def main() -> None:
    parser = argparse.ArgumentParser(description="reference-rag 论文指南知识库")
    parser.add_argument("--db", type=Path, default=DB)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("import").add_argument("files", nargs="+", type=Path)
    sub.add_parser("list")
    sub.add_parser("delete").add_argument("id")
    search = sub.add_parser("search")
    search.add_argument("question")
    search.add_argument("--raw", action="store_true", help="只显示原始匹配片段")
    asyncio.run(run(parser.parse_args()))


if __name__ == "__main__":
    main()
