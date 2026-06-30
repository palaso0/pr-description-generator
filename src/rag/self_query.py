from langchain.chains.query_constructor.base import AttributeInfo
from langchain.retrievers.self_query.base import SelfQueryRetriever
from langchain_openai import ChatOpenAI

from src.config import settings
from src.pipeline.vector_store import get_vector_store


METADATA_FIELD_INFO = [
    AttributeInfo(
        name="component",
        description="The software component or module (e.g., auth, payments, api)",
        type="string",
    ),
    AttributeInfo(
        name="type",
        description="The type of document (e.g., pr_example, technical_doc)",
        type="string",
    ),
    AttributeInfo(
        name="ticket",
        description="The Jira ticket key associated with this document",
        type="string",
    ),
    AttributeInfo(
        name="language",
        description="The programming language or format (e.g., python, markdown)",
        type="string",
    ),
]

DOCUMENT_CONTENT_DESCRIPTION = "Technical documentation and past PR descriptions for context"


def build_self_query_retriever(top_k: int = None):
    k = top_k or settings.top_k
    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )
    return SelfQueryRetriever.from_llm(
        llm=llm,
        vectorstore=get_vector_store(),
        document_contents=DOCUMENT_CONTENT_DESCRIPTION,
        metadata_field_info=METADATA_FIELD_INFO,
        search_kwargs={"k": k},
        enable_limit=True,
    )
