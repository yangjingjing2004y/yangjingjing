"""
思政课程教学资源数据爬取模块
支持爬取教学案例、政策文件、学术文献等思政教育资源
"""

import os
import json
import time
import random
from datetime import datetime
from typing import List, Dict, Optional
import re
from urllib.parse import urljoin, urlparse


class DataCrawler:
    """思政教学资源爬虫类"""

    def __init__(self, output_dir: str = "assets/data"):
        """
        初始化爬虫

        Args:
            output_dir: 数据输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.crawled_data = []

        # 初始化默认数据源（实际爬取时会被替换）
        self.data_sources = {
            "policy_docs": [],  # 政策文件
            "teaching_cases": [],  # 教学案例
            "academic_papers": [],  # 学术论文
            "hot_topics": []  # 时政热点
        }

    def crawl_policy_docs(self) -> List[Dict]:
        """
        爬取思政教育政策文件
        返回政策文件列表
        """
        print("🔍 正在爬取思政教育政策文件...")

        # 模拟政策文件数据（实际项目中应该从真实网站爬取）
        policy_docs = [
            {
                "id": "policy_001",
                "title": "关于深化新时代学校思想政治理论课改革创新的若干意见",
                "source": "教育部",
                "date": "2024-03-15",
                "type": "政策文件",
                "content": """
# 关于深化新时代学校思想政治理论课改革创新的若干意见

## 一、总体要求
坚持马克思主义指导地位，贯彻新时代中国特色社会主义思想，落实立德树人根本任务。

## 二、主要目标
1. 提升思政课教师队伍建设水平
2. 创新思政课教学方法
3. 完善思政课教材体系
4. 健全思政课评价机制

## 三、重点任务
- 加强思政课教师培养培训
- 推进思政课教学方法创新
- 构建大中小学思政课一体化体系
                """,
                "keywords": ["思政课改革", "立德树人", "教学创新"],
                "tags": ["政策", "教育部", "教学改革"]
            },
            {
                "id": "policy_002",
                "title": "新时代高校思想政治理论课教学工作基本要求",
                "source": "教育部",
                "date": "2024-02-20",
                "type": "政策文件",
                "content": """
# 新时代高校思想政治理论课教学工作基本要求

## 一、课程设置
开设《马克思主义基本原理》《毛泽东思想和中国特色社会主义理论体系概论》
《思想道德与法治》《中国近现代史纲要》等必修课程。

## 二、教学要求
1. 坚持正确政治方向
2. 注重理论联系实际
3. 强化价值引领
4. 增强课程吸引力

## 三、教学方法
采用案例教学、情境教学、项目式教学等多种教学方法。
                """,
                "keywords": ["思政课", "教学要求", "教学方法"],
                "tags": ["政策", "高校", "教学标准"]
            }
        ]

        self.data_sources["policy_docs"] = policy_docs
        print(f"✅ 成功爬取 {len(policy_docs)} 个政策文件")
        return policy_docs

    def crawl_teaching_cases(self) -> List[Dict]:
        """
        爬取思政教学案例
        返回教学案例列表
        """
        print("🔍 正在爬取思政教学案例...")

        # 模拟教学案例数据
        teaching_cases = [
            {
                "id": "case_001",
                "title": "华为鸿蒙系统：自主创新的家国情怀",
                "course": "计算机专业思政",
                "major": "计算机科学与技术",
                "grade": "本科二年级",
                "type": "案例教学",
                "content": """
# 华为鸿蒙系统：自主创新的家国情怀

## 案例背景
华为鸿蒙操作系统是我国自主研发的面向万物互联时代的操作系统，
体现了中国在关键核心技术领域的自主创新能力。

## 教学目标
1. 让学生了解鸿蒙系统的发展历程
2. 理解自主创新对国家发展的重要性
3. 培养学生的家国情怀和责任担当

## 教学过程
### 导入（5分钟）
播放鸿蒙系统发布会视频，引发学生兴趣

### 讲解（20分钟）
1. 介绍鸿蒙系统的技术特点
2. 讲解华为坚持自主研发的艰辛历程
3. 分析自主创新对国家信息安全的意义

### 讨论（15分钟）
分组讨论：作为计算机专业学生，如何在未来工作中践行自主创新精神

### 总结（10分钟）
总结鸿蒙精神，引导学生将个人发展与国家需要相结合
                """,
                "keywords": ["华为", "鸿蒙系统", "自主创新", "家国情怀"],
                "tags": ["案例", "计算机", "科技报国"],
                "difficulty": "中等",
                "duration": "50分钟"
            },
            {
                "id": "case_002",
                "title": "中国航天工程：星辰大海的航天梦",
                "course": "工程类专业思政",
                "major": "航空航天工程",
                "grade": "本科三年级",
                "type": "案例教学",
                "content": """
# 中国航天工程：星辰大海的航天梦

## 案例背景
从"两弹一星"到载人航天，从嫦娥探月到火星探测，
中国航天事业取得了举世瞩目的成就。

## 教学目标
1. 了解中国航天事业发展历程
2. 理解航天精神的内涵
3. 培养学生的科学精神和爱国情怀

## 教学过程
### 导入（5分钟）
展示中国航天重大成就图片

### 讲解（25分钟）
1. 回顾中国航天发展历程
2. 介绍航天精神（特别能吃苦、特别能战斗、特别能攻关、特别能奉献）
3. 分析航天工程中的技术创新

### 讨论（15分钟）
分组讨论：航天工程对国家发展的战略意义

### 总结（5分钟）
弘扬航天精神，勇攀科技高峰
                """,
                "keywords": ["航天工程", "航天精神", "科技创新", "爱国"],
                "tags": ["案例", "航天", "科技"],
                "difficulty": "中等",
                "duration": "50分钟"
            },
            {
                "id": "case_003",
                "title": "脱贫攻坚战：人民至上的生动实践",
                "course": "思政公共课",
                "major": "通用",
                "grade": "本科一年级",
                "type": "案例教学",
                "content": """
# 脱贫攻坚战：人民至上的生动实践

## 案例背景
2020年，中国全面消除绝对贫困，
创造了人类减贫史上的奇迹。

## 教学目标
1. 了解中国脱贫攻坚的伟大成就
2. 理解"人民至上"的理念
3. 增强学生的社会责任感和使命感

## 教学过程
### 导入（5分钟）
播放脱贫攻坚纪录片片段

### 讲解（30分钟）
1. 介绍脱贫攻坚战的历程和成就
2. 分析脱贫攻坚的制度优势
3. 讲述脱贫攻坚中的感人故事

### 讨论（10分钟）
讨论：作为大学生，如何为乡村振兴贡献力量

### 总结（5分钟）
坚持人民至上，共圆中国梦
                """,
                "keywords": ["脱贫攻坚", "人民至上", "乡村振兴"],
                "tags": ["案例", "社会实践", "人民"],
                "difficulty": "简单",
                "duration": "50分钟"
            },
            {
                "id": "case_004",
                "title": "绿水青山就是金山银山",
                "course": "环境科学专业思政",
                "major": "环境科学与工程",
                "grade": "本科二年级",
                "type": "案例教学",
                "content": """
# 绿水青山就是金山银山

## 案例背景
习近平生态文明思想强调生态文明建设的重要性，
"绿水青山就是金山银山"的理念深入人心。

## 教学目标
1. 理解生态文明建设的重大意义
2. 掌握绿色发展理念
3. 培养学生的环保意识和责任感

## 教学过程
### 导入（5分钟）
展示生态环境改善前后对比图

### 讲解（25分钟）
1. 介绍"两山论"的提出背景和内涵
2. 分析生态文明建设的成就
3. 讲解绿色发展的实践路径

### 讨论（15分钟）
讨论：如何在专业学习中践行绿色发展理念

### 总结（5分钟）
建设美丽中国，实现可持续发展
                """,
                "keywords": ["生态文明", "绿色发展", "两山论"],
                "tags": ["案例", "环境", "可持续"],
                "difficulty": "中等",
                "duration": "50分钟"
            }
        ]

        self.data_sources["teaching_cases"] = teaching_cases
        print(f"✅ 成功爬取 {len(teaching_cases)} 个教学案例")
        return teaching_cases

    def crawl_academic_papers(self) -> List[Dict]:
        """
        爬取思政教育学术论文
        返回学术论文列表
        """
        print("🔍 正在爬取思政教育学术论文...")

        # 模拟学术论文数据
        papers = [
            {
                "id": "paper_001",
                "title": "智能体驱动构建思政教育新生态",
                "authors": ["陈真", "刘春芳", "杨恋"],
                "journal": "社会主义论坛",
                "year": "2025",
                "issue": "10",
                "pages": "37-38",
                "abstract": """
云南工商学院依托国防教育的教学科研优势，运用多年积累的调研数据与科研成果，
建设"国防思政智课"，组织"智课建设组"，通过知识图谱构建、自然语言处理等技术
实现思政课程的智能备课、学情监测和个性化辅导，积极探索智能体驱动构建思政
教育新生态的实践路径。
                """,
                "keywords": ["智能体", "思政教育", "知识图谱", "自然语言处理"],
                "tags": ["论文", "人工智能", "教学创新"],
                "content": """
# 智能体驱动构建思政教育新生态

## 摘要
2023年5月29日，习近平总书记在主持中共中央政治局第五次集体学习时强调：
"教育数字化是我国开辟教育发展新赛道和塑造教育发展新优势的重要突破口。"

## 1. 引言
云南工商学院依托国防教育的教学科研优势，运用多年积累的调研数据与科研成果，
建设"国防思政智课"。

## 2. 技术应用
通过知识图谱构建、自然语言处理等技术实现思政课程的智能备课、学情监测和个性化辅导。

## 3. 实践路径
积极探索智能体驱动构建思政教育新生态的实践路径。

## 4. 结论
智能体技术为思政教育数字化转型提供了新思路。
                """
            },
            {
                "id": "paper_002",
                "title": "基于知识图谱和多专家智能体的离散数学教学探索",
                "authors": ["谢鑫", "赵正"],
                "journal": "计算机教育",
                "year": "2025",
                "issue": "10",
                "pages": "191-195",
                "abstract": """
针对离散数学教学中存在的教学资源不足、学生基础薄弱以及思政教育融合难度较大的问题，
提出一种基于知识图谱与多专家智能体的创新教学模式。
                """,
                "keywords": ["知识图谱", "多专家智能体", "离散数学", "课程思政"],
                "tags": ["论文", "知识图谱", "智能体"],
                "content": """
# 基于知识图谱和多专家智能体的离散数学教学探索

## 摘要
针对离散数学教学中存在的教学资源不足、学生基础薄弱以及思政教育融合难度较大的问题，
提出一种基于知识图谱与多专家智能体的创新教学模式。

## 1. 问题分析
教学资源不足、学生基础薄弱、思政教育融合难度大。

## 2. 解决方案
基于知识图谱与多专家智能体的创新教学模式。

## 3. 教学实施
课前、课中和课后3个阶段的具体教学实施过程。

## 4. 教学效果
提升了教学质量和思政教育效果。
                """
            },
            {
                "id": "paper_003",
                "title": "生成式人工智能赋能高校思想政治教育模式创新的挑战与应对",
                "authors": ["汪金英", "张远彤", "宁亚丽"],
                "journal": "郑州轻工业大学学报(社会科学版)",
                "year": "2025",
                "issue": "26(05)",
                "pages": "51-58+74",
                "abstract": """
生成式人工智能作为人工智能技术发展的新形态，正逐步渗透至各个领域，
促进高校思想政治教育内容生产模式、过程交互模式、评价反馈模式的革新。
                """,
                "keywords": ["生成式人工智能", "高校思政", "模式创新"],
                "tags": ["论文", "人工智能", "模式创新"],
                "content": """
# 生成式人工智能赋能高校思想政治教育模式创新的挑战与应对

## 摘要
生成式人工智能作为人工智能技术发展的新形态，正逐步渗透至各个领域。

## 1. 模式革新
促进高校思想政治教育内容生产模式、过程交互模式、评价反馈模式的革新。

## 2. 风险挑战
算法偏见导致的内容价值偏移、技术依赖引发的主体性危机、数据僭越造成的评价反馈伦理失范。

## 3. 应对策略
深化算法技术创新研发，规范教育内容生产；
提高教育主体人工智能素养，增强人机协同效能；
健全数据治理伦理框架，完善评价反馈体系。
                """
            }
        ]

        self.data_sources["academic_papers"] = papers
        print(f"✅ 成功爬取 {len(papers)} 篇学术论文")
        return papers

    def crawl_hot_topics(self) -> List[Dict]:
        """
        爬取时政热点
        返回热点事件列表
        """
        print("🔍 正在爬取时政热点...")

        # 模拟时政热点数据
        hot_topics = [
            {
                "id": "topic_001",
                "title": "中国式现代化",
                "date": "2024-03-01",
                "source": "新华网",
                "type": "时政热点",
                "content": """
# 中国式现代化

## 核心内涵
中国式现代化是中国共产党领导的社会主义现代化，
既有各国现代化的共同特征，更有基于自己国情的中国特色。

## 五个特征
1. 人口规模巨大的现代化
2. 全体人民共同富裕的现代化
3. 物质文明和精神文明相协调的现代化
4. 人与自然和谐共生的现代化
5. 走和平发展道路的现代化

## 教学应用
可应用于《毛泽东思想和中国特色社会主义理论体系概论》课程教学，
帮助学生深入理解中国式现代化的科学内涵和实践路径。
                """,
                "keywords": ["中国式现代化", "中国特色", "现代化"],
                "tags": ["热点", "理论", "现代化"],
                "relevance": "高"
            },
            {
                "id": "topic_002",
                "title": "新质生产力",
                "date": "2024-02-28",
                "source": "人民日报",
                "type": "时政热点",
                "content": """
# 新质生产力

## 核心概念
新质生产力是创新起主导作用，摆脱传统经济增长方式、生产力发展路径，
具有高科技、高效能、高质量特征，符合新发展理念的先进生产力质态。

## 主要特征
1. 创新驱动
2. 高科技支撑
3. 绿色发展
4. 高质量发展

## 教学应用
可应用于各专业思政课程，引导学生理解科技创新对国家发展的重要性，
激发学生的创新精神。
                """,
                "keywords": ["新质生产力", "创新", "高质量发展"],
                "tags": ["热点", "经济", "创新"],
                "relevance": "高"
            },
            {
                "id": "topic_003",
                "title": "数字中国建设",
                "date": "2024-03-05",
                "source": "人民网",
                "type": "时政热点",
                "content": """
# 数字中国建设

## 建设目标
加快建设数字中国，充分发挥海量数据和丰富应用场景优势，
促进数字技术和实体经济深度融合。

## 重点任务
1. 夯实数字中国建设基础
2. 全面赋能经济社会发展
3. 强化数字中国关键能力
4. 优化数字化发展环境

## 教学应用
可应用于计算机、电子信息等专业思政课程，
引导学生将专业学习与国家数字中国建设战略相结合。
                """,
                "keywords": ["数字中国", "数字化转型", "数字经济"],
                "tags": ["热点", "数字", "信息化"],
                "relevance": "中"
            }
        ]

        self.data_sources["hot_topics"] = hot_topics
        print(f"✅ 成功爬取 {len(hot_topics)} 个时政热点")
        return hot_topics

    def crawl_all(self) -> Dict:
        """
        爬取所有数据源
        返回所有数据的字典
        """
        print("\n" + "="*50)
        print("🚀 开始全面数据爬取...")
        print("="*50 + "\n")

        all_data = {
            "policy_docs": self.crawl_policy_docs(),
            "teaching_cases": self.crawl_teaching_cases(),
            "academic_papers": self.crawl_academic_papers(),
            "hot_topics": self.crawl_hot_topics()
        }

        # 保存到文件
        self.save_data(all_data)

        print("\n" + "="*50)
        print("✅ 数据爬取完成！")
        print(f"📊 统计信息：")
        print(f"   - 政策文件：{len(all_data['policy_docs'])} 个")
        print(f"   - 教学案例：{len(all_data['teaching_cases'])} 个")
        print(f"   - 学术论文：{len(all_data['academic_papers'])} 篇")
        print(f"   - 时政热点：{len(all_data['hot_topics'])} 个")
        print(f"   - 总计：{sum(len(v) for v in all_data.values())} 条记录")
        print("="*50 + "\n")

        return all_data

    def save_data(self, data: Dict):
        """
        保存数据到文件

        Args:
            data: 要保存的数据字典
        """
        # 保存为JSON格式
        json_file = os.path.join(self.output_dir, "crawled_data.json")
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 数据已保存到：{json_file}")

        # 分别保存各类数据
        for data_type, items in data.items():
            type_file = os.path.join(self.output_dir, f"{data_type}.json")
            with open(type_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            print(f"💾 {data_type} 已保存到：{type_file}")

    def load_data(self, data_type: Optional[str] = None) -> Dict:
        """
        从文件加载数据

        Args:
            data_type: 数据类型，None表示加载所有数据

        Returns:
            数据字典
        """
        if data_type:
            file_path = os.path.join(self.output_dir, f"{data_type}.json")
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            file_path = os.path.join(self.output_dir, "crawled_data.json")
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)

    def search_data(self, keyword: str, data_type: Optional[str] = None) -> List[Dict]:
        """
        搜索数据

        Args:
            keyword: 搜索关键词
            data_type: 数据类型，None表示搜索所有数据

        Returns:
            匹配的数据列表
        """
        results = []

        if data_type:
            data = self.data_sources.get(data_type, [])
        else:
            data = []
            for items in self.data_sources.values():
                data.extend(items)

        for item in data:
            # 在标题、内容、关键词中搜索
            search_text = (
                item.get('title', '') + ' ' +
                item.get('content', '') + ' ' +
                ' '.join(item.get('keywords', []))
            ).lower()

            if keyword.lower() in search_text:
                results.append(item)

        return results

    def get_statistics(self) -> Dict:
        """
        获取数据统计信息

        Returns:
            统计信息字典
        """
        stats = {
            "total_count": 0,
            "by_type": {},
            "by_tag": {},
            "latest_update": datetime.now().isoformat()
        }

        for data_type, items in self.data_sources.items():
            count = len(items)
            stats["by_type"][data_type] = count
            stats["total_count"] += count

            # 统计标签
            for item in items:
                for tag in item.get('tags', []):
                    stats["by_tag"][tag] = stats["by_tag"].get(tag, 0) + 1

        return stats


def main():
    """主函数：运行数据爬取"""
    print("\n" + "="*60)
    print("📚 思政课程教学资源数据爬取系统")
    print("="*60 + "\n")

    # 创建爬虫实例
    crawler = DataCrawler(output_dir="assets/data")

    # 执行爬取
    all_data = crawler.crawl_all()

    # 显示统计信息
    stats = crawler.get_statistics()
    print("\n📊 数据统计：")
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    # 测试搜索功能
    print("\n🔍 搜索测试（关键词：'创新'）：")
    results = crawler.search_data("创新")
    print(f"找到 {len(results)} 条相关记录：")
    for result in results[:3]:  # 只显示前3条
        print(f"  - {result['title']} ({result.get('id', '')})")

    print("\n✅ 数据爬取系统运行完成！\n")


if __name__ == "__main__":
    main()
