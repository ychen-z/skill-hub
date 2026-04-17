## Context

安全审计发现 4 项 P0 漏洞集中在 `backend/main.py` 和 `backend/config.py` 两个文件。当前状态：

- CORS：`allow_origins=["*"]` + `allow_credentials=True`，允许任意域名跨域携带凭据
- Secret：`config.py` 硬编码 `SECRET_KEY` 和 `DATABASE_URL` 默认值，`.env.example` 包含真实密码
- 安全头：无任何 HTTP 安全响应头
- 异常处理：无全局异常处理器，未处理异常会暴露堆栈

## Goals / Non-Goals

**Goals:**

- 消除全部 4 项 P0 安全漏洞
- 保持开发环境的易用性（通过 `.env` 文件配置）
- 修改对现有测试无破坏性影响

**Non-Goals:**

- 不涉及 P1 修复项（速率限制、Token 黑名单、HttpOnly Cookie 迁移等）
- 不修改认证/授权逻辑
- 不引入新的外部依赖

## Decisions

### 决策 1：CORS 配置方式

**选择**：在 `config.py` 新增 `CORS_ORIGINS: str` 配置项，以逗号分隔域名列表，`main.py` 中解析为 list。

**理由**：

- 与现有 `Settings(BaseSettings)` 模式一致
- 开发环境 `.env` 设 `CORS_ORIGINS=http://localhost:5173`，生产环境设实际域名
- `allow_methods` 限定为 `GET,POST,PUT,DELETE`；`allow_headers` 限定为 `Content-Type,Authorization`

**备选方案**：JSON 数组格式 → 过于复杂；硬编码白名单 → 不够灵活

### 决策 2：Secret / Database URL 默认值处理

**选择**：移除 `config.py` 中 `DATABASE_URL` 和 `SECRET_KEY` 的默认值（设为 `...` 必填），`.env.example` 仅保留占位符。

**理由**：

- 未配置时 Pydantic 抛出 `ValidationError`，启动即报错，避免带默认弱密钥上线
- 开发者首次运行需拷贝 `.env.example` 为 `.env` 并填入实际值

**风险**：现有 CI/测试如果没有 `.env` 会失败 → 测试文件中 `test_api.py` 使用 SQLite 内存数据库独立运行，不受影响

### 决策 3：安全头实现方式

**选择**：使用 FastAPI `@app.middleware("http")` 自定义中间件，在所有响应上附加安全头。

**理由**：

- 不引入额外依赖（如 secure、starlette-securehead 等）
- 与现有 CORS 中间件风格统一
- 可根据环境变量控制 HSTS（仅生产环境启用）

### 决策 4：全局异常处理

**选择**：注册 `RequestValidationError` 和 `Exception` 两个异常处理器，返回统一 JSON 格式，内部记录日志。

**理由**：

- 防止堆栈信息泄露
- 保留 FastAPI 原有的 `HTTPException` 处理（不覆盖）
- 日志通过 `logging.error` 输出，便于生产环境排查

## Risks / Trade-offs

- **[开发体验下降]** → 移除默认值后首次启动需配置 `.env`。通过 README 和 `.env.example` 文档化缓解
- **[CORS 白名单遗漏]** → 新增前端域名时需更新 `.env` 配置。通过逗号分隔列表保持灵活性
- **[HSTS 锁定]** → 开发环境误启用 HSTS 会导致 HTTP 不可用。通过配置项 `ENVIRONMENT` 控制
- **[Docker 环境变量未设置]** → `docker-compose.yml` 引用 `${VAR}` 未设时为空串。通过 `.env.docker` 文件和文档说明缓解
