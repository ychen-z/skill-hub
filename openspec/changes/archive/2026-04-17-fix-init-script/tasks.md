## 1. 添加数据库名校验

- [x] 1.1 在 `backend/init_db.py` 的 `ensure_database_exists()` 函数中，正则解析成功后、连接数据库之前，添加 `re.match(r'^[a-zA-Z0-9_]+$', dbname)` 校验
- [x] 1.2 校验失败时抛出 `ValueError(f"Invalid database name: {dbname}")`

## 2. 测试验证

- [x] 2.1 运行 `python init_db.py`，验证正常数据库名 `skillsops` 初始化成功
- [x] 2.2 运行全量后端单测 `pytest test_api.py -v`，确保所有已有测试通过（51/51 ✅）
