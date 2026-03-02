Write-Host "🚀 启动思政课程教学设计生成系统 Web 服务..."

# 检查 Python 环境
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "❌ 错误: 未找到 Python, 请先安装 Python" -ForegroundColor Red
    exit 1
}

# 进入项目目录
Set-Location "E:\毕设\项目\思政教学设计智能体"

# 检查并安装依赖
Write-Host "📦 检查依赖..."
try {
    python -c "import flask" > $null 2>&1
} catch {
    Write-Host "⚠️ Flask 未安装, 正在安装..." -ForegroundColor Yellow
    python -m pip install flask flask-cors flask-sqlalchemy
}

# 启动 Flask 服务
Write-Host "✅ 依赖检查完成, 正在启动服务..."
python -m flask run --host=0.0.0.0 --port=5000