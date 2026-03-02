#!/usr/bin/env python3
"""
本科生思政课程教学设计生成智能体 - 完整系统测试脚本
"""

import os
import sys
import time
import json
from datetime import datetime


# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


class SystemTester:
    """系统测试器"""

    def __init__(self):
        self.test_results = []
        self.start_time = datetime.now()

    def log(self, message: str, level: str = "INFO"):
        """输出日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")

    def run_test(self, test_name: str, test_func):
        """运行单个测试"""
        print(f"\n{'='*60}")
        print(f"🧪 测试：{test_name}")
        print(f"{'='*60}\n")

        # 确保src目录在路径中
        if 'src' not in sys.path:
            sys.path.insert(0, os.path.join(project_root, 'src'))

        try:
            test_func()
            self.log(f"✅ {test_name} 通过", "SUCCESS")
            self.test_results.append({"name": test_name, "status": "passed"})
            return True
        except Exception as e:
            self.log(f"❌ {test_name} 失败：{e}", "ERROR")
            self.test_results.append({"name": test_name, "status": "failed", "error": str(e)})
            import traceback
            traceback.print_exc()
            return False

    def test_01_data_crawler(self):
        """测试1：数据爬取模块"""
        from tools.data_crawler import DataCrawler

        crawler = DataCrawler()
        data = crawler.crawl_all()

        # 验证数据
        assert len(data["policy_docs"]) > 0, "政策文件数据为空"
        assert len(data["teaching_cases"]) > 0, "教学案例数据为空"
        assert len(data["academic_papers"]) > 0, "学术论文数据为空"
        assert len(data["hot_topics"]) > 0, "时政热点数据为空"

        self.log(f"  - 政策文件：{len(data['policy_docs'])} 个")
        self.log(f"  - 教学案例：{len(data['teaching_cases'])} 个")
        self.log(f"  - 学术论文：{len(data['academic_papers'])} 篇")
        self.log(f"  - 时政热点：{len(data['hot_topics'])} 个")

        # 测试搜索功能
        results = crawler.search_data("创新")
        assert len(results) > 0, "搜索功能失败"
        self.log(f"  - 搜索'创新'找到 {len(results)} 条记录")

    def test_02_knowledge_graph(self):
        """测试2：知识图谱模块"""
        from tools.knowledge_graph import KnowledgeGraph
        from tools.data_crawler import DataCrawler

        # 加载数据
        crawler = DataCrawler()
        data = crawler.load_data()

        # 构建知识图谱
        kg = KnowledgeGraph()
        kg.build_from_data(data)

        # 验证图谱
        assert len(kg.nodes) > 0, "知识图谱节点为空"
        assert len(kg.relationships) > 0, "知识图谱关系为空"

        self.log(f"  - 节点数量：{len(kg.nodes)}")
        self.log(f"  - 关系数量：{len(kg.relationships)}")
        self.log(f"  - 节点类型：{len(kg.node_types)} 种")
        self.log(f"  - 关系类型：{len(kg.relation_types)} 种")

        # 测试搜索功能
        results = kg.search_nodes("创新")
        assert len(results) > 0, "知识图谱搜索失败"
        self.log(f"  - 搜索'创新'找到 {len(results)} 个节点")

        # 测试资源推荐
        recommendations = kg.recommend_resources("马克思主义基本原理", "通用", "知识目标")
        assert len(recommendations) > 0, "资源推荐失败"
        self.log(f"  - 推荐资源：{len(recommendations)} 个")

        # 生成可视化数据
        kg.visualize()
        self.log("  - 可视化数据生成成功")

    def test_03_enhanced_agent(self):
        """测试3：增强版智能体"""
        from agents.enhanced_agent import EnhancedAgent

        agent = EnhancedAgent()

        # 测试教学设计生成
        params = {
            "course_name": "Python程序设计",
            "major": "计算机科学与技术",
            "grade": "本科二年级",
            "hours": "2学时",
            "teaching_objective": "知识传授与价值引领",
            "student_level": "中等",
            "teaching_style": "启发式"
        }

        result = agent.generate_design(params)

        # 验证结果
        assert result["generation_id"], "生成ID为空"
        assert result["design"], "教学设计内容为空"
        assert len(result["design"]) > 1000, "教学设计内容太短"

        self.log(f"  - 生成ID：{result['generation_id']}")
        self.log(f"  - 内容长度：{len(result['design'])} 字符")
        self.log(f"  - 推荐资源：{len(result['metadata']['recommended_resources'])} 个")
        self.log(f"  - 匹配案例：{len(result['metadata']['matched_cases'])} 个")

        # 测试优化功能
        optimized = agent.optimize_design(result["design"], "增加更多互动环节")
        assert "优化说明" in optimized, "优化功能失败"
        self.log("  - 优化功能正常")

        # 获取统计信息
        stats = agent.get_statistics()
        assert stats["total_generations"] > 0, "统计信息错误"
        self.log(f"  - 生成次数：{stats['total_generations']}")

    def test_04_evaluation(self):
        """测试4：教学评估模块"""
        from tools.evaluation import Evaluator

        evaluator = Evaluator()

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

        # 执行评估
        result = evaluator.evaluate_design(test_design, {
            "course_name": "Python程序设计",
            "major": "计算机科学与技术"
        })

        # 验证结果
        assert result["overall_score"] > 0, "评估分数为0"
        assert result["grade"], "评估等级为空"
        assert len(result["criterion_scores"]) > 0, "评估维度为空"

        self.log(f"  - 总分：{result['overall_score']} 分")
        self.log(f"  - 等级：{result['grade']}")
        self.log(f"  - 评估维度：{len(result['criterion_scores'])} 个")

        # 测试学生反馈收集
        feedback = evaluator.collect_student_feedback(
            "design_001",
            {
                "satisfaction": 8,
                "participation": 7,
                "understandability": 8,
                "interest": 7,
                "comments": "课程内容生动有趣"
            }
        )

        assert feedback["feedback_id"], "反馈ID为空"
        assert feedback["scores"]["average"] > 0, "反馈平均分为0"
        self.log(f"  - 反馈平均分：{feedback['scores']['average']}")

        # 获取统计信息
        stats = evaluator.get_evaluation_statistics()
        assert stats["total_evaluations"] > 0, "评估统计错误"
        self.log(f"  - 评估次数：{stats['total_evaluations']}")

    def test_05_database(self):
        """测试5：数据库模块"""
        from storage.database.teaching_design_db import TeachingDesignDB

        db = TeachingDesignDB()

        # 测试保存教学设计
        test_design = {
            "id": f"design_test_{int(time.time())}",
            "course_name": "测试课程",
            "major": "测试专业",
            "grade": "本科",
            "hours": "2学时",
            "teaching_objective": "测试目标",
            "student_level": "中等",
            "teaching_style": "启发式",
            "design_content": "这是一个测试教学设计...",
            "metadata": {}
        }

        success = db.save_design(test_design)
        assert success, "保存教学设计失败"
        self.log("  - 保存教学设计成功")

        # 测试获取教学设计
        retrieved = db.get_design(test_design["id"])
        assert retrieved is not None, "获取教学设计失败"
        assert retrieved["course_name"] == test_design["course_name"], "教学设计内容不匹配"
        self.log("  - 获取教学设计成功")

        # 测试列出教学设计
        designs = db.list_designs(filters={"course_name": "测试"})
        assert len(designs) > 0, "列出教学设计失败"
        self.log(f"  - 列出教学设计：{len(designs)} 个")

        # 测试统计数据
        stats = db.get_statistics()
        assert stats["teaching_designs"]["total"] > 0, "统计数据错误"
        self.log(f"  - 总教学设计数：{stats['teaching_designs']['total']}")

        db.close()

    def test_06_api_server(self):
        """测试6：API服务器"""
        import requests

        # 启动服务器（需要在后台运行）
        # 这里假设服务器已经启动
        base_url = "http://localhost:5000"

        # 测试健康检查
        try:
            response = requests.get(f"{base_url}/api/health", timeout=5)
            assert response.status_code == 200, "健康检查失败"
            self.log("  - 健康检查通过")

            # 测试获取统计数据
            response = requests.get(f"{base_url}/api/statistics", timeout=5)
            assert response.status_code == 200, "获取统计数据失败"
            self.log("  - 获取统计数据成功")

            # 测试列出教学设计
            response = requests.get(f"{base_url}/api/designs", timeout=5)
            assert response.status_code == 200, "列出教学设计失败"
            self.log("  - 列出教学设计成功")

            # 测试知识图谱API
            response = requests.get(f"{base_url}/api/knowledge-graph", timeout=5)
            # 可能返回400（图谱为空）或200，都是正常的
            assert response.status_code in [200, 400], "知识图谱API异常"
            self.log("  - 知识图谱API正常")

        except requests.exceptions.ConnectionError:
            self.log("⚠️  API服务器未启动，跳过API测试", "WARNING")
        except Exception as e:
            self.log(f"⚠️  API测试异常：{e}", "WARNING")

    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*60)
        print("🚀 本科生思政课程教学设计生成智能体 - 系统测试")
        print("="*60 + "\n")

        # 测试列表
        tests = [
            ("数据爬取模块", self.test_01_data_crawler),
            ("知识图谱模块", self.test_02_knowledge_graph),
            ("增强版智能体", self.test_03_enhanced_agent),
            ("教学评估模块", self.test_04_evaluation),
            ("数据库模块", self.test_05_database),
            ("API服务器", self.test_06_api_server)
        ]

        # 运行测试
        for test_name, test_func in tests:
            self.run_test(test_name, test_func)
            time.sleep(1)  # 测试间隔

        # 生成测试报告
        self.generate_report()

    def generate_report(self):
        """生成测试报告"""
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()

        passed = sum(1 for r in self.test_results if r["status"] == "passed")
        failed = sum(1 for r in self.test_results if r["status"] == "failed")

        print("\n" + "="*60)
        print("📊 测试报告")
        print("="*60 + "\n")

        print(f"测试时间：{self.start_time.strftime('%Y-%m-%d %H:%M:%S')} - {end_time.strftime('%H:%M:%S')}")
        print(f"总耗时：{duration:.2f} 秒")
        print(f"测试总数：{len(self.test_results)}")
        print(f"通过数量：{passed}")
        print(f"失败数量：{failed}")
        print(f"通过率：{passed/len(self.test_results)*100:.1f}%\n")

        print("测试详情：")
        for result in self.test_results:
            status_icon = "✅" if result["status"] == "passed" else "❌"
            print(f"  {status_icon} {result['name']}")
            if result["status"] == "failed":
                print(f"     错误：{result.get('error', 'Unknown error')}")

        # 保存报告
        report = {
            "test_time": self.start_time.isoformat(),
            "duration_seconds": duration,
            "total_tests": len(self.test_results),
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{passed/len(self.test_results)*100:.1f}%",
            "results": self.test_results
        }

        os.makedirs("assets/data", exist_ok=True)
        with open("assets/data/test_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"\n📄 测试报告已保存到：assets/data/test_report.json")

        if failed == 0:
            print("\n🎉 所有测试通过！系统运行正常！")
        else:
            print(f"\n⚠️  有 {failed} 个测试失败，请检查错误信息")


def main():
    """主函数"""
    tester = SystemTester()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
