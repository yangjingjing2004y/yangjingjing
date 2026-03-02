#!/bin/bash

echo "🔧 快速测试和启动脚本"
echo ""

# 停止现有进程
echo "1️⃣  停止现有服务..."
pkill -9 -f "python3 src/api/app.py" 2>/dev/null
sleep 2

# 清理缓存
echo "2️⃣  清理 Python 缓存..."
find /workspace/projects -type f -name "*.pyc" -delete
find /workspace/projects -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
sleep 1

# 启动服务
echo "3️⃣  启动 Web 服务..."
cd /workspace/projects
PYTHONPATH=/workspace/projects/src nohup python3 src/api/app.py > /tmp/web_service.log 2>&1 &
sleep 5

# 检查服务状态
echo "4️⃣  检查服务状态..."
if curl -s http://localhost:5000/api/health > /dev/null; then
    echo "✅ 服务启动成功！"
    echo ""
    echo "🌐 访问地址："
    echo "   本地: http://localhost:5000"
    echo "   局域网: http://0.0.0.0:5000"
    echo ""
    echo "📊 查看日志："
    echo "   tail -f /tmp/web_service.log"
else
    echo "❌ 服务启动失败！"
    echo ""
    echo "📄 查看错误日志："
    tail -n 50 /tmp/web_service.log
fi

echo ""
echo "✨ 完成！"
