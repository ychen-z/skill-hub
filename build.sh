#!/bin/bash
# SkillsOps 生产模式构建

echo "🔨 构建 SkillsOps 生产版本..."

# 安装后端依赖
echo "📦 安装后端依赖..."
cd backend
pip install -r requirements.txt -q
python init_db.py
cd ..

# 构建前端
echo "🎨 构建前端..."
cd frontend
npm install --silent
npm run build
cd ..

echo ""
echo "✅ 构建完成！"
echo ""
echo "启动生产模式："
echo "   cd backend && python main.py"
echo ""
echo "访问地址：http://localhost:8000"
echo "API 文档：http://localhost:8000/docs"
