## 1. 配置安全化

- [x] 1.1 修改 `backend/config.py`：移除 `DATABASE_URL` 和 `SECRET_KEY` 的硬编码默认值，改为 Pydantic 必填字段；新增 `CORS_ORIGINS: str`（默认 `http://localhost:5173`）和 `ENVIRONMENT: str`（默认 `development`）
- [x] 1.2 更新 `backend/.env`：确保包含 `DATABASE_URL`、`SECRET_KEY`、`CORS_ORIGINS`、`ENVIRONMENT` 配置
- [x] 1.3 清理 `backend/.env.example`：替换为仅含占位符的模板（不含真实密码/密钥）
- [x] 1.4 修改 `docker-compose.yml`：将硬编码密码替换为 `${MYSQL_ROOT_PASSWORD}`、`${SECRET_KEY}` 等环境变量引用

## 2. CORS 白名单化

- [x] 2.1 修改 `backend/main.py`：CORS 中间件的 `allow_origins` 从 `["*"]` 改为从 `settings.CORS_ORIGINS` 解析（按逗号分隔为列表）
- [x] 2.2 修改 `backend/main.py`：`allow_methods` 限定为 `["GET", "POST", "PUT", "DELETE"]`，`allow_headers` 限定为 `["Content-Type", "Authorization"]`

## 3. HTTP 安全响应头

- [x] 3.1 在 `backend/main.py` 添加 `@app.middleware("http")` 安全头中间件，附加 `X-Content-Type-Options`、`X-Frame-Options`、`X-XSS-Protection`、`Content-Security-Policy`、`Referrer-Policy`
- [x] 3.2 安全头中间件中根据 `settings.ENVIRONMENT == "production"` 条件决定是否附加 `Strict-Transport-Security`

## 4. 全局异常处理

- [x] 4.1 在 `backend/main.py` 注册 `RequestValidationError` 异常处理器，返回 `{"success": false, "error": "请求参数无效"}`（HTTP 400）
- [x] 4.2 在 `backend/main.py` 注册通用 `Exception` 异常处理器，返回 `{"success": false, "error": "服务器内部错误"}`（HTTP 500），内部记录 `logging.error`

## 5. 测试验证

- [x] 5.1 编写单测：验证 API 响应包含全部安全头（`X-Content-Type-Options`、`X-Frame-Options` 等）
- [x] 5.2 编写单测：验证 `RequestValidationError` 返回 400 统一格式
- [x] 5.3 运行全量后端单测 `pytest test_api.py -v`，51 个用例全部通过 ✅
