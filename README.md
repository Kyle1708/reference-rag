# reference-rag

中文论文指南问答项目。读者可以导入写作指南，询问“本科毕业论文应该选取多少个关键词？”，查看命中的原文，并沿着引用回到 PDF 对应页。

## 在本机试用

需要 Python 3.12 或以上版本。从仓库根目录启动示例：

```bash
python examples/thesis-guide/web_demo.py
```

打开 [论文指南问答](http://127.0.0.1:8766/)，输入“论文要写几个关键词？”，点击“查原文”。自带的中文 Markdown 示例可直接用 BM25 检索，无需下载模型。示例里的数量要求用于演示，实际要求以所导入的学校指南为准。

## 导入自己的 PDF

安装 [uv](https://docs.astral.sh/uv/) 后，在仓库根目录运行：

```bash
uv sync --locked --no-dev
uv run --no-dev python examples/thesis-guide/library.py import "你的论文指南.pdf"
uv run --no-dev python examples/thesis-guide/library.py search "本科毕业论文应该选取多少个关键词？" --raw
uv run --no-dev python examples/thesis-guide/web_demo.py --library
```

首次导入需要取得 Docling 与中文向量模型的权重。默认嵌入模型为 `BAAI/bge-small-zh-v1.5`，也可通过 `RAG_EMBED_MODEL` 指向它的本地目录。导入结果默认保存在 `examples/thesis-guide/work/guide.lancedb`。PDF 页码来自解析出的来源信息；Markdown 示例按章节定位。

网页上的“根据原文回答”使用 OpenAI 兼容的对话接口。设置 `RAG_CHAT_MODEL` 为服务提供的模型名；`RAG_BASE_URL` 默认为 `http://127.0.0.1:11434/v1`，远程服务还需设置 `RAG_API_KEY`。服务返回的片段编号和直接引文会与本轮检索结果核对。资料不足时，页面可显示“现有资料不足以回答这个问题”。

## 数据怎样流动

1. **入库**：Docling 把 PDF 解析成结构化文档。切块器收集正文、原文项引用和来源页码，嵌入模型为片段生成向量。
2. **检索**：LanceDB 同时支持全文和向量检索。混合模式用 RRF 合并两路名次，同一片段只返回一次。
3. **回答与引用**：论文指南示例从候选片段生成带引文的回答。底层还提供 Agent 问答、多轮对话、文档检查与 MCP 工具。

| 入口 | 内容 |
| --- | --- |
| [论文指南示例](examples/thesis-guide/) | 导入、混合检索、证据核对与轻量网页 |
| [RAG 核心](reference_rag_slim/reference_rag/) | 转换、切块、向量、存储、Agent 与引用 |
| [完整 Web 应用](app/README.md) | 聊天、知识库检查与导入任务 |
| [评测](evaluations/) | 检索与问答评估 |

## Python 客户端

```python
from reference_rag.client import ReferenceRAG
```

本地配置文件名为 `reference-rag.yaml`；已有配置可通过 `reference-rag --config <文件路径>` 选择。已有 LanceDB 文档库可继续按原路径打开。

## 代码来源

本项目基于 [上游 0.114.1 源码](https://github.com/ggozad/haiku.rag/tree/10753d7d781d49b65dd47d5e1632cb4da42487a3)，保留上游 [MIT 许可证](LICENSE) 和版权声明。本仓库的项目名与命令入口为 `reference-rag`，例如 `uv run --no-dev reference-rag --help`。
