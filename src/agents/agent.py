"""
思政课程教学设计生成智能体 - 主入口
集成增强版智能体功能，支持知识图谱、数据爬取、个性化适配
"""

import os
import json
from typing import Annotated, Optional, Any


# ===================== 本地兼容层：模拟所有缺失依赖 =====================
# 模拟 langchain_core.messages
class AnyMessage:
    def __init__(self, content: str, role: str = "user"):
        self.content = content
        self.role = role


class HumanMessage(AnyMessage):
    def __init__(self, content: str):
        super().__init__(content, role="user")


class AIMessage(AnyMessage):
    def __init__(self, content: str):
        super().__init__(content, role="assistant")


# 模拟 langgraph 相关
class MockMessagesState:
    messages: list[AnyMessage] = []


MessagesState = MockMessagesState


def add_messages(old: list[AnyMessage], new: list[AnyMessage]) -> list[AnyMessage]:
    return old + new


# 模拟扣子平台专属模块
def default_headers(ctx=None):
    return {"User-Agent": "Local-Test/1.0"}


class MockMemorySaver:
    def save(self, *args, **kwargs):
        pass

    def load(self, *args, **kwargs):
        return None


def get_memory_saver():
    return MockMemorySaver()


# ===================== 核心代码：增强版智能体 =====================
LLM_CONFIG = "config/agent_llm_config.json"
MAX_MESSAGES = 40  # 默认保留最近 20 轮对话 (40 条消息)


def _windowed_messages(old: list[AnyMessage], new: list[AnyMessage]) -> list[AnyMessage]:
    """滑动窗口: 只保留最近 MAX_MESSAGES 条消息"""
    combined = add_messages(old, new)
    return combined[-MAX_MESSAGES:]


class AgentState:
    messages: Annotated[list[AnyMessage], _windowed_messages]

    def __init__(self):
        self.messages = []


def build_agent(ctx: Optional[dict] = None):
    """
    构建思政课程教学设计生成智能体（增强版）

    支持功能：
    - 知识图谱辅助资源推荐
    - 个性化教学设计生成
    - 教学案例自动匹配
    - 教学效果优化
    """
    try:
        # 尝试使用增强版智能体
        from enhanced_agent import EnhancedAgent

        print("✅ 使用增强版智能体（支持知识图谱和数据爬取）")
        agent = EnhancedAgent()

        class EnhancedAgentWrapper:
            def invoke(self, params: dict) -> Any:
                """包装增强版智能体，兼容原有接口"""
                messages = params.get("messages", [])
                user_input = ""
                if messages:
                    last_msg = messages[-1]
                    user_input = last_msg.content if hasattr(last_msg, 'content') else str(last_msg)

                # 解析用户输入（简单的参数提取逻辑）
                params_dict = {
                    "course_name": "未指定课程",
                    "major": "通用",
                    "grade": "本科",
                    "hours": "2学时",
                    "teaching_objective": "知识传授与价值引领",
                    "student_level": "中等",
                    "teaching_style": "启发式"
                }

                # 从用户输入中提取参数（简单实现）
                if "Python" in user_input or "编程" in user_input:
                    params_dict["course_name"] = "Python程序设计"
                    params_dict["major"] = "计算机科学与技术"
                elif "马克思主义" in user_input:
                    params_dict["course_name"] = "马克思主义基本原理"
                elif "思想道德" in user_input:
                    params_dict["course_name"] = "思想道德与法治"

                # 生成教学设计
                result = agent.generate_design(params_dict)

                # 返回兼容格式
                class Response:
                    def __init__(self, content: str):
                        self.content = content
                        self.messages = [AIMessage(content)]

                    def stream(self, *args, **kwargs):
                        """模拟流式输出"""
                        from langchain_core.messages import AIMessageChunk
                        yield AIMessageChunk(content=self.content)

                return Response(result["design"])

        return EnhancedAgentWrapper()

    except Exception as e:
        print(f"⚠️  增强版智能体加载失败，使用基础版本：{e}")

        # 回退到基础版智能体
        class LocalMockAgent:
            def invoke(self, params: dict) -> Any:
                """本地模拟智能体：直接返回预设教学设计"""
                # 解析用户输入
                messages = params.get("messages", [])
                user_input = ""
                if messages:
                    last_msg = messages[-1]
                    user_input = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

                # 预设思政教学设计模板
                response_content = f"""# 思政课程教学设计方案
## 需求匹配
{user_input or '未指定具体需求'}

## 一、教学目标
1. 知识目标：掌握课程核心知识点，理解专业与思政融合的底层逻辑；
2. 能力目标：能结合专业案例分析思政问题，提升思辨与实践能力；
3. 价值目标：落实立德树人根本任务，树立正确的世界观、人生观、价值观。

## 二、教学重难点
- 重点：专业知识与思政元素的自然融合切入点；
- 难点：避免思政教育生硬说教，实现"润物细无声"的价值引领。

## 三、教学过程（2学时）
| 环节         | 时长   | 内容设计                                                                 |
|--------------|--------|--------------------------------------------------------------------------|
| 案例导入     | 5分钟  | 播放专业领域思政案例视频，引发学生兴趣与思考                             |
| 核心讲解     | 45分钟 | 专业知识讲解 + 思政知识点穿插（如：行业规范、家国情怀、社会责任）         |
| 分组讨论     | 30分钟 | 围绕"专业中的思政元素"分组讨论，每组分享1个典型案例                       |
| 总结升华     | 20分钟 | 梳理知识点，引导学生将思政要求融入未来专业学习与职业发展                 |

## 四、案例分析
选取专业领域典型案例（如：华为鸿蒙系统的自主创新、航天工程的家国情怀），结合课程目标进行深度剖析，强化价值引领。

## 五、总结拓展
课后任务：结合本专业，设计1个"思政+专业"的教学片段（300字左右），下节课分享。"""

                # 返回与真实Agent兼容的格式
                class Response:
                    def __init__(self, content: str):
                        self.content = content
                        self.messages = [AIMessage(content)]

                    def stream(self, *args, **kwargs):
                        """模拟流式输出"""
                        from langchain_core.messages import AIMessageChunk
                        yield AIMessageChunk(content=self.content)

                return Response(response_content)

        return LocalMockAgent()


# ===================== 本地测试 =====================
if __name__ == "__main__":
    agent = build_agent()
    test_params = {
        "messages": [HumanMessage(content="设计计算机专业《Python编程》的思政教学设计方案")],
        "configurable": {"thread_id": "test_001"}
    }
    response = agent.invoke(test_params)
    print("=== 本地测试生成结果 ===")
    print(response.content)
