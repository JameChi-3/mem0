"""本地 Mem0 添加、搜索、列表、删除接口
接口参考的是
https://docs.mem0.ai/api-reference/memory/add-memories
https://docs.mem0.ai/api-reference/memory/search-memories
https://docs.mem0.ai/api-reference/memory/get-memories
https://docs.mem0.ai/api-reference/memory/delete-memory
"""

import hashlib
import json
import logging
import os
import secrets
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import Annotated, Any, Literal, Self
from uuid import UUID, uuid4

from dotenv import load_dotenv
from fastapi import (
    BackgroundTasks,
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Request,
    status,
)
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from mem0 import Memory
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

load_dotenv()

logger = logging.getLogger(__name__)


MEM0_COFIG_FILE = os.environ.get("MEM0_OSS_CONFIG", "mem0_oss_config.json")
MEM0_COFIG_DEFAULT = {
    "llm": {
        "provider": "deepseek",
        "config": {
            "model": "deepseek-flash",
            "temperature": 0.2,
        },
    },
    "embedder": {
        "provider": "ollama",
        "config": {"model": "quentinz/bge-small-zh-v1.5:latest"},
    },
    "vector_store": {
        "provider": "chroma",
        "config": {
            "collection_name": "mem0_server",
            "path": "./db/chroma/mem0_mem.db",
        },
    },
    "history_db_path": "./db/history.db",
}


def load_mem0_config():
    # 配置文件路径相对于当前工作目录；不存在时使用默认配置。
    config_path = Path(MEM0_COFIG_FILE)
    if config_path.exists():
        with config_path.open(encoding="utf-8-sig") as config_file:
            cfg = json.load(config_file)
        if not isinstance(cfg, dict):
            raise ValueError(f"配置文件 {config_path} 的顶层必须是 JSON 对象")
        return cfg
    else:
        return MEM0_COFIG_DEFAULT


MEM0_CONFIG = load_mem0_config()

EntityId = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^\S+$")
]


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)
    name: EntityId | None = None

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message content must not be blank")
        return value


class AddMemoriesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    messages: list[Message] = Field(min_length=1)
    user_id: EntityId | None = None
    agent_id: EntityId | None = None
    app_id: EntityId | None = None
    run_id: EntityId | None = None
    metadata: dict[str, Any] | None = None
    infer: bool = True
    expiration_date: date | None = None
    custom_instructions: str | None = None
    agent_custom_instructions: str | None = None
    includes: str | None = None
    excludes: str | None = None
    # 本地未启用这些托管能力，只接受关闭值。
    immutable: Literal[False] = False
    enable_graph: Literal[False] = False
    temporal_reasoning: Literal[False] = False

    @field_validator("user_id", "agent_id", "app_id", "run_id")
    @classmethod
    def reject_wildcard_entity(cls, value: str | None) -> str | None:
        if value == "*":
            raise ValueError("Creation requires exact entity IDs, not wildcards")
        return value

    @field_validator("expiration_date", mode="before")
    @classmethod
    def validate_expiration_date(cls, value: Any) -> Any:
        if value is not None and (
            not isinstance(value, str)
            or len(value) != 10
            or date.fromisoformat(value).isoformat() != value
        ):
            raise ValueError("expiration_date must use YYYY-MM-DD format")
        return value

    @model_validator(mode="after")
    def require_entity(self) -> Self:
        if not any((self.user_id, self.agent_id, self.app_id, self.run_id)):
            raise ValueError(
                "At least one of user_id, agent_id, app_id, or run_id is required"
            )
        if self.agent_custom_instructions is not None and (
            self.agent_id is None or self.user_id is not None
        ):
            raise ValueError(
                "Local agent_custom_instructions requires agent_id without user_id"
            )
        if not self.infer and any(
            message.role == "system" for message in self.messages
        ):
            raise ValueError(
                "Local verbatim storage supports user/assistant messages only"
            )
        return self


class AddMemoriesResponse(BaseModel):
    event_id: str
    status: Literal["PENDING", "SUCCEEDED", "FAILED"]
    message: str | None = None
    results: list[dict[str, Any]] | None = None


ENTITY_KEYS = {"user_id", "agent_id", "app_id", "run_id"}
SEARCH_OPERATORS = {"eq", "ne", "in", "nin", "gt", "gte", "lt", "lte"}


def validate_search_filters(filters: dict[str, Any]) -> None:
    """校验本地 Chroma 支持的过滤子集，避免 SDK 静默改变过滤语义。"""

    def validate_leaf(leaf: dict[str, Any], *, nested: bool = False) -> None:
        if not leaf:
            raise ValueError("Filter conditions must not be empty")
        for key, value in leaf.items():
            if key.startswith("$") or key in {"AND", "OR", "NOT"}:
                raise ValueError("Only one level of AND/OR/NOT is supported locally")
            if key == "app_id" and (
                nested or not isinstance(value, str) or value == "*"
            ):
                raise ValueError("app_id must be an exact ID at the root of filters")
            if isinstance(value, dict):
                if key in ENTITY_KEYS and not nested:
                    raise ValueError(
                        "Entity comparison operators must be inside AND/OR/NOT"
                    )
                if not value or value.keys() - SEARCH_OPERATORS:
                    raise ValueError(
                        "Unsupported filter operator (contains/icontains are unavailable in Chroma)"
                    )
                for op, operand in value.items():
                    if op in {"in", "nin"}:
                        if (
                            not isinstance(operand, list)
                            or not operand
                            or not all(
                                type(item) in (str, int, float, bool)
                                for item in operand
                            )
                            or len({type(item) for item in operand}) != 1
                        ):
                            raise ValueError(
                                "in/nin requires a non-empty list of values of the same type"
                            )
                    elif op in {"gt", "gte", "lt", "lte"}:
                        if type(operand) not in (int, float):
                            raise ValueError("Comparison operands must be numbers")
                    elif type(operand) not in (str, int, float, bool):
                        raise ValueError("eq/ne requires a scalar value")
                    if key in ENTITY_KEYS:
                        ids = operand if isinstance(operand, list) else [operand]
                        if op not in {"eq", "ne", "in", "nin"} or any(
                            not isinstance(item, str)
                            or not item
                            or any(c.isspace() for c in item)
                            for item in ids
                        ):
                            raise ValueError(
                                "Entity filters require non-empty IDs without whitespace"
                            )
            elif key in ENTITY_KEYS:
                if (
                    not isinstance(value, str)
                    or not value
                    or any(c.isspace() for c in value)
                ):
                    raise ValueError(
                        "Entity IDs must be non-empty strings without whitespace"
                    )
            elif type(value) not in (str, int, float, bool):
                raise ValueError("Filter values must be scalars or comparison objects")

    direct = {
        key: value for key, value in filters.items() if key not in {"AND", "OR", "NOT"}
    }
    if direct:
        validate_leaf(direct)
    has_entity = bool(ENTITY_KEYS.intersection(direct))
    and_keys = set(direct)
    for operator in ("AND", "OR", "NOT"):
        if operator not in filters:
            continue
        conditions = filters[operator]
        if not isinstance(conditions, list) or not conditions:
            raise ValueError(f"{operator} requires a non-empty list of objects")
        for condition in conditions:
            if not isinstance(condition, dict):
                raise ValueError("Logical conditions must be objects")
            validate_leaf(condition, nested=True)
            if operator in {"OR", "NOT"} and any(
                value == "*" for value in condition.values()
            ):
                raise ValueError("Wildcards inside OR/NOT are unsupported locally")
            # OSS SDK 将 AND 合并为字典，重复键会覆盖，故在入口拒绝。
            if operator == "AND":
                if and_keys.intersection(condition):
                    raise ValueError(
                        "Duplicate fields in AND are unsupported; combine range operators in one object"
                    )
                and_keys.update(condition)
            if operator != "NOT" and ENTITY_KEYS.intersection(condition):
                has_entity = True
    if not has_entity:
        raise ValueError("filters must include user_id, agent_id, app_id, or run_id")


class SearchMemoriesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    filters: dict[str, Any] = Field(min_length=1)
    top_k: int = Field(default=10, ge=1, le=1000, strict=True)
    threshold: float = Field(default=0.1, ge=0, le=1)
    rerank: bool = False
    show_expired: bool = False
    fields: list[str] | None = None

    @field_validator("filters")
    @classmethod
    def validate_filters(cls, value: dict[str, Any]) -> dict[str, Any]:
        validate_search_filters(value)
        return value


class SearchMemoriesResponse(BaseModel):
    results: list[dict[str, Any]]


class GetMemoriesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    filters: dict[str, Any] = Field(min_length=1)
    show_expired: bool = False
    start_date: date | None = None
    end_date: date | None = None
    categories: list[str] | None = None
    fields: list[str] | None = None
    keywords: (
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] | None
    ) = None
    page: int = Field(default=1, ge=1, strict=True)
    page_size: int = Field(default=100, ge=1, le=200, strict=True)

    @field_validator("filters")
    @classmethod
    def validate_filters(cls, value: dict[str, Any]) -> dict[str, Any]:
        validate_search_filters(value)
        return value

    @field_validator("start_date", "end_date", mode="before")
    @classmethod
    def validate_dates(cls, value: Any) -> Any:
        if value is not None and (
            not isinstance(value, str)
            or len(value) != 10
            or date.fromisoformat(value).isoformat() != value
        ):
            raise ValueError("Dates must use YYYY-MM-DD format")
        return value

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date must be on or before end_date")
        return self


class GetMemoriesResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[dict[str, Any]]


class DeleteMemoryResponse(BaseModel):
    message: str


class DeleteMemoryError(BaseModel):
    error: str


class EventResponse(BaseModel):
    event_id: str
    status: Literal["PENDING", "PROCESSING", "SUCCEEDED", "FAILED"]
    result: dict[str, Any] | None = None
    error: str | None = None


def require_api_key(
    authorization: Annotated[str | None, Header()] = None,
    accept: Annotated[str | None, Header()] = None,
) -> None:
    api_key = os.getenv("MEM0_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="MEM0_API_KEY is not configured")
    if authorization is None or not secrets.compare_digest(
        authorization.encode(), f"Token {api_key}".encode()
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API token",
            headers={"WWW-Authenticate": "Token"},
        )
    if accept is None:
        raise HTTPException(
            status_code=406, detail="Accept: application/json is required"
        )
    media_types = {item.split(";", 1)[0].strip().lower() for item in accept.split(",")}
    if not media_types.intersection({"application/json", "application/*", "*/*"}):
        raise HTTPException(status_code=406, detail="This API returns application/json")


@lru_cache(maxsize=None)
def get_memory_instance(app_id: str | None) -> Memory:
    # OSS Memory.add 没有 app_id 参数，按应用隔离向量库和会话历史。
    scope = "default" if app_id is None else hashlib.sha256(app_id.encode()).hexdigest()
    storage = Path(__file__).resolve().parents[1] / "db" / "mem0_server" / scope
    storage.mkdir(parents=True, exist_ok=True)
    return Memory.from_config(MEM0_CONFIG)


# 状态读取时返回副本，避免后台线程修改已返回的对象。
events: dict[str, EventResponse] = {}
events_lock = Lock()
memory_lock = Lock()


def process_add(event_id: str, request: AddMemoriesRequest) -> EventResponse:
    with events_lock:
        events[event_id] = EventResponse(event_id=event_id, status="PROCESSING")
    try:
        metadata = dict(request.metadata or {})
        # 实体归属只由顶层字段决定。
        for key in (
            "user_id",
            "agent_id",
            "run_id",
            "app_id",
            "actor_id",
            "expiration_date",
        ):
            metadata.pop(key, None)
        if request.app_id is not None:
            metadata["app_id"] = request.app_id
        run_id = request.run_id
        if not any((request.user_id, request.agent_id, run_id)):
            run_id = "__app__"
        instructions = request.custom_instructions
        if request.agent_custom_instructions is not None:
            instructions = request.agent_custom_instructions
        prompt_parts = [instructions] if instructions else []
        if request.includes:
            prompt_parts.append(f"Include information about: {request.includes}")
        if request.excludes:
            prompt_parts.append(f"Exclude information about: {request.excludes}")
        # 串行处理，避免首次初始化和同一会话的历史写入产生竞争。
        with memory_lock:
            result = get_memory_instance(request.app_id).add(
                messages=[
                    message.model_dump(exclude_none=True)
                    for message in request.messages
                ],
                user_id=request.user_id,
                agent_id=request.agent_id,
                run_id=run_id,
                metadata=metadata,
                infer=request.infer,
                expiration_date=request.expiration_date.isoformat()
                if request.expiration_date
                else None,
                prompt="\n\n".join(prompt_parts) or None,
            )
        event = EventResponse(event_id=event_id, status="SUCCEEDED", result=result)
    except Exception:
        logger.exception("Failed to add memories for event %s", event_id)
        event = EventResponse(
            event_id=event_id, status="FAILED", error="Memory processing failed"
        )
    with events_lock:
        events[event_id] = event
    return event


app = FastAPI(title="Mem0 Sample Server")


@app.exception_handler(RequestValidationError)
async def handle_request_validation(request: Request, exc: RequestValidationError):
    # 添加接口遵循文档的 400 合约，其余接口保持已有的 422 返回。
    if request.method == "POST" and request.url.path == "/v3/memories/add/":
        return JSONResponse(
            status_code=400,
            content={
                "error": "400 Bad Request",
                "details": {
                    "message": "Invalid input data. Check the supported add-memory fields and values.",
                    "errors": [
                        {
                            "loc": error["loc"],
                            "message": error["msg"],
                            "type": error["type"],
                        }
                        for error in exc.errors()
                    ],
                },
            },
        )
    return await request_validation_exception_handler(request, exc)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.post(
    "/v3/memories/add/",
    response_model=AddMemoriesResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
    responses={400: {"description": "Invalid or unsupported add-memory input"}},
    dependencies=[Depends(require_api_key)],
)
def add_memories(
    request: AddMemoriesRequest, background_tasks: BackgroundTasks
) -> AddMemoriesResponse:
    """ADD-only 添加。infer=true 后台提取并返回 PENDING；infer=false 同步
    原文写入并返回结果。原文模式只接受 user/assistant 文本消息。
    本地不支持分类目录、图提取、不可变标记、时间回溯和提示模板等托管功能。
    """
    event_id = str(uuid4())
    with events_lock:
        events[event_id] = EventResponse(event_id=event_id, status="PENDING")

    if request.infer:
        background_tasks.add_task(process_add, event_id, request)
        return AddMemoriesResponse(event_id=event_id, status="PENDING")

    event = process_add(event_id, request)
    return AddMemoriesResponse(
        event_id=event_id,
        status=event.status,
        message="Memories added successfully!"
        if event.status == "SUCCEEDED"
        else event.error,
        results=event.result["results"] if event.result is not None else None,
    )


@app.post(
    "/v3/memories/search/",
    response_model=SearchMemoriesResponse,
    dependencies=[Depends(require_api_key)],
)
def search_memories(request: SearchMemoriesRequest) -> SearchMemoriesResponse:
    """本地搜索。Chroma 不支持原生 BM25；reference_date/categories/metadata
    顶层参数暂不支持，元数据条件请直接放入 filters。
    app_id 仅支持 filters 顶层精确匹配，省略时只查询默认应用库。
    """
    filters = dict(request.filters)
    app_id = filters.pop("app_id", None)
    # OSS 要求根节点有实体 ID；通配条件不改变 Chroma 的实际过滤范围。
    # 嵌套 AND 中如有 user_id，SDK 会用其覆盖此通配条件。
    if not {"user_id", "agent_id", "run_id"}.intersection(filters):
        filters = {"user_id": "*", **filters}
    try:
        with memory_lock:
            memory = get_memory_instance(app_id)
            if request.rerank and memory.reranker is None:
                raise HTTPException(
                    status_code=422, detail="No local reranker is configured"
                )
            result = memory.search(
                request.query,
                filters=filters,
                top_k=request.top_k,
                threshold=request.threshold,
                rerank=request.rerank,
                show_expired=request.show_expired,
            )
    except HTTPException:
        raise
    except Exception:
        logger.exception("Failed to search memories")
        raise HTTPException(status_code=500, detail="Memory search failed") from None
    memories = result["results"]
    if request.fields is not None:
        memories = [
            {key: value for key, value in item.items() if key in request.fields}
            for item in memories
        ]
    return SearchMemoriesResponse(results=memories)


@app.post(
    "/v3/memories/",
    response_model=GetMemoriesResponse,
    dependencies=[Depends(require_api_key)],
)
def get_memories(
    body: GetMemoriesRequest,
    request: Request,
    page: Annotated[int | None, Query(ge=1)] = None,
    page_size: Annotated[int | None, Query(ge=1, le=200)] = None,
) -> GetMemoriesResponse:
    """分页列出记忆；查询参数优先于请求体。

    filters 支持范围与搜索接口相同，app_id 仅支持根节点精确匹配。
    本地示例读取所有匹配记录后分页；日期按 UTC，关键词按记忆正文
    不区分大小写的子串匹配。翻页需使用相同的 POST 请求体。
    """
    current_page = page if page is not None else body.page
    size = page_size if page_size is not None else body.page_size
    filters = dict(body.filters)
    app_id = filters.pop("app_id", None)
    try:
        with memory_lock:
            memory = get_memory_instance(app_id)
            # OSS get_all 不会转换 AND/OR/NOT，也没有分页总数。
            # 使用已安装 SDK 的过滤转换、列表格式化方法，避免重写存储字段映射。
            effective_filters = memory._process_metadata_filters(filters)
            total = memory.vector_store.collection.count()
            memories = (
                memory._get_all_from_vector_store(
                    effective_filters,
                    total,
                    show_expired=body.show_expired,
                )
                if total
                else []
            )
        matches = []
        for item in memories:
            if body.start_date is not None or body.end_date is not None:
                created_at = item.get("created_at")
                if not created_at:
                    continue
                created = datetime.fromisoformat(created_at)
                if created.tzinfo is None:
                    created = created.replace(tzinfo=timezone.utc)
                created_date = created.astimezone(timezone.utc).date()
                if body.start_date and created_date < body.start_date:
                    continue
                if body.end_date and created_date > body.end_date:
                    continue
            if body.categories is not None:
                categories = item.get("categories") or (item.get("metadata") or {}).get(
                    "categories", []
                )
                if isinstance(categories, str):
                    categories = [categories]
                if not set(body.categories).intersection(categories):
                    continue
            if (
                body.keywords
                and body.keywords.casefold() not in item["memory"].casefold()
            ):
                continue
            matches.append(item)
        # 固定排序使未发生增删的多次翻页具有稳定顺序。
        matches.sort(key=lambda item: item["id"])
        count = len(matches)
        offset = (current_page - 1) * size
        results = matches[offset : offset + size]
        if body.fields is not None:
            results = [
                {key: value for key, value in item.items() if key in body.fields}
                for item in results
            ]
    except Exception:
        logger.exception("Failed to list memories")
        raise HTTPException(status_code=500, detail="Memory listing failed") from None
    return GetMemoriesResponse(
        count=count,
        next=str(
            request.url.include_query_params(page=current_page + 1, page_size=size)
        )
        if offset + size < count
        else None,
        previous=str(
            request.url.include_query_params(page=current_page - 1, page_size=size)
        )
        if current_page > 1
        else None,
        results=results,
    )


@app.delete(
    "/v1/memories/{memory_id}/",
    response_model=DeleteMemoryResponse,
    responses={400: {"model": DeleteMemoryError}, 404: {"model": DeleteMemoryError}},
    dependencies=[Depends(require_api_key)],
)
def delete_memory(
    memory_id: str,
    delete_linked: Annotated[bool, Query()] = False,
    app_id: Annotated[EntityId | None, Query()] = None,
) -> DeleteMemoryResponse | JSONResponse:
    """按 UUID 删除单条记忆，并通过 OSS SDK 记录删除历史。

    app_id 为本地扩展，省略时仅访问默认应用库。
    本地 SDK 不支持级联删除，delete_linked=true 返回 422 且不删除数据。
    """
    try:
        canonical_id = str(UUID(memory_id))
    except ValueError:
        return JSONResponse(
            status_code=400,
            content={"error": "memory_id should be a valid UUID"},
        )
    if delete_linked:
        raise HTTPException(
            status_code=422, detail="Linked memory deletion is not supported locally"
        )
    if app_id == "*":
        raise HTTPException(
            status_code=422, detail="app_id must be an exact application ID"
        )
    try:
        # 与添加、搜索、列表共用锁，保持存在性检查与删除连续执行。
        with memory_lock:
            memory = get_memory_instance(app_id)
            if memory.vector_store.get(vector_id=canonical_id) is None:
                return JSONResponse(
                    status_code=404, content={"error": "Memory not found!"}
                )
            result = memory.delete(canonical_id)
        return DeleteMemoryResponse(**result)
    except Exception:
        logger.exception("Failed to delete memory %s", canonical_id)
        raise HTTPException(status_code=500, detail="Memory deletion failed") from None


@app.get(
    "/v1/event/{event_id}/",
    response_model=EventResponse,
    dependencies=[Depends(require_api_key)],
)
def get_event(event_id: str) -> EventResponse:
    with events_lock:
        event = events.get(event_id)
        if event is None:
            raise HTTPException(status_code=404, detail="Event not found")
        return event.model_copy(deep=True)


if __name__ == "__main__":
    import uvicorn

    # 事件状态保存在当前进程中，使用单个 worker 启动本地服务。
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("MEM0_OSS_PORT", "18000")), workers=1)
