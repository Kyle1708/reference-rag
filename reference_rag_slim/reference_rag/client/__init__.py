from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from reference_rag.client.client import RebuildMode, ReferenceRAG, all_found
    from reference_rag.client.documents import DocumentImport
    from reference_rag.client.scope import DatabaseScope

_EXPORTS = {
    "DatabaseScope": "reference_rag.client.scope",
    "DocumentImport": "reference_rag.client.documents",
    "ReferenceRAG": "reference_rag.client.client",
    "RebuildMode": "reference_rag.client.client",
    "all_found": "reference_rag.client.client",
}

__all__ = list(_EXPORTS)


def __getattr__(name: str) -> Any:
    """Each export on first use only: reaching a sibling module (`scope`,
    `exceptions`) runs this package first, and must not cost lancedb and
    pydantic_ai."""
    if name in _EXPORTS:
        return getattr(import_module(_EXPORTS[name]), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
