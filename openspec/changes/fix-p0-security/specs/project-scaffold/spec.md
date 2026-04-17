## MODIFIED Requirements

### Requirement: 后端工程初始化

系统 SHALL 提供完整的 FastAPI 后端工程骨架，包含 main.py（入口）、config.py（配置）、database.py（数据库连接）、models.py（ORM 模型）、schemas.py（Pydantic Schema）、auth.py（JWT 工具）、init_db.py（初始化脚本）、routers/ 路由目录。

`config.py` 中 `DATABASE_URL` 和 `SECRET_KEY` SHALL 为必填字段（无默认值），未配置时应用启动 SHALL 抛出 `ValidationError`。

`config.py` SHALL 包含 `CORS_ORIGINS: str` 配置项（逗号分隔的域名列表，默认 `http://localhost:5173`）和 `ENVIRONMENT: str` 配置项（默认 `development`）。

`main.py` 中 CORS 中间件 SHALL 使用 `CORS_ORIGINS` 配置项解析出的域名白名单，`allow_methods` SHALL 限定为 `["GET", "POST", "PUT", "DELETE"]`，`allow_headers` SHALL 限定为 `["Content-Type", "Authorization"]`。

`.env.example` SHALL 仅包含配置占位符，不包含任何真实密码或密钥。

`docker-compose.yml` 中的数据库密码和密钥 SHALL 通过环境变量 `${VAR}` 引用，不硬编码。

#### Scenario: 后端服务启动成功

- **WHEN** `.env` 文件包含 `DATABASE_URL` 和 `SECRET_KEY` 配置，执行 `cd backend && python main.py`
- **THEN** FastAPI 服务在 localhost:8000 启动，控制台无报错

#### Scenario: 缺少必填配置时启动失败

- **WHEN** `.env` 文件不存在或缺少 `DATABASE_URL` 或 `SECRET_KEY`
- **THEN** 应用启动时抛出 Pydantic `ValidationError`，提示缺少必填配置项

#### Scenario: CORS 白名单生效

- **WHEN** 客户端从 `CORS_ORIGINS` 中配置的域名发起跨域请求
- **THEN** 响应包含正确的 `Access-Control-Allow-Origin` 头
- **AND** `Access-Control-Allow-Methods` 仅包含 `GET, POST, PUT, DELETE`
- **AND** `Access-Control-Allow-Headers` 仅包含 `Content-Type, Authorization`

#### Scenario: 非白名单域名被拒绝

- **WHEN** 客户端从未配置的域名发起跨域请求
- **THEN** 响应不包含 `Access-Control-Allow-Origin` 头

#### Scenario: Swagger UI 可访问

- **WHEN** 浏览器访问 `http://localhost:8000/docs`
- **THEN** 显示 Swagger UI 页面，含 Bearer Token Authorize 按钮

#### Scenario: .env.example 不含真实凭据

- **WHEN** 检查 `backend/.env.example` 文件内容
- **THEN** 不包含任何真实密码（如 `123456`、`root123`）、不包含真实密钥（如 `skillsops-secret-key-change-in-production`），仅包含占位符说明
