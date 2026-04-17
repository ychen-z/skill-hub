## Why

Web 安全检测发现 4 项 P0 级高危漏洞（CORS 配置过度宽松、JWT Secret 硬编码、数据库凭据泄露、HTTP 安全头缺失），这些问题在生产环境中可被直接利用，必须在上线前修复。

## What Changes

- **CORS 白名单化**：将 `allow_origins=["*"]` 改为可配置的域名白名单，限定 `allow_methods` 和 `allow_headers` 为实际使用的值
- **Secret Key 安全化**：移除 `config.py` 中 `SECRET_KEY` 和 `DATABASE_URL` 的硬编码默认值，强制从环境变量读取；清理 `.env.example` 中的真实凭据
- **Docker 凭据隔离**：`docker-compose.yml` 中的密码改为环境变量引用
- **HTTP 安全头中间件**：添加 `X-Content-Type-Options`、`X-Frame-Options`、`Strict-Transport-Security`、`Content-Security-Policy`、`Referrer-Policy`、`X-XSS-Protection` 响应头
- **全局异常处理器**：捕获未处理异常，生产环境不暴露堆栈信息

## Capabilities

### New Capabilities

- `security-headers`: HTTP 安全响应头中间件和全局异常处理配置

### Modified Capabilities

- `project-scaffold`: CORS 配置从全通配改为白名单；添加安全头中间件；添加全局异常处理；config.py 移除硬编码默认值

## Impact

- **后端代码**：`backend/main.py`（CORS + 安全头 + 异常处理）、`backend/config.py`（移除默认值，新增 CORS 配置项）
- **配置文件**：`backend/.env`、`backend/.env.example`、`docker-compose.yml`
- **部署影响**：部署时必须确保 `.env` 中包含所有必填配置项（`DATABASE_URL`、`SECRET_KEY`、`CORS_ORIGINS`），否则应用启动报错
- **前端影响**：无代码变更，但 CORS 白名单需包含前端域名
