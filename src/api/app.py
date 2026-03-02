"""
思政课程教学设计生成系统 - Flask 后端 API
提供教学设计生成、历史记录管理、多格式导出等功能
"""

import sys
import os

# 确保当前目录在 sys.path 中
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(current_dir)
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

# 导入智能体
from agents.agent import build_agent
from storage.database.teaching_design_db import TeachingDesignDB

# 导入 LangChain 消息类型
try:
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    print("✅ LangChain messages imported successfully")
except ImportError as e:
    print(f"❌ Error importing langchain_core.messages: {e}")
    raise

# 创建 Flask 应用
app = Flask(__name__,
            template_folder='../../templates',
            static_folder='../../static')
CORS(app)

# 全局变量：存储智能体实例和对话历史
agent_instance = None
conversation_sessions: Dict[str, List[Dict]] = {}

def get_agent():
    """获取智能体实例（单例模式）"""
    global agent_instance
    if agent_instance is None:
        agent_instance = build_agent()
    return agent_instance

def format_response(content: str) -> str:
    """格式化响应内容"""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        if content and isinstance(content[0], str):
            return " ".join(content)
        else:
            text_parts = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            return " ".join(text_parts)
    return str(content)

@app.route('/')
def index():
    """返回首页"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/generate', methods=['POST'])
def generate_design():
    """
    生成教学设计方案

    请求体：
    {
        "course_name": "课程名称",
        "major": "适用专业",
        "grade": "适用年级",
        "hours": "学时",
        "teaching_objective": "教学目标",
        "session_id": "会话ID（可选，用于多轮对话）"
    }
    """
    try:
        data = request.get_json()

        # 获取参数
        course_name = data.get('course_name', '')
        major = data.get('major', '')
        grade = data.get('grade', '')
        hours = data.get('hours', '')
        teaching_objective = data.get('teaching_objective', '')
        session_id = data.get('session_id', str(uuid.uuid4()))

        # 构建提示词
        prompt_parts = []
        if course_name:
            prompt_parts.append(f"课程名称：{course_name}")
        if major:
            prompt_parts.append(f"适用专业：{major}")
        if grade:
            prompt_parts.append(f"适用年级：{grade}")
        if hours:
            prompt_parts.append(f"课程学时：{hours}")
        if teaching_objective:
            prompt_parts.append(f"教学目标：{teaching_objective}")

        prompt = "请" + "，".join(prompt_parts) + "，设计一堂完整的思政课程教学方案。"

        # 获取或创建会话历史
        if session_id not in conversation_sessions:
            conversation_sessions[session_id] = []

        session_messages = conversation_sessions[session_id]

        # 构建消息列表
        messages = []

        # 添加历史消息（保留最近10条）
        for msg in session_messages[-10:]:
            if msg['role'] == 'user':
                messages.append(HumanMessage(content=msg['content']))
            elif msg['role'] == 'assistant':
                messages.append(AIMessage(content=msg['content']))

        # 添加当前消息
        messages.append(HumanMessage(content=prompt))

        # 调用智能体
        agent = get_agent()
        response = agent.invoke({
            "messages": messages,
            "configurable": {
                "thread_id": session_id
            }
        })

        # 提取响应内容
        result_content = format_response(response.content)

        # 保存到历史记录
        conversation_sessions[session_id].append({
            'role': 'user',
            'content': prompt,
            'timestamp': datetime.now().isoformat()
        })
        conversation_sessions[session_id].append({
            'role': 'assistant',
            'content': result_content,
            'timestamp': datetime.now().isoformat()
        })

        return jsonify({
            'success': True,
            'data': {
                'content': result_content,
                'session_id': session_id
            }
        })

    except Exception as e:
        print(f"Error in generate_design: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    普通聊天接口（用于知识关联、方案优化等功能）

    请求体：
    {
        "message": "用户消息",
        "session_id": "会话ID（可选）"
    }
    """
    try:
        data = request.get_json()
        message = data.get('message', '')
        session_id = data.get('session_id', str(uuid.uuid4()))

        if not message:
            return jsonify({
                'success': False,
                'error': '消息内容不能为空'
            }), 400

        # 获取或创建会话历史
        if session_id not in conversation_sessions:
            conversation_sessions[session_id] = []

        session_messages = conversation_sessions[session_id]

        # 构建消息列表
        messages = []

        # 添加历史消息（保留最近10条）
        for msg in session_messages[-10:]:
            if msg['role'] == 'user':
                messages.append(HumanMessage(content=msg['content']))
            elif msg['role'] == 'assistant':
                messages.append(AIMessage(content=msg['content']))

        # 添加当前消息
        messages.append(HumanMessage(content=message))

        # 调用智能体
        agent = get_agent()
        response = agent.invoke({
            "messages": messages,
            "configurable": {
                "thread_id": session_id
            }
        })

        # 提取响应内容
        result_content = format_response(response.content)

        # 保存到历史记录
        conversation_sessions[session_id].append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })
        conversation_sessions[session_id].append({
            'role': 'assistant',
            'content': result_content,
            'timestamp': datetime.now().isoformat()
        })

        return jsonify({
            'success': True,
            'data': {
                'content': result_content,
                'session_id': session_id
            }
        })

    except Exception as e:
        print(f"Error in chat: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export', methods=['POST'])
def export_design():
    """
    导出教学设计方案

    请求体：
    {
        "content": "教学设计内容",
        "format": "markdown" | "json",
        "filename": "文件名（可选）"
    }
    """
    try:
        data = request.get_json()
        content = data.get('content', '')
        format_type = data.get('format', 'markdown')
        filename = data.get('filename', f'教学设计_{datetime.now().strftime("%Y%m%d_%H%M%S")}')

        if not content:
            return jsonify({
                'success': False,
                'error': '内容不能为空'
            }), 400

        if format_type == 'json':
            # 如果是 JSON 格式，尝试解析并格式化
            try:
                # 检查内容是否已经是 JSON
                if content.strip().startswith('{'):
                    json_data = json.loads(content)
                    formatted_content = json.dumps(json_data, ensure_ascii=False, indent=2)
                else:
                    # 尝试让 AI 转换为 JSON
                    agent = get_agent()
                    response = agent.invoke({
                        "messages": [HumanMessage(content=f"请将以下教学设计内容转换为JSON格式：\n\n{content}")],
                        "configurable": {
                            "thread_id": "export_" + str(uuid.uuid4())
                        }
                    })
                    formatted_content = format_response(response.content)
                filename = f"{filename}.json"
            except Exception as e:
                formatted_content = content
                filename = f"{filename}.json"
        else:
            # Markdown 格式
            formatted_content = content
            filename = f"{filename}.md"

        return jsonify({
            'success': True,
            'data': {
                'content': formatted_content,
                'filename': filename,
                'format': format_type
            }
        })

    except Exception as e:
        print(f"Error in export_design: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """获取历史记录"""
    try:
        session_id = request.args.get('session_id')

        if session_id and session_id in conversation_sessions:
            history = conversation_sessions[session_id]
        else:
            # 返回所有会话的摘要
            history = []
            for sid, messages in conversation_sessions.items():
                if messages:
                    history.append({
                        'session_id': sid,
                        'timestamp': messages[-1].get('timestamp'),
                        'last_message': messages[-1].get('content', '')[:100] + '...'
                    })

        return jsonify({
            'success': True,
            'data': history
        })

    except Exception as e:
        print(f"Error in get_history: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/history', methods=['DELETE'])
def delete_history():
    """删除历史记录"""
    try:
        session_id = request.args.get('session_id')

        if session_id and session_id in conversation_sessions:
            del conversation_sessions[session_id]
        else:
            # 清空所有历史
            conversation_sessions.clear()

        return jsonify({
            'success': True,
            'message': '历史记录已删除'
        })

    except Exception as e:
        print(f"Error in delete_history: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/sessions', methods=['GET'])
def list_sessions():
    """列出所有会话"""
    try:
        sessions = []
        for sid, messages in conversation_sessions.items():
            if messages:
                # 获取第一条用户消息作为标题
                first_user_msg = next((m for m in messages if m['role'] == 'user'), None)
                title = first_user_msg['content'][:50] + '...' if first_user_msg else '未命名会话'

                sessions.append({
                    'session_id': sid,
                    'title': title,
                    'timestamp': messages[-1].get('timestamp'),
                    'message_count': len(messages)
                })

        # 按时间倒序排列
        sessions.sort(key=lambda x: x['timestamp'], reverse=True)

        return jsonify({
            'success': True,
            'data': sessions
        })

    except Exception as e:
        print(f"Error in list_sessions: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== 新增API路由 ====================

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """获取系统统计数据"""
    try:
        # 从数据库获取统计
        db = TeachingDesignDB()
        db_stats = db.get_statistics()
        db.close()

        return jsonify({
            'success': True,
            'data': db_stats
        })
    except Exception as e:
        print(f"Error in get_statistics: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/designs', methods=['GET'])
def list_designs():
    """列出教学设计方案"""
    try:
        db = TeachingDesignDB()
        filters = {
            'course_name': request.args.get('course_name'),
            'major': request.args.get('major'),
            'grade': request.args.get('grade')
        }
        filters = {k: v for k, v in filters.items() if v}

        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))

        designs = db.list_designs(filters=filters, limit=limit, offset=offset)
        db.close()

        return jsonify({
            'success': True,
            'data': designs
        })
    except Exception as e:
        print(f"Error in list_designs: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/designs/<design_id>', methods=['GET'])
def get_design(design_id):
    """获取单个教学设计方案"""
    try:
        db = TeachingDesignDB()
        design = db.get_design(design_id)
        db.close()

        if design:
            return jsonify({
                'success': True,
                'data': design
            })
        else:
            return jsonify({
                'success': False,
                'error': '教学设计不存在'
            }), 404
    except Exception as e:
        print(f"Error in get_design: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/data/crawl', methods=['POST'])
def crawl_data():
    """爬取数据"""
    try:
        from tools.data_crawler import DataCrawler

        data_type = request.json.get('data_type', 'all')  # all, policy_docs, teaching_cases, academic_papers, hot_topics

        crawler = DataCrawler()

        if data_type == 'all':
            data = crawler.crawl_all()
        else:
            # 爬取指定类型的数据
            if data_type == 'policy_docs':
                data = {data_type: crawler.crawl_policy_docs()}
            elif data_type == 'teaching_cases':
                data = {data_type: crawler.crawl_teaching_cases()}
            elif data_type == 'academic_papers':
                data = {data_type: crawler.crawl_academic_papers()}
            elif data_type == 'hot_topics':
                data = {data_type: crawler.crawl_hot_topics()}
            else:
                return jsonify({
                    'success': False,
                    'error': f'未知的数据类型: {data_type}'
                }), 400

        return jsonify({
            'success': True,
            'data': data,
            'message': f'成功爬取{data_type}数据'
        })
    except Exception as e:
        print(f"Error in crawl_data: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/knowledge-graph', methods=['GET'])
def get_knowledge_graph():
    """获取知识图谱数据"""
    try:
        from tools.knowledge_graph import KnowledgeGraph

        kg = KnowledgeGraph()

        # 如果图谱为空，则构建
        if not kg.nodes:
            return jsonify({
                'success': False,
                'error': '知识图谱为空，请先爬取数据并构建知识图谱'
            }), 400

        # 生成可视化数据
        viz_data = kg.visualize()

        return jsonify({
            'success': True,
            'data': viz_data
        })
    except Exception as e:
        print(f"Error in get_knowledge_graph: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/knowledge-graph/search', methods=['GET'])
def search_knowledge_graph():
    """搜索知识图谱"""
    try:
        from tools.knowledge_graph import KnowledgeGraph

        keyword = request.args.get('keyword', '')
        node_type = request.args.get('node_type')

        if not keyword:
            return jsonify({
                'success': False,
                'error': '关键词不能为空'
            }), 400

        kg = KnowledgeGraph()
        results = kg.search_nodes(keyword, node_type)

        return jsonify({
            'success': True,
            'data': [node.to_dict() for node in results]
        })
    except Exception as e:
        print(f"Error in search_knowledge_graph: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/knowledge-graph/recommend', methods=['POST'])
def recommend_resources():
    """资源推荐"""
    try:
        from tools.knowledge_graph import KnowledgeGraph

        data = request.json
        course_name = data.get('course_name', '')
        major = data.get('major', '')
        teaching_objective = data.get('teaching_objective', '')

        kg = KnowledgeGraph()
        recommendations = kg.recommend_resources(course_name, major, teaching_objective)

        return jsonify({
            'success': True,
            'data': recommendations
        })
    except Exception as e:
        print(f"Error in recommend_resources: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/evaluate', methods=['POST'])
def evaluate_design():
    """评估教学设计"""
    try:
        from tools.evaluation import Evaluator

        data = request.json
        design_content = data.get('design_content', '')
        metadata = data.get('metadata', {})

        if not design_content:
            return jsonify({
                'success': False,
                'error': '教学设计内容不能为空'
            }), 400

        evaluator = Evaluator()
        result = evaluator.evaluate_design(design_content, metadata)

        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        print(f"Error in evaluate_design: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """提交学生反馈"""
    try:
        from tools.evaluation import Evaluator

        data = request.json
        design_id = data.get('design_id', '')
        feedback_data = {
            'satisfaction': data.get('satisfaction', 5),
            'participation': data.get('participation', 5),
            'understandability': data.get('understandability', 5),
            'interest': data.get('interest', 5),
            'comments': data.get('comments', '')
        }

        if not design_id:
            return jsonify({
                'success': False,
                'error': '教学设计ID不能为空'
            }), 400

        evaluator = Evaluator()
        result = evaluator.collect_student_feedback(design_id, feedback_data)

        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        print(f"Error in submit_feedback: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== 启动服务 ====================

if __name__ == '__main__':
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    print("🚀 思政课程教学设计生成系统启动中...")
    print(f"📁 工作目录: {workspace_path}")
    print("🌐 服务地址: http://0.0.0.0:5000")

    # 启动 Flask 服务
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
