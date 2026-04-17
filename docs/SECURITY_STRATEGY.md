# Web 安全策略文档

## 📋 概述

**项目类型**：SkillsOps — 技能市场平台（FastAPI + React + MySQL）  
**安全等级要求**：中高（涉及用户认证、数据存储、API 交互）  
**当前安全状况**：⚠️ **中危** — 框架层面具备基础安全能力（SQLAlchemy 参数化查询、React 自动转义、bcrypt 密码哈希），但存在多项配置级和架构级安全缺陷需要修复。

**扫描时间**：2026-04-17  
**扫描范围**：backend/（Python/FastAPI）、frontend/src/（React/TypeScript）、配置文件

---

## 🔴 高危漏洞

### 漏洞 1：CORS 配置过度宽松

**类型**：CORS 配置错误  
**位置**：`backend/main.py:17-23`

**风险代码：**

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           # ⚠️ 允许任意域名
    allow_credentials=True,         # ⚠️ 与 * 组合极其危险
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**攻击场景**：  
攻击者在恶意网站中嵌入 JS，利用 `allow_origins=["*"]` + `allow_credentials=True` 的组合，跨域读取已登录用户的 API 响应数据（个人信息、安装列表等）。浏览器虽然在此组合下会拦截（规范不允许 `*` + credentials），但某些旧浏览器可能不遵守此规则。

**修复方案：**

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",           # 开发环境
        "https://your-production-domain",  # 生产环境
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)
```

**修复优先级**：P0 - 立即修复

---

### 漏洞 2：JWT Secret Key 硬编码

**类型**：敏感信息泄露  
**位置**：`backend/config.py:9`、`backend/.env:5`、`backend/.env.example:5`

**风险代码：**

```python
# config.py
SECRET_KEY: str = "skillsops-secret-key-change-in-production"
```

```env
# .env.example（已提交到仓库）
SECRET_KEY=skillsops-secret-key-change-in-production
```

**攻击场景**：  
攻击者获取源码后（公开仓库、代码泄露），直接使用该 Secret 伪造任意用户的 JWT Token，冒充管理员执行审核、删除等高危操作。

**修复方案：**

```python
# config.py — 移除默认值，强制从环境变量读取
class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str  # 不设默认值，未配置时启动报错
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    class Config:
        env_file = ".env"
```

```env
# .env.example — 仅保留占位符
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/skillsops?charset=utf8mb4
SECRET_KEY=<generate-a-strong-random-key>
```

```bash
# 生成强密钥
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

**修复优先级**：P0 - 立即修复

---

### 漏洞 3：数据库凭据硬编码并暴露

**类型**：敏感信息泄露  
**位置**：`backend/config.py:8`、`backend/.env.example:2`、`docker-compose.yml:9,31`

**风险代码：**

```python
# config.py
DATABASE_URL: str = "mysql+pymysql://root:123456@localhost:3306/skillsops?charset=utf8mb4"
```

```yaml
# docker-compose.yml
MYSQL_ROOT_PASSWORD: root123
DATABASE_URL: mysql+pymysql://root:root123@mysql:3306/skillsops?charset=utf8mb4
```

**攻击场景**：

- 使用 root 用户 + 弱密码 `123456` / `root123`，攻击者可直接连接数据库
- `.env.example` 中的真实凭据被提交到版本控制，任何有代码访问权限的人可获取

**修复方案：**

```yaml
# docker-compose.yml — 使用环境变量
environment:
  MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
  DATABASE_URL: mysql+pymysql://${DB_USER}:${DB_PASSWORD}@mysql:3306/skillsops?charset=utf8mb4
```

```env
# .env.example — 仅占位符
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/skillsops?charset=utf8mb4
```

**修复优先级**：P0 - 立即修复

---

### 漏洞 4：HTTP 安全响应头完全缺失

**类型**：安全配置缺失  
**位置**：`backend/main.py`（未配置任何安全头中间件）

**攻击场景**：

- 无 `X-Frame-Options` → 页面可被嵌入 iframe，遭受点击劫持攻击
- 无 `Content-Security-Policy` → 无 XSS 额外防线
- 无 `Strict-Transport-Security` → 不强制 HTTPS，可被中间人攻击
- 无 `X-Content-Type-Options` → MIME 类型嗅探攻击

**修复方案：**

```python
# 在 main.py 中添加安全头中间件
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response
```

**修复优先级**：P0 - 立即修复

---

### 漏洞 5：JWT Token 存储在 localStorage

**类型**：认证安全  
**位置**：`frontend/src/utils/auth.ts:6-16`

**风险代码：**

```typescript
export const getToken = (): string | null => {
  return localStorage.getItem(TOKEN_KEY);
};

export const setToken = (token: string): void => {
  localStorage.setItem(TOKEN_KEY, token);
};
```

**攻击场景**：  
若未来出现任何 XSS 漏洞（第三方库漏洞、新增的 dangerouslySetInnerHTML 等），攻击者可通过一行 `localStorage.getItem('skillsops_token')` 窃取用户 JWT，在其他设备上长期冒充该用户。

**修复方案：**

```python
# 后端：登录成功后设置 HttpOnly Cookie
from fastapi.responses import JSONResponse

response = JSONResponse(content={"success": True, "data": {"user": user_response}})
response.set_cookie(
    key="access_token",
    value=access_token,
    httponly=True,       # JS 无法读取
    secure=True,         # 仅 HTTPS
    samesite="Lax",      # CSRF 防护
    max_age=86400,
)
return response
```

**修复优先级**：P1 - 1 周内修复

---

## ⚠️ 中危漏洞

### 漏洞 6：无速率限制 / 暴力破解防护

**类型**：认证安全  
**位置**：`backend/routers/auth.py`（登录/注册端点无防护）

**攻击场景**：  
攻击者使用自动化工具对 `POST /api/v1/auth/login` 进行高速密码爆破，每秒尝试数千个密码组合。无速率限制的情况下，弱密码账户将在数分钟内被攻破。

**修复方案：**

```bash
pip install slowapi
```

```python
# backend/main.py
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from starlette.responses import JSONResponse

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(status_code=429, content={"success": False, "error": "请求过于频繁，请稍后再试"})
```

```python
# backend/routers/auth.py
from slowapi import Limiter

@router.post("/login")
@limiter.limit("5/minute")
def login(request: Request, ...):
    ...

@router.post("/register")
@limiter.limit("10/hour")
def register(request: Request, ...):
    ...
```

**修复优先级**：P1 - 1 周内修复

---

### 漏洞 7：Token 无法撤销 / 无登出端点

**类型**：认证安全  
**位置**：`backend/routers/auth.py`（无 logout 路由）

**攻击场景**：  
用户点击"退出登录"后，前端仅删除 localStorage 中的 Token，但 Token 本身在 24 小时有效期内仍然有效。若 Token 被泄露，攻击者可在用户登出后继续使用。

**修复方案：**

```python
# 方案一：Token 黑名单（Redis）
from redis import Redis
redis_client = Redis()

@router.post("/logout")
def logout(token: str = Depends(oauth2_scheme)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    exp = payload.get("exp")
    ttl = exp - int(time.time())
    if ttl > 0:
        redis_client.setex(f"blacklist:{token}", ttl, "1")
    return {"success": True, "message": "已登出"}

# 在 get_current_user 中检查黑名单
def get_current_user(...):
    if redis_client.get(f"blacklist:{token}"):
        raise HTTPException(status_code=401, detail="Token 已失效")
    ...
```

**修复优先级**：P1 - 1 周内修复

---

### 漏洞 8：LIKE 查询通配符注入

**类型**：SQL 注入（轻度）  
**位置**：`backend/routers/skills.py:89-92`、`backend/routers/skills.py:163-166`

**风险代码：**

```python
if keyword:
    like_pattern = f"%{keyword}%"
    query = query.filter(
        or_(Skill.name.like(like_pattern), Skill.description.like(like_pattern))
    )
```

**攻击场景**：  
用户输入 `%_%` 作为搜索关键词，LIKE 模式变为 `%%_%%`，匹配所有记录。虽非代码执行级 SQL 注入，但可绕过搜索过滤逻辑，在大数据量下造成性能问题。

**修复方案：**

```python
if keyword:
    escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    like_pattern = f"%{escaped}%"
    query = query.filter(
        or_(
            Skill.name.like(like_pattern, escape="\\"),
            Skill.description.like(like_pattern, escape="\\")
        )
    )
```

**修复优先级**：P1 - 1 周内修复

---

### 漏洞 9：密码策略过弱

**类型**：认证安全  
**位置**：`backend/schemas.py:30`

**风险代码：**

```python
password: str = Field(..., min_length=6, max_length=100, description="密码")
```

**攻击场景**：  
仅要求 6 位字符，无复杂度要求。用户可设置 `123456`、`aaaaaa` 等极弱密码，配合无速率限制的登录接口极易被暴力破解。

**修复方案：**

```python
from pydantic import field_validator
import re

class UserCreate(BaseModel):
    password: str = Field(..., min_length=8, max_length=100)

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not re.search(r'[A-Z]', v):
            raise ValueError('密码须包含至少一个大写字母')
        if not re.search(r'[a-z]', v):
            raise ValueError('密码须包含至少一个小写字母')
        if not re.search(r'[0-9]', v):
            raise ValueError('密码须包含至少一个数字')
        return v
```

**修复优先级**：P1 - 1 周内修复

---

### 漏洞 10：无全局异常处理器

**类型**：敏感信息泄露  
**位置**：`backend/main.py`（未配置自定义异常处理）

**攻击场景**：  
当服务器发生未处理异常时，FastAPI 默认返回包含完整堆栈信息的错误响应，暴露文件路径、库版本、SQL 查询等内部实现细节。

**修复方案：**

```python
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc):
    return JSONResponse(status_code=400, content={"success": False, "error": "请求参数无效"})

@app.exception_handler(Exception)
async def general_handler(request: Request, exc):
    import logging
    logging.error(f"未处理异常: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"success": False, "error": "服务器内部错误"})
```

**修复优先级**：P1 - 1 周内修复

---

## 🟡 低危漏洞 / 安全建议

### 建议 1：文本字段缺少长度限制

**位置**：`backend/schemas.py`、`backend/models.py`

**说明**：`Skill.description`（Text）、`Version.changelog`（Text）、`Review.comment`（Text）无最大长度限制。极端情况下用户可提交数 MB 的内容导致存储膨胀和页面渲染缓慢。

**建议**：在 Pydantic Schema 中添加 `max_length` 约束：

```python
description: Optional[str] = Field(None, max_length=5000)
changelog: Optional[str] = Field(None, max_length=2000)
comment: str = Field(..., min_length=1, max_length=500)
```

---

### 建议 2：URL 字段缺少协议校验

**位置**：`backend/schemas.py` — `repo_url`、`doc_url` 字段

**说明**：接受任意字符串，`javascript:alert(1)` 等恶意 URI 可被存入数据库。虽然前端 `<a>` 标签已有 `noopener noreferrer`，但建议后端也校验。

**建议**：使用 Pydantic 的 `HttpUrl` 类型：

```python
from pydantic import HttpUrl
repo_url: Optional[HttpUrl] = None
doc_url: Optional[HttpUrl] = None
```

---

### 建议 3：生产环境 `reload=True` 残留

**位置**：`backend/main.py:71`

**说明**：`uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)` — 开发模式标志，生产部署时应关闭（Dockerfile 中的启动命令未包含 `--reload`，风险较低，但代码中应区分环境）。

---

### 建议 4：JWT 过期时间偏长

**位置**：`backend/config.py:11` — `ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440`（24 小时）

**建议**：缩短 access token 至 15-60 分钟，引入 refresh token 机制延长会话。

---

### 建议 5：init_db.py 中使用 f-string 拼接 SQL

**位置**：`backend/init_db.py:29-32`

**风险代码：**

```python
cursor.execute(
    f"CREATE DATABASE IF NOT EXISTS `{dbname}` "
    f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
)
```

**说明**：`dbname` 来源于配置 URL 的正则解析，非用户直接输入，风险较低。但属于不良实践，建议添加严格校验：

```python
import re
if not re.match(r"^[a-zA-Z0-9_]+$", dbname):
    raise ValueError(f"Invalid database name: {dbname}")
```

---

## 🛡️ 安全配置清单

### 前端安全

| 检查项                     | 当前状态                 | 建议                                       |
| -------------------------- | ------------------------ | ------------------------------------------ |
| XSS 防护（React 自动转义） | ✅ 已启用                | 继续保持，避免使用 dangerouslySetInnerHTML |
| 无 dangerouslySetInnerHTML | ✅ 安全                  | 全项目搜索结果为 0，良好                   |
| 无 innerHTML / eval()      | ✅ 安全                  | 未发现任何不安全 DOM 操作                  |
| 外链 noopener noreferrer   | ✅ 已配置                | SkillDetail 外链已设置                     |
| 敏感数据不存 localStorage  | ❌ JWT 存于 localStorage | 迁移至 HttpOnly Cookie                     |
| HTTPS 强制                 | ❌ 未配置                | 部署时强制 HTTPS + HSTS                    |
| 输入长度限制（前端）       | ⚠️ 部分                  | 搜索框建议加 maxLength                     |

### 后端安全

| 检查项                       | 当前状态             | 建议                           |
| ---------------------------- | -------------------- | ------------------------------ |
| 参数化查询（SQLAlchemy ORM） | ✅ 已使用            | 所有查询均使用 ORM，无原生拼接 |
| 密码加密存储（bcrypt）       | ✅ 已实现            | `pwd_context.hash()` + bcrypt  |
| JWT 安全配置                 | ❌ Secret 硬编码     | 从环境变量读取，生成随机强密钥 |
| 权限校验（垂直越权）         | ✅ `require_admin()` | Admin 端点已保护               |
| 权限校验（水平越权）         | ✅ owner 检查        | 编辑/删除操作验证作者身份      |
| 速率限制                     | ❌ 未实现            | 引入 slowapi，保护登录/注册    |
| 全局异常处理                 | ❌ 未配置            | 添加自定义异常处理器，隐藏堆栈 |
| 输入验证（Pydantic）         | ⚠️ 部分              | 长文本字段需加 max_length      |
| Token 撤销（黑名单）         | ❌ 未实现            | 实现 Redis Token 黑名单        |
| 密码强度要求                 | ❌ 仅 6 位           | 提升至 8+ 位 + 复杂度校验      |

### HTTP 安全头

| Header                    | 当前状态 | 建议配置                                                |
| ------------------------- | -------- | ------------------------------------------------------- |
| Content-Security-Policy   | ❌ 缺失  | `default-src 'self'; script-src 'self' 'unsafe-inline'` |
| X-Content-Type-Options    | ❌ 缺失  | `nosniff`                                               |
| X-Frame-Options           | ❌ 缺失  | `DENY`                                                  |
| Strict-Transport-Security | ❌ 缺失  | `max-age=31536000; includeSubDomains`                   |
| X-XSS-Protection          | ❌ 缺失  | `1; mode=block`                                         |
| Referrer-Policy           | ❌ 缺失  | `strict-origin-when-cross-origin`                       |

### CORS 配置

| 配置项            | 当前值          | 建议                          |
| ----------------- | --------------- | ----------------------------- |
| Allow-Origin      | `*`（全部允许） | 限定为具体域名列表            |
| Allow-Methods     | `*`（全部允许） | `GET, POST, PUT, DELETE`      |
| Allow-Headers     | `*`（全部允许） | `Content-Type, Authorization` |
| Allow-Credentials | `True`          | 保持，但必须配合指定 Origin   |

---

## 📝 修复计划

### 阶段一：紧急修复（24 小时内）

- [ ] **P0** CORS 配置：`allow_origins` 改为具体域名列表
- [ ] **P0** JWT Secret：移除硬编码默认值，从环境变量强制读取
- [ ] **P0** 数据库凭据：清理 `.env.example` 和 `docker-compose.yml` 中的真实密码
- [ ] **P0** HTTP 安全头：添加安全头中间件

### 阶段二：重要修复（1 周内）

- [ ] **P1** 速率限制：登录/注册接口添加 slowapi 限流
- [ ] **P1** Token 存储：JWT 迁移至 HttpOnly Cookie
- [ ] **P1** Token 撤销：实现登出端点 + Token 黑名单
- [ ] **P1** LIKE 通配符：搜索接口转义 `%` 和 `_`
- [ ] **P1** 密码策略：提升至 8 位 + 复杂度校验
- [ ] **P1** 异常处理：添加全局异常处理器，生产环境不返回堆栈

### 阶段三：安全加固（持续改进）

- [ ] **P2** 文本字段长度限制（description、changelog、comment）
- [ ] **P2** URL 字段协议校验（repo_url、doc_url 限定 HTTP/HTTPS）
- [ ] **P2** JWT 过期时间缩短 + Refresh Token 机制
- [ ] **P2** 生产环境配置分离（移除 reload=True）
- [ ] **P2** init_db.py 数据库名严格校验
- [ ] **P2** 依赖安全扫描集成 CI/CD

---

## 🔧 安全工具建议

### 依赖安全扫描

```bash
# Python 依赖漏洞扫描
pip install safety
safety check --json

# Node.js 依赖漏洞扫描
cd frontend && npm audit
```

### 代码安全扫描

```bash
# Python 代码安全扫描
pip install bandit
bandit -r backend/ -f json -o bandit-report.json

# Node.js / TypeScript 安全规则
cd frontend && npx eslint --plugin security src/
```

### 密钥扫描

```bash
# 检测代码中的硬编码密钥
pip install detect-secrets
detect-secrets scan > .secrets.baseline
```

### 运行时安全测试

```bash
# API 安全测试
pip install httpie
# 测试 CORS
http OPTIONS http://localhost:8000/api/v1/skills Origin:https://evil.com

# 测试速率限制（修复后）
for i in {1..10}; do http POST http://localhost:8000/api/v1/auth/login username=test password=wrong; done
```

---

## 🎯 总结

| 风险类型 | 发现数量                                                               | 严重程度  | 状态               |
| -------- | ---------------------------------------------------------------------- | --------- | ------------------ |
| XSS      | 0（框架自动防护）                                                      | 🟢 良好   | React 自动转义生效 |
| CSRF     | 1（CORS 过度宽松）                                                     | 🔴 高危   | 待修复             |
| SQL 注入 | 1（LIKE 通配符）                                                       | ⚠️ 中危   | 待修复             |
| 认证问题 | 5（Secret 硬编码、无速率限制、无登出、弱密码策略、localStorage Token） | 🔴 高危   | 待修复             |
| 配置问题 | 4（安全头缺失、凭据泄露、无异常处理、reload=True）                     | 🔴 高危   | 待修复             |
| 文件上传 | 0                                                                      | 🟢 不适用 | 无上传功能         |

**整体安全评级**：⚠️ **中危**

> **说明**：项目在框架层面（SQLAlchemy ORM、React 自动转义、bcrypt 哈希、FastAPI 依赖注入权限校验）具备良好的基础安全能力，核心业务逻辑无明显高危漏洞。主要风险集中在**安全配置**层面（CORS、Secret、安全头、速率限制），这些问题修复成本低、效果显著。建议优先完成 P0 阶段的 4 项紧急修复，即可将整体安全评级提升至 🟢 良好。

---

## 📎 附注

1. 高危漏洞（P0）**必须在上线前修复**，不可带入生产环境
2. 所有修复方案均提供了具体代码示例，可直接参考实施
3. React 框架的自动 XSS 防护是当前最大的安全资产——**禁止引入 `dangerouslySetInnerHTML`**
4. 建议将安全扫描（bandit + npm audit + detect-secrets）集成到 CI/CD 流水线中
5. 定期更新依赖版本以修复已知 CVE 漏洞
