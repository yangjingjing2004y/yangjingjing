"""
思政课程教学效果评估模块
支持教学设计质量评估、学生反馈收集、效果数据分析
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict


class EvaluationCriteria:
    """评估标准类"""

    def __init__(self):
        self.criteria = {
            "教学目标": {
                "weight": 0.15,
                "description": "教学目标是否明确、具体、可达成",
                "indicators": [
                    "目标明确性",
                    "目标具体性",
                    "目标可达成性",
                    "目标层次性"
                ]
            },
            "教学内容": {
                "weight": 0.20,
                "description": "教学内容是否科学、准确、有价值",
                "indicators": [
                    "内容科学性",
                    "价值引领性",
                    "案例适配性",
                    "内容时效性"
                ]
            },
            "教学方法": {
                "weight": 0.15,
                "description": "教学方法是否恰当、多样、有效",
                "indicators": [
                    "方法适用性",
                    "方法多样性",
                    "互动充分性",
                    "时间合理性"
                ]
            },
            "教学过程": {
                "weight": 0.20,
                "description": "教学过程是否流畅、完整、逻辑清晰",
                "indicators": [
                    "过程完整性",
                    "逻辑清晰性",
                    "环节衔接性",
                    "节奏把控性"
                ]
            },
            "思政融合": {
                "weight": 0.20,
                "description": "思政元素融合是否自然、有效",
                "indicators": [
                    "融合自然性",
                    "价值引领性",
                    "专业结合性",
                    "学生认同性"
                ]
            },
            "创新性": {
                "weight": 0.10,
                "description": "教学设计是否具有创新亮点",
                "indicators": [
                    "设计创新性",
                    "形式新颖性",
                    "技术应用性",
                    "特色突出性"
                ]
            }
        }

    def get_criteria(self) -> Dict:
        """获取评估标准"""
        return self.criteria


class Evaluator:
    """教学效果评估器"""

    def __init__(self, criteria: Optional[EvaluationCriteria] = None):
        """
        初始化评估器

        Args:
            criteria: 评估标准
        """
        self.criteria = criteria or EvaluationCriteria()
        self.evaluation_history = []

    def evaluate_design(self, design_content: str, metadata: Optional[Dict] = None) -> Dict:
        """
        评估教学设计方案

        Args:
            design_content: 教学设计内容
            metadata: 元数据（课程、专业等）

        Returns:
            评估结果
        """
        print("📊 正在评估教学设计方案...")

        # 初始化评分
        scores = {}
        total_score = 0.0
        total_weight = 0.0

        # 根据内容质量进行评分（简化版，实际可以使用大模型或更复杂的算法）
        criteria_dict = self.criteria.get_criteria()

        for criterion_name, criterion_info in criteria_dict.items():
            # 简单的评分逻辑：根据内容长度和关键词
            score = self._calculate_criterion_score(design_content, criterion_name)

            scores[criterion_name] = {
                "score": score,
                "weight": criterion_info["weight"],
                "weighted_score": score * criterion_info["weight"],
                "description": criterion_info["description"],
                "indicators": {ind: self._calculate_indicator_score(design_content, ind)
                              for ind in criterion_info["indicators"]}
            }

            total_score += score * criterion_info["weight"]
            total_weight += criterion_info["weight"]

        # 计算总分
        overall_score = total_score / total_weight if total_weight > 0 else 0

        # 生成评估意见
        feedback = self._generate_feedback(scores, overall_score)

        # 构建评估结果
        result = {
            "evaluation_id": f"eval_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "overall_score": round(overall_score, 2),
            "grade": self._get_grade(overall_score),
            "criterion_scores": scores,
            "feedback": feedback,
            "metadata": metadata or {}
        }

        # 保存到历史记录
        self.evaluation_history.append(result)

        print(f"✅ 评估完成，总分：{overall_score:.2f} 分（{self._get_grade(overall_score)}）")
        return result

    def _calculate_criterion_score(self, content: str, criterion_name: str) -> float:
        """
        计算单个维度的得分（简化版）

        Args:
            content: 教学设计内容
            criterion_name: 维度名称

        Returns:
            得分（0-100）
        """
        # 基础分
        base_score = 60.0

        # 根据内容长度加分
        length_score = min(20.0, len(content) / 1000 * 20)

        # 根据关键词加分
        keyword_score = 0.0
        keywords_map = {
            "教学目标": ["教学目标", "知识目标", "能力目标", "价值目标", "掌握", "理解", "树立"],
            "教学内容": ["教学内容", "核心", "重点", "难点", "知识点", "理论"],
            "教学方法": ["教学方法", "讲授", "讨论", "案例", "情境", "互动"],
            "教学过程": ["教学过程", "环节", "导入", "讲解", "讨论", "总结"],
            "思政融合": ["思政", "价值", "引领", "立德树人", "世界观", "人生观", "价值观"],
            "创新性": ["创新", "特色", "新颖", "独特"]
        }

        if criterion_name in keywords_map:
            for keyword in keywords_map[criterion_name]:
                if keyword in content:
                    keyword_score += 2.0

        # 限制关键词得分上限
        keyword_score = min(20.0, keyword_score)

        return min(100.0, base_score + length_score + keyword_score)

    def _calculate_indicator_score(self, content: str, indicator: str) -> float:
        """
        计算指标得分

        Args:
            content: 教学设计内容
            indicator: 指标名称

        Returns:
            得分（0-100）
        """
        # 简化实现：检查指标关键词
        indicator_keywords = {
            "明确性": ["明确", "具体"],
            "具体性": ["具体", "详细"],
            "可达成性": ["达成", "实现"],
            "层次性": ["层次", "递进"],
            "科学性": ["科学", "准确"],
            "价值引领性": ["价值", "引领"],
            "案例适配性": ["案例", "适配"],
            "内容时效性": ["最新", "当前"],
            "适用性": ["适用", "恰当"],
            "多样性": ["多样", "多种"],
            "互动充分性": ["互动", "参与"],
            "时间合理性": ["分钟", "课时"],
            "完整性": ["完整", "全面"],
            "逻辑清晰性": ["逻辑", "清晰"],
            "环节衔接性": ["衔接", "过渡"],
            "节奏把控性": ["节奏", "控制"],
            "融合自然性": ["自然", "融合"],
            "专业结合性": ["专业", "结合"],
            "学生认同性": ["学生", "认同"],
            "设计创新性": ["创新", "设计"],
            "形式新颖性": ["新颖", "形式"],
            "技术应用性": ["技术", "应用"],
            "特色突出性": ["特色", "突出"]
        }

        base_score = 60.0
        if indicator in indicator_keywords:
            for keyword in indicator_keywords[indicator]:
                if keyword in content:
                    base_score += 10.0

        return min(100.0, base_score)

    def _get_grade(self, score: float) -> str:
        """
        根据分数获取等级

        Args:
            score: 分数

        Returns:
            等级（优、良、中、及格、不及格）
        """
        if score >= 90:
            return "优秀"
        elif score >= 80:
            return "良好"
        elif score >= 70:
            return "中等"
        elif score >= 60:
            return "及格"
        else:
            return "不及格"

    def _generate_feedback(self, scores: Dict, overall_score: float) -> Dict:
        """
        生成评估意见

        Args:
            scores: 各维度得分
            overall_score: 总分

        Returns:
            评估意见
        """
        strengths = []
        weaknesses = []
        suggestions = []

        # 分析各维度得分
        for criterion_name, criterion_data in scores.items():
            score = criterion_data["score"]
            if score >= 85:
                strengths.append(f"{criterion_name}表现优秀（{score:.1f}分）")
            elif score < 70:
                weaknesses.append(f"{criterion_name}有待提升（{score:.1f}分）")
                suggestions.append(f"建议优化{criterion_name}方面的设计")

        # 生成总体评价
        if overall_score >= 85:
            overall_comment = "整体设计质量优秀，具备较高的教学价值和创新性。"
        elif overall_score >= 75:
            overall_comment = "整体设计质量良好，在多数维度表现较好，部分方面仍有提升空间。"
        elif overall_score >= 60:
            overall_comment = "整体设计基本达标，需要进一步优化和完善。"
        else:
            overall_comment = "整体设计质量有待提升，需要在多个维度进行改进。"

        feedback = {
            "overall_comment": overall_comment,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "priority_improvements": self._get_priority_improvements(scores)
        }

        return feedback

    def _get_priority_improvements(self, scores: Dict) -> List[str]:
        """
        获取优先改进项

        Args:
            scores: 各维度得分

        Returns:
            优先改进项列表
        """
        improvements = []
        for criterion_name, criterion_data in scores.items():
            if criterion_data["score"] < 70:
                improvements.append(criterion_name)

        # 按权重排序
        improvements.sort(key=lambda x: scores[x]["weight"], reverse=True)

        return improvements[:3]

    def collect_student_feedback(self, design_id: str, feedback_data: Dict) -> Dict:
        """
        收集学生反馈

        Args:
            design_id: 教学设计ID
            feedback_data: 反馈数据

        Returns:
            反馈结果
        """
        print(f"📝 收集教学设计 {design_id} 的学生反馈...")

        # 解析反馈数据
        satisfaction = feedback_data.get("satisfaction", 5)  # 满意度 1-10
        participation = feedback_data.get("participation", 5)  # 参与度 1-10
        understandability = feedback_data.get("understandability", 5)  # 可理解性 1-10
        interest = feedback_data.get("interest", 5)  # 兴趣度 1-10
        comments = feedback_data.get("comments", "")

        # 计算平均分
        avg_score = (satisfaction + participation + understandability + interest) / 4

        feedback_result = {
            "feedback_id": f"fb_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "design_id": design_id,
            "timestamp": datetime.now().isoformat(),
            "scores": {
                "satisfaction": satisfaction,
                "participation": participation,
                "understandability": understandability,
                "interest": interest,
                "average": round(avg_score, 2)
            },
            "comments": comments,
            "evaluation": self._evaluate_feedback(avg_score)
        }

        print(f"✅ 学生反馈收集完成，平均分：{avg_score:.2f}")
        return feedback_result

    def _evaluate_feedback(self, avg_score: float) -> Dict:
        """
        评估反馈结果

        Args:
            avg_score: 平均分数

        Returns:
            评估结果
        """
        if avg_score >= 8:
            return {
                "level": "优秀",
                "comment": "学生满意度很高，教学设计效果良好",
                "action": "保持现有教学设计，总结经验"
            }
        elif avg_score >= 6:
            return {
                "level": "良好",
                "comment": "学生满意度较好，教学设计基本达到预期",
                "action": "根据具体反馈进行微调优化"
            }
        elif avg_score >= 4:
            return {
                "level": "一般",
                "comment": "学生满意度一般，教学设计需要进一步改进",
                "action": "重点分析学生意见，优化教学设计"
            }
        else:
            return {
                "level": "较差",
                "comment": "学生满意度较低，教学设计存在明显问题",
                "action": "重新审视和调整教学设计方案"
            }

    def get_evaluation_statistics(self) -> Dict:
        """
        获取评估统计信息

        Returns:
            统计信息
        """
        if not self.evaluation_history:
            return {"message": "暂无评估数据"}

        # 计算平均分
        avg_scores = []
        grade_distribution = defaultdict(int)

        for eval_result in self.evaluation_history:
            avg_scores.append(eval_result["overall_score"])
            grade_distribution[eval_result["grade"]] += 1

        avg_score = sum(avg_scores) / len(avg_scores)

        statistics = {
            "total_evaluations": len(self.evaluation_history),
            "average_score": round(avg_score, 2),
            "grade_distribution": dict(grade_distribution),
            "highest_score": max(avg_scores),
            "lowest_score": min(avg_scores),
            "recent_trend": avg_scores[-5:] if len(avg_scores) >= 5 else avg_scores
        }

        return statistics

    def export_evaluation_report(self, output_file: str = "assets/data/evaluation_report.json"):
        """
        导出评估报告

        Args:
            output_file: 输出文件路径
        """
        report = {
            "report_id": f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "statistics": self.get_evaluation_statistics(),
            "evaluation_history": self.evaluation_history[-10:]  # 最近10次评估
        }

        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"📄 评估报告已导出到：{output_file}")
        return report


def main():
    """主函数：测试评估模块"""
    print("\n" + "="*60)
    print("📊 思政课程教学效果评估系统")
    print("="*60 + "\n")

    # 创建评估器
    evaluator = Evaluator()

    # 测试评估功能
    test_design = """
# Python程序设计课程教学设计方案

## 一、教学目标
1. 知识目标：掌握Python基本语法和编程思想
2. 能力目标：能够运用Python解决实际问题
3. 价值目标：树立创新精神，培养工匠精神

## 二、教学内容
Python语言基础、数据结构、函数编程
结合华为鸿蒙系统案例，讲解自主创新的重要性

## 三、教学方法
案例教学法、讨论法、实践操作

## 四、教学过程
1. 案例导入（10分钟）
2. 知识讲解（25分钟）
3. 实践操作（15分钟）

## 五、思政融合
通过华为案例，培养学生的家国情怀和创新精神
    """

    metadata = {
        "course_name": "Python程序设计",
        "major": "计算机科学与技术",
        "grade": "本科二年级"
    }

    # 执行评估
    evaluation_result = evaluator.evaluate_design(test_design, metadata)

    # 显示评估结果
    print("\n" + "="*60)
    print("📄 评估结果")
    print("="*60 + "\n")
    print(f"总分：{evaluation_result['overall_score']} 分（{evaluation_result['grade']}）")
    print(f"\n各维度得分：")
    for criterion, data in evaluation_result['criterion_scores'].items():
        print(f"  {criterion}：{data['score']:.1f}分（权重{data['weight']*100}%）")

    print(f"\n反馈意见：")
    feedback = evaluation_result['feedback']
    print(f"  总体评价：{feedback['overall_comment']}")
    if feedback['strengths']:
        print(f"  优点：{', '.join(feedback['strengths'])}")
    if feedback['weaknesses']:
        print(f"  不足：{', '.join(feedback['weaknesses'])}")
    if feedback['suggestions']:
        print(f"  建议：{', '.join(feedback['suggestions'])}")

    # 测试学生反馈收集
    print("\n" + "="*60)
    print("📝 测试学生反馈收集")
    print("="*60 + "\n")

    student_feedback = evaluator.collect_student_feedback(
        "design_001",
        {
            "satisfaction": 8,
            "participation": 7,
            "understandability": 8,
            "interest": 7,
            "comments": "课程内容生动有趣，案例贴近实际，希望增加更多实践环节"
        }
    )

    print(f"反馈ID：{student_feedback['feedback_id']}")
    print(f"平均分：{student_feedback['scores']['average']}")
    print(f"评价：{student_feedback['evaluation']['level']}")
    print(f"建议：{student_feedback['evaluation']['action']}")

    # 显示统计信息
    print("\n" + "="*60)
    print("📊 评估统计信息")
    print("="*60 + "\n")
    stats = evaluator.get_evaluation_statistics()
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    # 导出报告
    evaluator.export_evaluation_report()

    print("\n✅ 评估系统测试完成！\n")


if __name__ == "__main__":
    main()
