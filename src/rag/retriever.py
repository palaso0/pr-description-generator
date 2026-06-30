from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
from langchain_openai import ChatOpenAI
from langchain.schema import Document

from src.config import settings
from src.pipeline.vector_store import get_vector_store


def build_compression_retriever(top_k: int = None):
    k = top_k or settings.top_k
    base_retriever = get_vector_store().as_retriever(search_kwargs={"k": k})

    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )

    compressor = LLMChainExtractor.from_llm(llm)
    return ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=base_retriever,
    )


def retrieve_with_compression(query: str, top_k: int = None) -> list[Document]:
    retriever = build_compression_retriever(top_k)
    return retriever.invoke(query)
