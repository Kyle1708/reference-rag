try:
    from reference_rag.inspector.app import run_inspector
except ImportError as e:
    raise ImportError(
        "textual is not installed. Please install it with `pip install 'reference-rag-slim[tui]'` or use the full reference-rag package."
    ) from e

__all__ = ["run_inspector"]
