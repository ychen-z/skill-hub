"""SkillsOps API 入口"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.openapi.utils import get_openapi
from routers import auth, skills, categories, reviews, admin
import os

app = FastAPI(
    title="SkillsOps API",
    description="Skills 运营平台接口文档，支持 JWT Bearer Token 认证",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== 注册路由 =====
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(skills.router, prefix="/api/v1/skills", tags=["Skill"])
app.include_router(categories.router, prefix="/api/v1/categories", tags=["分类"])
app.include_router(reviews.router, prefix="/api/v1/skills", tags=["评价"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["管理员"])


# ✅ Swagger UI 支持 Bearer Token 鉴权
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    schema.setdefault("components", {})["securitySchemes"] = {
        "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    }
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            if isinstance(operation, dict) and "login" not in str(
                operation.get("operationId", "")
            ):
                operation.setdefault("security", [{"BearerAuth": []}])
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi  # type: ignore

# ===== 生产模式：挂载前端构建产物（SPA fallback）=====
DIST_DIR = os.path.join(os.path.dirname(__file__), "../frontend/dist")
if os.path.exists(DIST_DIR):
    app.mount("/assets", StaticFiles(directory=f"{DIST_DIR}/assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        return FileResponse(f"{DIST_DIR}/index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)