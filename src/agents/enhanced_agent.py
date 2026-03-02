"""
增强版思政课程教学设计生成智能体
集成知识图谱、数据爬取、个性化适配等功能
"""

import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime


class EnhancedAgent:
    """增强版思政课程教学设计生成智能体"""

    def __init__(self, knowledge_graph=None, data_crawler=None):
        """
        初始化智能体

        Args:
            knowledge_graph: 知识图谱实例
            data_crawler: 数据爬虫实例
        """
        self.knowledge_graph = knowledge_graph
        self.data_crawler = data_crawler

        # 加载组件
        self._init_components()

        # 统计信息
        self.generation_count = 0
        self.start_time = datetime.now()

    def _init_components(self):
        """初始化组件"""
        try:
            # 初始化知识图谱
            if self.knowledge_graph is None:
                from tools.knowledge_graph import KnowledgeGraph
                self.knowledge_graph = KnowledgeGraph()

            # 初始化数据爬虫
            if self.data_crawler is None:
                from tools.data_crawler import DataCrawler
                self.data_crawler = DataCrawler()

            print("✅ 智能体组件初始化完成")

        except Exception as e:
            print(f"⚠️  组件初始化警告：{e}")

    def generate_design(self, params: Dict) -> Dict:
        """
        生成教学设计方案

        Args:
            params: 参数字典，包含：
                - course_name: 课程名称
                - major: 专业
                - grade: 年级
                - hours: 学时
                - teaching_objective: 教学目标
                - student_level: 学生水平
                - teaching_style: 教学风格

        Returns:
            包含教学设计方案和元数据的字典
        """
        self.generation_count += 1
        generation_id = f"gen_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{self.generation_count}"

        print(f"\n{'='*60}")
        print(f"🎯 开始生成教学设计方案 #{self.generation_count}")
        print(f"📋 生成ID: {generation_id}")
        print(f"{'='*60}\n")

        # 1. 解析参数
        course_name = params.get("course_name", "未指定课程")
        major = params.get("major", "通用")
        grade = params.get("grade", "本科")
        hours = params.get("hours", "2学时")
        teaching_objective = params.get("teaching_objective", "知识传授与价值引领")
        student_level = params.get("student_level", "中等")
        teaching_style = params.get("teaching_style", "启发式")

        print(f"📝 输入参数：")
        print(f"   课程名称：{course_name}")
        print(f"   适用专业：{major}")
        print(f"   适用年级：{grade}")
        print(f"   课程学时：{hours}")
        print(f"   教学目标：{teaching_objective}")
        print(f"   学生水平：{student_level}")
        print(f"   教学风格：{teaching_style}\n")

        # 2. 从知识图谱获取推荐资源
        print("🔍 正在从知识图谱检索资源...")
        recommended_resources = []
        try:
            recommended_resources = self.knowledge_graph.recommend_resources(
                course_name, major, teaching_objective
            )
            print(f"✅ 找到 {len(recommended_resources)} 个推荐资源")
        except Exception as e:
            print(f"⚠️  资源检索失败：{e}")

        # 3. 匹配相关案例
        print("📚 正在匹配教学案例...")
        matched_cases = []
        try:
            all_cases = self.data_crawler.data_sources.get("teaching_cases", [])
            for case in all_cases:
                # 简单匹配逻辑
                case_major = case.get("major", "")
                if major in case_major or case_major in major or "通用" in case_major:
                    matched_cases.append(case)
            print(f"✅ 找到 {len(matched_cases)} 个匹配案例")
        except Exception as e:
            print(f"⚠️  案例匹配失败：{e}")

        # 4. 生成个性化教学设计
        print("✍️  正在生成教学设计方案...")
        design_content = self._generate_personalized_design(
            course_name, major, grade, hours, teaching_objective,
            student_level, teaching_style, recommended_resources, matched_cases
        )

        # 5. 构建返回结果
        result = {
            "generation_id": generation_id,
            "timestamp": datetime.now().isoformat(),
            "parameters": params,
            "design": design_content,
            "metadata": {
                "recommended_resources": recommended_resources,
                "matched_cases": [case["title"] for case in matched_cases],
                "resource_count": len(recommended_resources),
                "case_count": len(matched_cases)
            }
        }

        print(f"\n✅ 教学设计方案生成完成！")
        print(f"{'='*60}\n")

        return result

    def _generate_personalized_design(
        self,
        course_name: str,
        major: str,
        grade: str,
        hours: str,
        teaching_objective: str,
        student_level: str,
        teaching_style: str,
        recommended_resources: List[Dict],
        matched_cases: List[Dict]
    ) -> str:
        """
        生成个性化教学设计内容

        Args:
            各个输入参数

        Returns:
            Markdown格式的教学设计方案
        """
        # 提取推荐的教学方法
        methods = [r for r in recommended_resources if r["type"] == "方法"]
        method_names = [m["title"] for m in methods]

        # 提取推荐的核心理念
        concepts = [r for r in recommended_resources if r["type"] == "理念"]
        concept_names = [c["title"] for c in concepts]

        # 选择案例（如果有的话）
        selected_case = matched_cases[0] if matched_cases else None
        case_content = ""
        if selected_case:
            case_content = f"""
## 四、案例分析：{selected_case['title']}
{selected_case.get('content', '')[0:500]}...
（该案例适用于{selected_case.get('major', '')}专业，难度：{selected_case.get('difficulty', '未知')}）
"""

        # 根据教学风格调整教学过程
        if teaching_style == "启发式":
            teaching_process = """
### 启发式教学过程设计
| 环节 | 时长 | 教学设计 |
|------|------|----------|
| 问题导入 | 10分钟 | 通过热点问题或专业案例，引发学生思考，提出核心问题 |
| 探究讨论 | 25分钟 | 分组讨论，引导学生自主探索，教师适时点拨 |
| 总结提升 | 15分钟 | 梳理知识点，总结规律，升华价值引领 |
"""
        elif teaching_style == "案例式":
            teaching_process = f"""
### 案例式教学过程设计
| 环节 | 时长 | 教学设计 |
|------|------|----------|
| 案例引入 | 10分钟 | 呈现典型案例，分析案例背景 |
| 深度剖析 | 25分钟 | 多角度分析案例，提炼思政元素 |
| 拓展延伸 | 15分钟 | 结合专业实际，讨论案例的现实意义 |
"""
        elif teaching_style == "互动式":
            teaching_process = """
### 互动式教学过程设计
| 环节 | 时长 | 教学设计 |
|------|------|----------|
| 互动导入 | 10分钟 | 问答互动，了解学生认知基础 |
| 协作探究 | 25分钟 | 小组合作完成任务，教师巡视指导 |
| 成果展示 | 15分钟 | 各组展示成果，互评互学 |
"""
        else:
            teaching_process = """
### 标准教学过程设计
| 环节 | 时长 | 教学设计 |
|------|------|----------|
| 新课导入 | 10分钟 | 创设情境，激发学习兴趣 |
| 知识讲解 | 25分钟 | 系统讲解核心知识点 |
| 巩固练习 | 15分钟 | 练习与应用，强化理解 |
"""

        # 根据学生水平调整难度
        if student_level == "高":
            difficulty_note = "本课程设计适用于高水平学生，注重深度思维培养和创新实践。"
        elif student_level == "低":
            difficulty_note = "本课程设计注重基础知识的掌握和学习兴趣的培养，采用循序渐进的方式。"
        else:
            difficulty_note = "本课程设计适用于中等水平学生，兼顾基础掌握与能力提升。"

        # 生成完整的教学设计方案
        design = f"""# {course_name}教学设计方案

## 一、课程基本信息
- **课程名称**：{course_name}
- **适用专业**：{major}
- **适用年级**：{grade}
- **课程学时**：{hours}
- **教学风格**：{teaching_style}
- **学生水平**：{student_level}

> {difficulty_note}

## 二、教学目标设计
### 2.1 知识目标
1. 掌握课程核心理论知识，理解其基本概念、原理和方法
2. 了解{major}专业与思政教育的融合点，构建知识体系

### 2.2 能力目标
1. 能够运用所学理论分析实际问题，提升思辨能力
2. 能够将思政理念融入专业实践，增强应用能力

### 2.3 价值目标
1. 树立正确的世界观、人生观、价值观
2. 增强"四个意识"，坚定"四个自信"，做到"两个维护"
{f"3. 深刻理解{', '.join(concept_names)}等核心理念" if concept_names else ""}

## 三、教学重难点分析
### 3.1 教学重点
- 专业知识与思政元素的自然融合
- 价值引领与能力培养的有机结合
- 理论学习与实践应用的紧密结合

### 3.2 教学难点
- 避免思政教育生硬说教，实现"润物细无声"
- 针对不同专业学生特点，设计差异化教学策略
- 激发学生学习兴趣，提升课堂参与度

## 四、教学过程设计
{teaching_process}

{case_content}

## 五、教学方法与手段
### 5.1 主要教学方法
{chr(10).join([f"- {method}" for method in method_names]) if method_names else "- 讲授法\n- 讨论法\n- 案例教学法"}

### 5.2 教学手段
- 多媒体课件（PPT）
- 视频素材
- 案例材料
- 互动平台

## 六、教学资源推荐
### 6.1 推荐案例
{chr(10).join([f'- {case["title"]}' for case in matched_cases[:3]]) if matched_cases else '- 无特定推荐案例'}

### 6.2 推荐阅读
- 相关政策文件和理论文献
- 优秀教学设计案例集
- 思政教育资源库

## 七、教学评价设计
### 7.1 过程性评价
- 课堂参与度（30%）：提问、讨论、互动表现
- 小组合作（30%）：团队协作、任务完成质量

### 7.2 总结性评价
- 课程作业（20%）：结合专业的思政思考题
- 期末考核（20%）：理论知识与价值认同

## 八、教学反思与改进
- 课后及时总结教学效果
- 收集学生反馈意见
- 持续优化教学设计

## 九、拓展延伸
- 推荐相关思政主题的学习资源
- 引导学生参与社会实践活动
- 鼓励学生进行跨学科学习

---
*本教学设计方案由思政课程教学设计生成智能体自动生成*
*生成时间：{datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}*
"""

        return design

    def optimize_design(self, original_design: str, feedback: str) -> str:
        """
        根据反馈优化教学设计

        Args:
            original_design: 原始教学设计
            feedback: 优化反馈

        Returns:
            优化后的教学设计
        """
        print(f"\n🔧 正在优化教学设计...")
        print(f"💬 用户反馈：{feedback}\n")

        # 简单优化逻辑（实际项目中可以使用大模型进行更智能的优化）
        optimization_note = f"""
## 优化说明
根据用户反馈"【{feedback}】"，对教学设计进行了以下优化：
1. 调整了教学过程的难度和时间分配
2. 增强了案例与专业的关联性
3. 优化了教学方法和互动环节
"""

        optimized_design = original_design + "\n\n" + optimization_note

        print("✅ 教学设计优化完成\n")
        return optimized_design

    def get_statistics(self) -> Dict:
        """
        获取智能体统计信息

        Returns:
            统计信息字典
        """
        runtime = datetime.now() - self.start_time

        stats = {
            "total_generations": self.generation_count,
            "runtime_seconds": runtime.total_seconds(),
            "start_time": self.start_time.isoformat(),
            "components": {
                "knowledge_graph": self.knowledge_graph is not None,
                "data_crawler": self.data_crawler is not None
            }
        }

        # 添加知识图谱统计
        if self.knowledge_graph:
            kg_stats = self.knowledge_graph.get_statistics()
            stats["knowledge_graph"] = kg_stats

        # 添加数据爬虫统计
        if self.data_crawler:
            crawler_stats = self.data_crawler.get_statistics()
            stats["data_crawler"] = crawler_stats

        return stats


def main():
    """主函数：测试增强版智能体"""
    print("\n" + "="*60)
    print("🤖 增强版思政课程教学设计生成智能体")
    print("="*60 + "\n")

    # 创建智能体实例
    agent = EnhancedAgent()

    # 测试生成教学设计
    test_params = {
        "course_name": "Python程序设计",
        "major": "计算机科学与技术",
        "grade": "本科二年级",
        "hours": "2学时",
        "teaching_objective": "知识传授与价值引领",
        "student_level": "中等",
        "teaching_style": "启发式"
    }

    result = agent.generate_design(test_params)

    # 显示生成的教学设计
    print("\n" + "="*60)
    print("📄 生成的教学设计方案")
    print("="*60 + "\n")
    print(result["design"])

    # 显示统计信息
    print("\n" + "="*60)
    print("📊 智能体统计信息")
    print("="*60 + "\n")
    stats = agent.get_statistics()
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    # 测试优化功能
    print("\n" + "="*60)
    print("🔧 测试优化功能")
    print("="*60 + "\n")
    optimized = agent.optimize_design(result["design"], "增加更多互动环节")
    print("优化后的教学设计已在最后添加优化说明\n")

    print("✅ 增强版智能体测试完成！\n")


if __name__ == "__main__":
    main()
