import pytest

from reference_rag.client import ReferenceRAG
from reference_rag.config.models import AppConfig
from reference_rag.sandbox import AnalysisContext, Sandbox


@pytest.fixture
async def sandbox(temp_db_path):
    """Create a Monty sandbox for testing."""
    async with ReferenceRAG(temp_db_path, create=True):
        config = AppConfig()
        context = AnalysisContext()
        return Sandbox(db_path=temp_db_path, config=config, context=context)
