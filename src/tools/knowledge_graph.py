"""
思政课程知识图谱构建模块
用于构建、存储和查询思政课程知识图谱
"""

import os
import json
import re
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime
from collections import defaultdict


class KnowledgeNode:
    """知识节点类"""

    def __init__(self, node_id: str, name: str, node_type: str, properties: Optional[Dict] = None):
        self.id = node_id
        self.name = name
        self.type = node_type
        self.properties = properties or {}
        self.relationships = []

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "properties": self.properties,
            "relationships": [r.to_dict() for r in self.relationships]
        }


class KnowledgeRelationship:
    """知识关系类"""

    def __init__(self, source_id: str, target_id: str, relation_type: str, properties: Optional[Dict] = None):
        self.source_id = source_id
        self.target_id = target_id
        self.type = relation_type
        self.properties = properties or {}

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "source": self.source_id,
            "target": self.target_id,
            "type": self.type,
            "properties": self.properties
        }


class KnowledgeGraph:
    """思政课程知识图谱类"""

    def __init__(self, data_file: str = "assets/data/knowledge_graph.json"):
        """
        初始化知识图谱

        Args:
            data_file: 知识图谱数据文件路径
        """
        self.data_file = data_file
        self.nodes: Dict[str, KnowledgeNode] = {}
        self.relationships: List[KnowledgeRelationship] = []
        self.node_types = set()
        self.relation_types = set()

        # 确保目录存在
        os.makedirs(os.path.dirname(data_file), exist_ok=True)

        # 加载现有数据
        self.load()

    def add_node(self, node_id: str, name: str, node_type: str, properties: Optional[Dict] = None) -> KnowledgeNode:
        """
        添加知识节点

        Args:
            node_id: 节点ID
            name: 节点名称
            node_type: 节点类型
            properties: 节点属性

        Returns:
            添加的节点
        """
        node = KnowledgeNode(node_id, name, node_type, properties)
        self.nodes[node_id] = node
        self.node_types.add(node_type)
        return node

    def add_relationship(self, source_id: str, target_id: str, relation_type: str,
                        properties: Optional[Dict] = None) -> KnowledgeRelationship:
        """
        添加知识关系

        Args:
            source_id: 源节点ID
            target_id: 目标节点ID
            relation_type: 关系类型
            properties: 关系属性

        Returns:
            添加的关系
        """
        relation = KnowledgeRelationship(source_id, target_id, relation_type, properties)
        self.relationships.append(relation)
        self.relation_types.add(relation_type)

        # 更新源节点的关系列表
        if source_id in self.nodes:
            self.nodes[source_id].relationships.append(relation)

        return relation

    def get_node(self, node_id: str) -> Optional[KnowledgeNode]:
        """
        获取节点

        Args:
            node_id: 节点ID

        Returns:
            节点对象，不存在返回None
        """
        return self.nodes.get(node_id)

    def get_nodes_by_type(self, node_type: str) -> List[KnowledgeNode]:
        """
        根据类型获取节点

        Args:
            node_type: 节点类型

        Returns:
            节点列表
        """
        return [node for node in self.nodes.values() if node.type == node_type]

    def search_nodes(self, keyword: str, node_type: Optional[str] = None) -> List[KnowledgeNode]:
        """
        搜索节点

        Args:
            keyword: 搜索关键词
            node_type: 节点类型（可选）

        Returns:
            匹配的节点列表
        """
        results = []
        for node in self.nodes.values():
            if node_type and node.type != node_type:
                continue

            # 在名称和属性中搜索
            if keyword.lower() in node.name.lower():
                results.append(node)
                continue

            for prop_value in node.properties.values():
                if keyword.lower() in str(prop_value).lower():
                    results.append(node)
                    break

        return results

    def get_related_nodes(self, node_id: str, relation_type: Optional[str] = None,
                         direction: str = "out") -> List[KnowledgeNode]:
        """
        获取相关节点

        Args:
            node_id: 节点ID
            relation_type: 关系类型（可选）
            direction: 方向（"out"出边, "in"入边, "both"双向）

        Returns:
            相关节点列表
        """
        related_nodes = []

        for relation in self.relationships:
            if relation_type and relation.type != relation_type:
                continue

            if direction in ["out", "both"] and relation.source_id == node_id:
                target_node = self.nodes.get(relation.target_id)
                if target_node:
                    related_nodes.append(target_node)

            if direction in ["in", "both"] and relation.target_id == node_id:
                source_node = self.nodes.get(relation.source_id)
                if source_node:
                    related_nodes.append(source_node)

        return related_nodes

    def get_shortest_path(self, start_id: str, end_id: str, max_depth: int = 5) -> List[str]:
        """
        获取两个节点之间的最短路径

        Args:
            start_id: 起始节点ID
            end_id: 目标节点ID
            max_depth: 最大搜索深度

        Returns:
            路径节点ID列表
        """
        if start_id not in self.nodes or end_id not in self.nodes:
            return []

        # BFS搜索
        from collections import deque
        queue = deque([(start_id, [start_id])])
        visited = {start_id}

        while queue:
            current_id, path = queue.popleft()

            if current_id == end_id:
                return path

            if len(path) >= max_depth:
                continue

            # 获取相邻节点
            neighbors = self.get_related_nodes(current_id, direction="both")
            for neighbor in neighbors:
                if neighbor.id not in visited:
                    visited.add(neighbor.id)
                    queue.append((neighbor.id, path + [neighbor.id]))

        return []

    def build_from_data(self, data: Dict):
        """
        从爬取的数据构建知识图谱

        Args:
            data: 包含政策、案例、论文等数据的字典
        """
        print("🔨 正在构建知识图谱...")

        # 1. 添加课程节点
        courses = {
            "course_001": {"name": "马克思主义基本原理", "type": "必修课"},
            "course_002": {"name": "毛泽东思想和中国特色社会主义理论体系概论", "type": "必修课"},
            "course_003": {"name": "思想道德与法治", "type": "必修课"},
            "course_004": {"name": "中国近现代史纲要", "type": "必修课"},
            "course_005": {"name": "形势与政策", "type": "必修课"},
            "course_006": {"name": "习近平新时代中国特色社会主义思想概论", "type": "必修课"}
        }

        for course_id, course_info in courses.items():
            self.add_node(course_id, course_info["name"], "课程", {
                "type": course_info["type"],
                "description": f"高校思政{course_info['type']}"
            })

        # 2. 添加教学目标节点
        objectives = {
            "obj_001": {"name": "知识目标", "description": "掌握思政理论知识"},
            "obj_002": {"name": "能力目标", "description": "提升思辨与实践能力"},
            "obj_003": {"name": "价值目标", "description": "树立正确三观"},
            "obj_004": {"name": "政治认同", "description": "增强政治认同感"},
            "obj_005": {"name": "家国情怀", "description": "培养家国情怀"},
            "obj_006": {"name": "社会责任", "description": "强化责任担当"}
        }

        for obj_id, obj_info in objectives.items():
            self.add_node(obj_id, obj_info["name"], "教学目标", obj_info)

        # 3. 添加教学方法节点
        methods = {
            "method_001": {"name": "案例教学法", "description": "通过案例进行教学"},
            "method_002": {"name": "情境教学法", "description": "创设情境进行教学"},
            "method_003": {"name": "项目式教学法", "description": "通过项目实践学习"},
            "method_004": {"name": "讨论式教学法", "description": "引导学生讨论交流"},
            "method_005": {"name": "讲授法", "description": "教师系统讲解"}
        }

        for method_id, method_info in methods.items():
            self.add_node(method_id, method_info["name"], "教学方法", method_info)

        # 4. 添加专业节点
        majors = {
            "major_001": {"name": "计算机科学与技术", "category": "工科"},
            "major_002": {"name": "航空航天工程", "category": "工科"},
            "major_003": {"name": "环境科学与工程", "category": "工科"},
            "major_004": {"name": "电子信息工程", "category": "工科"},
            "major_005": {"name": "经济管理", "category": "文科"},
            "major_006": {"name": "汉语言文学", "category": "文科"}
        }

        for major_id, major_info in majors.items():
            self.add_node(major_id, major_info["name"], "专业", major_info)

        # 5. 添加案例节点（从数据中提取）
        if "teaching_cases" in data:
            for case in data["teaching_cases"]:
                self.add_node(
                    case["id"],
                    case["title"],
                    "教学案例",
                    {
                        "course": case.get("course", ""),
                        "major": case.get("major", ""),
                        "grade": case.get("grade", ""),
                        "difficulty": case.get("difficulty", ""),
                        "duration": case.get("duration", "")
                    }
                )

        # 6. 添加政策文件节点
        if "policy_docs" in data:
            for policy in data["policy_docs"]:
                self.add_node(
                    policy["id"],
                    policy["title"],
                    "政策文件",
                    {
                        "source": policy.get("source", ""),
                        "date": policy.get("date", ""),
                        "type": policy.get("type", "")
                    }
                )

        # 7. 添加时政热点节点
        if "hot_topics" in data:
            for topic in data["hot_topics"]:
                self.add_node(
                    topic["id"],
                    topic["title"],
                    "时政热点",
                    {
                        "date": topic.get("date", ""),
                        "source": topic.get("source", ""),
                        "relevance": topic.get("relevance", "")
                    }
                )

        # 8. 添加核心理念节点
        concepts = {
            "concept_001": {"name": "立德树人", "category": "根本任务"},
            "concept_002": {"name": "人民至上", "category": "发展思想"},
            "concept_003": {"name": "新发展理念", "category": "发展理念"},
            "concept_004": {"name": "中国式现代化", "category": "发展目标"},
            "concept_005": {"name": "高质量发展", "category": "发展要求"},
            "concept_006": {"name": "生态文明", "category": "发展理念"},
            "concept_007": {"name": "科技创新", "category": "发展动力"},
            "concept_008": {"name": "自主创新", "category": "发展战略"}
        }

        for concept_id, concept_info in concepts.items():
            self.add_node(concept_id, concept_info["name"], "核心理念", concept_info)

        # 9. 建立节点关系

        # 课程 -> 教学目标
        self.add_relationship("course_001", "obj_001", "包含")
        self.add_relationship("course_001", "obj_002", "包含")
        self.add_relationship("course_001", "obj_003", "包含")
        self.add_relationship("course_001", "obj_004", "包含")

        # 专业 -> 课程
        self.add_relationship("major_001", "course_001", "适配")
        self.add_relationship("major_002", "course_001", "适配")
        self.add_relationship("major_003", "course_001", "适配")
        self.add_relationship("major_001", "course_002", "适配")

        # 案例 -> 专业
        if "teaching_cases" in data:
            for case in data["teaching_cases"]:
                case_id = case["id"]
                major_name = case.get("major", "")
                # 匹配专业节点
                for major_id, major_info in majors.items():
                    if major_info["name"] in major_name or major_name in major_info["name"]:
                        self.add_relationship(case_id, major_id, "适用于")
                        break

        # 案例 -> 教学方法
        self.add_relationship("case_001", "method_001", "使用")
        self.add_relationship("case_002", "method_001", "使用")
        self.add_relationship("case_003", "method_001", "使用")
        self.add_relationship("case_001", "method_004", "使用")
        self.add_relationship("case_002", "method_004", "使用")

        # 案例 -> 核心理念
        self.add_relationship("case_001", "concept_008", "体现")
        self.add_relationship("case_001", "concept_007", "体现")
        self.add_relationship("case_002", "concept_005", "体现")
        self.add_relationship("case_003", "concept_002", "体现")
        self.add_relationship("case_004", "concept_006", "体现")

        # 政策 -> 课程
        self.add_relationship("policy_001", "course_001", "指导")
        self.add_relationship("policy_001", "course_002", "指导")
        self.add_relationship("policy_001", "course_003", "指导")
        self.add_relationship("policy_002", "course_001", "规范")

        # 热点 -> 核心理念
        self.add_relationship("topic_001", "concept_004", "阐述")
        self.add_relationship("topic_002", "concept_005", "体现")
        self.add_relationship("topic_002", "concept_007", "强调")
        self.add_relationship("topic_003", "concept_007", "推进")

        # 核心理念 -> 教学目标
        self.add_relationship("concept_001", "obj_003", "支撑")
        self.add_relationship("concept_002", "obj_003", "支撑")
        self.add_relationship("concept_005", "obj_003", "支撑")

        print(f"✅ 知识图谱构建完成！")
        print(f"   - 节点数量：{len(self.nodes)}")
        print(f"   - 关系数量：{len(self.relationships)}")
        print(f"   - 节点类型：{len(self.node_types)} 种")
        print(f"   - 关系类型：{len(self.relation_types)} 种")

    def save(self):
        """保存知识图谱到文件"""
        data = {
            "nodes": [node.to_dict() for node in self.nodes.values()],
            "relationships": [r.to_dict() for r in self.relationships],
            "metadata": {
                "total_nodes": len(self.nodes),
                "total_relationships": len(self.relationships),
                "node_types": list(self.node_types),
                "relation_types": list(self.relation_types),
                "last_updated": datetime.now().isoformat()
            }
        }

        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"💾 知识图谱已保存到：{self.data_file}")

    def load(self):
        """从文件加载知识图谱"""
        if not os.path.exists(self.data_file):
            print(f"ℹ️  知识图谱文件不存在：{self.data_file}")
            return

        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 加载节点
            self.nodes = {}
            for node_data in data.get("nodes", []):
                node = KnowledgeNode(
                    node_data["id"],
                    node_data["name"],
                    node_data["type"],
                    node_data.get("properties", {})
                )
                self.nodes[node.id] = node
                self.node_types.add(node.type)

            # 加载关系
            self.relationships = []
            for rel_data in data.get("relationships", []):
                relation = KnowledgeRelationship(
                    rel_data["source"],
                    rel_data["target"],
                    rel_data["type"],
                    rel_data.get("properties", {})
                )
                self.relationships.append(relation)
                self.relation_types.add(relation.type)

            print(f"✅ 知识图谱已加载：{len(self.nodes)} 个节点，{len(self.relationships)} 个关系")

        except Exception as e:
            print(f"❌ 加载知识图谱失败：{e}")

    def get_statistics(self) -> Dict:
        """
        获取知识图谱统计信息

        Returns:
            统计信息字典
        """
        stats = {
            "total_nodes": len(self.nodes),
            "total_relationships": len(self.relationships),
            "node_types": {},
            "relation_types": {}
        }

        # 统计节点类型
        for node in self.nodes.values():
            node_type = node.type
            stats["node_types"][node_type] = stats["node_types"].get(node_type, 0) + 1

        # 统计关系类型
        for relation in self.relationships:
            rel_type = relation.type
            stats["relation_types"][rel_type] = stats["relation_types"].get(rel_type, 0) + 1

        return stats

    def recommend_resources(self, course_name: str, major: str, teaching_objective: str) -> List[Dict]:
        """
        根据课程、专业和教学目标推荐教学资源

        Args:
            course_name: 课程名称
            major: 专业名称
            teaching_objective: 教学目标

        Returns:
            推荐的资源列表
        """
        recommendations = []

        # 1. 搜索相关的案例
        case_nodes = self.search_nodes(major, "教学案例")
        for node in case_nodes:
            recommendations.append({
                "type": "案例",
                "id": node.id,
                "title": node.name,
                "match_reason": f"适用于{major}专业",
                "properties": node.properties
            })

        # 2. 搜索相关的教学方法
        method_nodes = self.get_nodes_by_type("教学方法")
        for node in method_nodes[:3]:  # 推荐前3个
            recommendations.append({
                "type": "方法",
                "id": node.id,
                "title": node.name,
                "match_reason": "常用教学方法",
                "properties": node.properties
            })

        # 3. 搜索相关的核心理念
        concept_nodes = self.get_nodes_by_type("核心理念")
        for node in concept_nodes[:3]:  # 推荐前3个
            recommendations.append({
                "type": "理念",
                "id": node.id,
                "title": node.name,
                "match_reason": "思政核心理念",
                "properties": node.properties
            })

        return recommendations

    def visualize(self, output_file: str = "assets/data/graph_visualization.json"):
        """
        生成知识图谱可视化数据

        Args:
            output_file: 输出文件路径
        """
        # 转换为节点-边格式，方便前端可视化
        nodes_list = []
        edges_list = []

        # 生成节点数据
        for node in self.nodes.values():
            nodes_list.append({
                "id": node.id,
                "label": node.name,
                "type": node.type,
                "properties": node.properties
            })

        # 生成边数据
        for relation in self.relationships:
            edges_list.append({
                "source": relation.source_id,
                "target": relation.target_id,
                "label": relation.type,
                "properties": relation.properties
            })

        visualization_data = {
            "nodes": nodes_list,
            "edges": edges_list,
            "statistics": self.get_statistics()
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(visualization_data, f, ensure_ascii=False, indent=2)

        print(f"📊 可视化数据已生成：{output_file}")
        return visualization_data


def main():
    """主函数：测试知识图谱构建"""
    print("\n" + "="*60)
    print("🕸️  思政课程知识图谱构建系统")
    print("="*60 + "\n")

    # 创建知识图谱实例
    kg = KnowledgeGraph()

    # 如果图谱为空，则从数据构建
    if not kg.nodes:
        # 加载爬取的数据
        from .data_crawler import DataCrawler
        crawler = DataCrawler()

        # 尝试加载数据
        try:
            data = crawler.load_data()
            print("📂 已加载爬取数据")
        except:
            print("🔍 未找到爬取数据，执行爬取...")
            data = crawler.crawl_all()

        # 构建知识图谱
        kg.build_from_data(data)

        # 保存知识图谱
        kg.save()

    # 显示统计信息
    stats = kg.get_statistics()
    print("\n📊 知识图谱统计：")
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    # 测试节点搜索
    print("\n🔍 搜索测试：")
    results = kg.search_nodes("创新")
    print(f"找到 {len(results)} 个相关节点：")
    for node in results[:5]:
        print(f"  - {node.name} ({node.type})")

    # 测试资源推荐
    print("\n💡 资源推荐测试：")
    recommendations = kg.recommend_resources("马克思主义基本原理", "计算机科学与技术", "知识目标")
    print(f"推荐 {len(recommendations)} 个资源：")
    for rec in recommendations:
        print(f"  - [{rec['type']}] {rec['title']} - {rec['match_reason']}")

    # 生成可视化数据
    kg.visualize()

    print("\n✅ 知识图谱系统运行完成！\n")


if __name__ == "__main__":
    main()
