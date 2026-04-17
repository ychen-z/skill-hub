#!/bin/bash
# SkillsOps 开发模式一键启动

echo "🚀 启动 SkillsOps 开发环境..."

# 启动后端
echo "📦 启动后端 FastAPI..."
cd backend
pip install -r requirements.txt -q
python init_db.py
python main.py &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 2

# 启动前端
echo "🎨 启动前端 Vite..."
cd frontend
npm install --silent
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ 开发环境已启动："
echo "   前端: http://localhost:5173"
echo "   后端: http://localhost:8000"
echo "   API 文档: http://localhost:8000/docs"
echo ""
echo "默认账号："
echo "   管理员: admin / admin123"
echo "   普通用户: user1 / user123"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待中断信号
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM
wait
