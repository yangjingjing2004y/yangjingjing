// 全局变量
let currentContent = '';
let currentSessionId = '';
let chatSessionId = '';

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 初始化会话ID
    currentSessionId = generateSessionId();
    chatSessionId = generateSessionId();
    
    // 加载历史记录
    loadHistory();
    
    // 定时更新历史记录
    setInterval(loadHistory, 30000);
});

// 生成会话ID
function generateSessionId() {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

// 切换高级选项显示/隐藏
function toggleAdvanced() {
    const advancedOptions = document.getElementById('advancedOptions');
    const toggleText = document.getElementById('advancedToggleText');
    
    if (advancedOptions.style.display === 'none') {
        advancedOptions.style.display = 'block';
        toggleText.textContent = '隐藏更多选项';
    } else {
        advancedOptions.style.display = 'none';
        toggleText.textContent = '显示更多选项';
    }
}

// 生成教学设计
async function generateDesign() {
    const courseName = document.getElementById('courseName').value.trim();
    const major = document.getElementById('major').value.trim();
    const grade = document.getElementById('grade').value;
    const hours = document.getElementById('hours').value.trim();
    const teachingObjective = document.getElementById('teachingObjective').value.trim();
    const specialRequirements = document.getElementById('specialRequirements').value.trim();
    
    // 验证必填项
    if (!courseName) {
        showToast('请输入课程名称', 'error');
        return;
    }
    
    // 显示加载状态
    showLoading(true);
    
    try {
        // 构建请求数据
        const requestData = {
            course_name: courseName,
            major: major,
            grade: grade,
            hours: hours,
            teaching_objective: teachingObjective,
            session_id: currentSessionId
        };
        
        // 发送请求
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentContent = result.data.content;
            displayOutput(currentContent);
            enableExportButtons(true);
            showToast('教学设计生成成功！', 'success');
            
            // 刷新历史记录
            setTimeout(loadHistory, 1000);
        } else {
            showToast('生成失败：' + result.error, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('网络错误，请稍后重试', 'error');
    } finally {
        showLoading(false);
    }
}

// 显示输出内容
function displayOutput(content) {
    const outputContent = document.getElementById('outputContent');
    outputContent.innerHTML = formatMarkdown(content);
}

// 格式化 Markdown 内容
function formatMarkdown(content) {
    // 将 Markdown 转换为 HTML
    let html = content;
    
    // 标题
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
    html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');
    
    // 表格
    html = html.replace(/\|(.+)\|/g, function(match) {
        const cells = match.split('|').filter(cell => cell.trim());
        return '<tr>' + cells.map(cell => `<td>${cell.trim()}</td>`).join('') + '</tr>';
    });
    
    // 粗体
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    
    // 列表
    html = html.replace(/^- (.+)$/gm, '<li>$1</li>');
    html = html.replace(/^- (.+)$/gm, '<li>$1</li>');
    html = html.replace(/^(\d+)\. (.+)$/gm, '<li>$2</li>');
    
    // 段落
    html = html.split('\n\n').map(para => {
        if (para.trim() && !para.startsWith('<')) {
            return '<p>' + para.trim() + '</p>';
        }
        return para;
    }).join('\n');
    
    // 代码块
    html = html.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
    
    // 水平线
    html = html.replace(/^---$/gm, '<hr>');
    
    return html;
}

// 导出 Markdown
async function exportMarkdown() {
    if (!currentContent) {
        showToast('没有可导出的内容', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/export', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                content: currentContent,
                format: 'markdown'
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            downloadFile(result.data.content, result.data.filename);
            showToast('导出成功！', 'success');
        } else {
            showToast('导出失败：' + result.error, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('导出失败', 'error');
    }
}

// 导出 PPT
async function exportPPT() {
    if (!currentContent) {
        showToast('没有可导出的内容', 'error');
        return;
    }

    showToast('正在生成 PPT，请稍候...', 'info');

    try {
        // 简单实现：将 Markdown 转换为 PPT 格式
        // 实际项目中可以使用 python-pptx 等库

        // 将内容转换为 PPT 友好的格式
        const pptContent = convertToPPT(currentContent);

        // 创建下载
        const blob = new Blob([pptContent], { type: 'application/vnd.ms-powerpoint' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `教学设计_${Date.now()}.ppt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showToast('PPT 导出成功！', 'success');
    } catch (error) {
        console.error('Error:', error);
        showToast('导出失败，请稍后重试', 'error');
    }
}

// 转换为 PPT 格式（简化版）
function convertToPPT(markdown) {
    // 这里只是一个简化版本，实际应该使用专业的 PPT 生成库
    // 返回一个简化的 HTML 格式，可以被 PowerPoint 打开
    const title = markdown.match(/^#\s+(.+)$/m) ? markdown.match(/^#\s+(.+)$/m)[1] : '教学设计方案';

    return `<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>${title}</title>
</head>
<body>
    <h1>${title}</h1>
    ${markdown.replace(/^#\s+.+$/gm, '')}
</body>
</html>`;
}

// 打开 AI 平台
function openAIPlatform(platform) {
    const platforms = {
        'doubao': 'https://www.doubao.com',
        'deepseek': 'https://www.deepseek.com'
    };

    const url = platforms[platform];
    if (url) {
        window.open(url, '_blank');
        showToast(`正在打开${platform === 'doubao' ? '豆包' : 'DeepSeek'}...`, 'success');
    } else {
        showToast('未知的AI平台', 'error');
    }
}

// 快捷问题 - 复制到剪贴板
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('问题已复制，请到输入框粘贴使用', 'success');
    }).catch(err => {
        console.error('复制失败:', err);
        showToast('复制失败', 'error');
    });
}
async function exportJSON() {
    if (!currentContent) {
        showToast('没有可导出的内容', 'error');
        return;
    }

    try {
        const response = await fetch('/api/export', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                content: currentContent,
                format: 'json'
            })
        });

        const result = await response.json();

        if (result.success) {
            downloadFile(result.data.content, result.data.filename);
            showToast('导出成功！', 'success');
        } else {
            showToast('导出失败：' + result.error, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('导出失败', 'error');
    }
}

// 下载文件
function downloadFile(content, filename) {
    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// 复制内容
function copyContent() {
    if (!currentContent) {
        showToast('没有可复制的内容', 'error');
        return;
    }

    navigator.clipboard.writeText(currentContent).then(() => {
        showToast('已复制到剪贴板', 'success');
    }).catch(() => {
        showToast('复制失败', 'error');
    });
}

// 清空表单
function clearForm() {
    document.getElementById('courseName').value = '';
    document.getElementById('major').value = '';
    document.getElementById('grade').value = '';
    document.getElementById('hours').value = '';
    document.getElementById('teachingObjective').value = '';
    document.getElementById('specialRequirements').value = '';

    // 清空输出
    currentContent = '';
    document.getElementById('outputContent').innerHTML = `
        <div class="empty-state">
            <i class="fas fa-file-medical"></i>
            <h3>等待生成</h3>
            <p>在左侧填写课程信息，点击"生成教学设计"按钮开始生成</p>
        </div>
    `;

    // 禁用导出按钮
    enableExportButtons(false);
}

// 显示/隐藏加载状态
function showLoading(show) {
    const loadingState = document.getElementById('loadingState');
    const outputContent = document.getElementById('outputContent');

    if (show) {
        loadingState.style.display = 'flex';
        outputContent.style.display = 'none';
    } else {
        loadingState.style.display = 'none';
        outputContent.style.display = 'block';
    }
}

// 启用/禁用导出按钮
function enableExportButtons(enable) {
    document.getElementById('btnExportMarkdown').disabled = !enable;
    document.getElementById('btnExportJSON').disabled = !enable;
    document.getElementById('btnExportPPT').disabled = !enable;
    document.getElementById('btnCopy').disabled = !enable;
}

// 加载历史记录
async function loadHistory() {
    try {
        const response = await fetch('/api/sessions');
        const result = await response.json();

        if (result.success && result.data.length > 0) {
            displayHistory(result.data);
        } else {
            displayEmptyHistory();
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// 显示历史记录
function displayHistory(sessions) {
    const historyList = document.getElementById('historyList');

    if (sessions.length === 0) {
        displayEmptyHistory();
        return;
    }

    historyList.innerHTML = sessions.map(session => `
        <div class="history-item" onclick="loadSession('${session.session_id}')">
            <div class="history-item-title">${session.title}</div>
            <div class="history-item-time">${formatTime(session.timestamp)}</div>
        </div>
    `).join('');
}

// 显示空历史记录
function displayEmptyHistory() {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = `
        <div class="empty-history">
            <i class="fas fa-inbox"></i>
            <p>暂无历史记录</p>
        </div>
    `;
}

// 加载历史会话
async function loadSession(sessionId) {
    try {
        const response = await fetch(`/api/history?session_id=${sessionId}`);
        const result = await response.json();

        if (result.success && result.data.length > 0) {
            // 获取最后一条助手消息
            const lastAssistantMessage = result.data.slice().reverse().find(msg => msg.role === 'assistant');
            if (lastAssistantMessage) {
                currentContent = lastAssistantMessage.content;
                displayOutput(currentContent);
                currentSessionId = sessionId;
                enableExportButtons(true);
                showToast('已加载历史记录', 'success');
            }
        }
    } catch (error) {
        console.error('Error loading session:', error);
        showToast('加载失败', 'error');
    }
}

// 清空历史记录
async function clearHistory() {
    if (!confirm('确定要清空所有历史记录吗？')) {
        return;
    }

    try {
        const response = await fetch('/api/history', {
            method: 'DELETE'
        });
        const result = await response.json();

        if (result.success) {
            loadHistory();
            showToast('历史记录已清空', 'success');
        } else {
            showToast('清空失败', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('操作失败', 'error');
    }
}

// 发送聊天消息
async function sendMessage() {
    const chatInput = document.getElementById('chatInput');
    const message = chatInput.value.trim();

    if (!message) {
        return;
    }

    // 添加用户消息到界面
    addChatMessage('user', message);
    chatInput.value = '';

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                session_id: chatSessionId
            })
        });

        const result = await response.json();

        if (result.success) {
            addChatMessage('assistant', result.data.content);
        } else {
            addChatMessage('assistant', '抱歉，我遇到了一些问题：' + result.error);
        }
    } catch (error) {
        console.error('Error:', error);
        addChatMessage('assistant', '网络错误，请稍后重试');
    }
}

// 添加聊天消息到界面
function addChatMessage(role, content) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role}`;

    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-${role === 'user' ? 'user' : 'robot'}"></i>
        </div>
        <div class="message-content">
            ${formatText(content)}
        </div>
    `;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// 格式化文本内容
function formatText(text) {
    // 将换行符转换为 <br>
    return text.replace(/\n/g, '<br>');
}

// 处理聊天输入框回车事件
function handleChatKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// 清空聊天记录
function clearChat() {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = `
        <div class="chat-message assistant">
            <div class="message-avatar">
                <i class="fas fa-robot"></i>
            </div>
            <div class="message-content">
                <p>你好！我是思政课程教学设计助手。我可以帮你：</p>
                <ul>
                    <li>生成完整的教学设计方案</li>
                    <li>推荐知识点和教学案例</li>
                    <li>优化和改进教学方案</li>
                    <li>导出多种格式的教学文档</li>
                </ul>
                <p>有什么可以帮助你的吗？</p>
            </div>
        </div>
    `;

    // 重新生成会话ID
    chatSessionId = generateSessionId();
    showToast('对话已清空', 'success');
}

// 显示帮助
function showHelp() {
    document.getElementById('helpModal').style.display = 'flex';
}

// 关闭帮助
function closeHelp() {
    document.getElementById('helpModal').style.display = 'none';
}

// 点击模态框外部关闭
document.getElementById('helpModal').addEventListener('click', function(e) {
    if (e.target === this) {
        closeHelp();
    }
});

// 显示 Toast 提示
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;

    // 设置颜色
    toast.style.backgroundColor = type === 'success' ? 'var(--success-color)' :
                                   type === 'error' ? 'var(--danger-color)' :
                                   'var(--text-primary)';

    toast.style.display = 'block';

    // 3秒后自动隐藏
    setTimeout(() => {
        toast.style.display = 'none';
    }, 3000);
}

// 格式化时间
function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;

    if (diff < 60000) { // 1分钟内
        return '刚刚';
    } else if (diff < 3600000) { // 1小时内
        return Math.floor(diff / 60000) + '分钟前';
    } else if (diff < 86400000) { // 24小时内
        return Math.floor(diff / 3600000) + '小时前';
    } else {
        return date.toLocaleDateString('zh-CN');
    }
}

// 显示模板
function showTemplate() {
    showToast('模板功能开发中...', 'info');
}

// 显示示例
function showExamples() {
    showToast('教学示例功能开发中...', 'info');
}

// 显示资源库
function showResources() {
    showToast('资源库功能开发中...', 'info');
}
