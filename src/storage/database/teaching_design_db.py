"""
思政课程教学设计数据库管理模块
使用SQLite进行数据持久化存储
"""

import os
import sqlite3
import json
from typing import Dict, List, Optional
from datetime import datetime


class TeachingDesignDB:
    """教学设计数据库类"""

    def __init__(self, db_path: str = "assets/data/teaching_design.db"):
        """
        初始化数据库

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.connection = None

        # 确保目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # 初始化数据库
        self._init_db()

    def _get_connection(self):
        """获取数据库连接"""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # 返回字典格式
        return self.connection

    def _init_db(self):
        """初始化数据库表"""
        conn = self._get_connection()
        cursor = conn.cursor()

        # 创建教学设计表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teaching_designs (
                id TEXT PRIMARY KEY,
                course_name TEXT NOT NULL,
                major TEXT,
                grade TEXT,
                hours TEXT,
                teaching_objective TEXT,
                student_level TEXT,
                teaching_style TEXT,
                design_content TEXT NOT NULL,
                metadata TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT
            )
        """)

        # 创建评估结果表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evaluations (
                id TEXT PRIMARY KEY,
                design_id TEXT NOT NULL,
                overall_score REAL,
                grade TEXT,
                criterion_scores TEXT,
                feedback TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (design_id) REFERENCES teaching_designs (id)
            )
        """)

        # 创建学生反馈表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_feedbacks (
                id TEXT PRIMARY KEY,
                design_id TEXT NOT NULL,
                satisfaction INTEGER,
                participation INTEGER,
                understandability INTEGER,
                interest INTEGER,
                comments TEXT,
                evaluation TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (design_id) REFERENCES teaching_designs (id)
            )
        """)

        # 创建使用统计表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usage_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stat_type TEXT NOT NULL,
                stat_value TEXT,
                stat_count INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)

        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_designs_course ON teaching_designs(course_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_designs_major ON teaching_designs(major)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_evaluations_design ON evaluations(design_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_feedbacks_design ON student_feedbacks(design_id)")

        conn.commit()
        print("✅ 数据库表初始化完成")

    def save_design(self, design: Dict) -> bool:
        """
        保存教学设计

        Args:
            design: 教学设计字典

        Returns:
            是否成功
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            now = datetime.now().isoformat()

            cursor.execute("""
                INSERT OR REPLACE INTO teaching_designs
                (id, course_name, major, grade, hours, teaching_objective,
                 student_level, teaching_style, design_content, metadata,
                 created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                design.get("id"),
                design.get("course_name"),
                design.get("major"),
                design.get("grade"),
                design.get("hours"),
                design.get("teaching_objective"),
                design.get("student_level"),
                design.get("teaching_style"),
                design.get("design_content"),
                json.dumps(design.get("metadata", {}), ensure_ascii=False),
                now,
                now
            ))

            conn.commit()
            print(f"✅ 教学设计已保存：{design.get('id')}")
            return True

        except Exception as e:
            print(f"❌ 保存教学设计失败：{e}")
            return False

    def get_design(self, design_id: str) -> Optional[Dict]:
        """
        获取教学设计

        Args:
            design_id: 教学设计ID

        Returns:
            教学设计字典，不存在返回None
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM teaching_designs WHERE id = ?
            """, (design_id,))

            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

        except Exception as e:
            print(f"❌ 获取教学设计失败：{e}")
            return None

    def list_designs(self, filters: Optional[Dict] = None,
                     limit: int = 50, offset: int = 0) -> List[Dict]:
        """
        列出教学设计

        Args:
            filters: 过滤条件
            limit: 返回数量限制
            offset: 偏移量

        Returns:
            教学设计列表
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            query = "SELECT * FROM teaching_designs"
            params = []

            # 添加过滤条件
            if filters:
                conditions = []
                if filters.get("course_name"):
                    conditions.append("course_name LIKE ?")
                    params.append(f"%{filters['course_name']}%")
                if filters.get("major"):
                    conditions.append("major LIKE ?")
                    params.append(f"%{filters['major']}%")
                if filters.get("grade"):
                    conditions.append("grade = ?")
                    params.append(filters['grade'])

                if conditions:
                    query += " WHERE " + " AND ".join(conditions)

            # 排序和分页
            query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

        except Exception as e:
            print(f"❌ 列出教学设计失败：{e}")
            return []

    def save_evaluation(self, evaluation: Dict) -> bool:
        """
        保存评估结果

        Args:
            evaluation: 评估结果字典

        Returns:
            是否成功
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            now = datetime.now().isoformat()

            cursor.execute("""
                INSERT INTO evaluations
                (id, design_id, overall_score, grade, criterion_scores, feedback, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                evaluation.get("id"),
                evaluation.get("design_id"),
                evaluation.get("overall_score"),
                evaluation.get("grade"),
                json.dumps(evaluation.get("criterion_scores", {}), ensure_ascii=False),
                json.dumps(evaluation.get("feedback", {}), ensure_ascii=False),
                now
            ))

            conn.commit()
            print(f"✅ 评估结果已保存：{evaluation.get('id')}")
            return True

        except Exception as e:
            print(f"❌ 保存评估结果失败：{e}")
            return False

    def save_feedback(self, feedback: Dict) -> bool:
        """
        保存学生反馈

        Args:
            feedback: 反馈字典

        Returns:
            是否成功
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            now = datetime.now().isoformat()

            cursor.execute("""
                INSERT INTO student_feedbacks
                (id, design_id, satisfaction, participation, understandability,
                 interest, comments, evaluation, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                feedback.get("id"),
                feedback.get("design_id"),
                feedback.get("scores", {}).get("satisfaction"),
                feedback.get("scores", {}).get("participation"),
                feedback.get("scores", {}).get("understandability"),
                feedback.get("scores", {}).get("interest"),
                feedback.get("comments"),
                json.dumps(feedback.get("evaluation", {}), ensure_ascii=False),
                now
            ))

            conn.commit()
            print(f"✅ 学生反馈已保存：{feedback.get('id')}")
            return True

        except Exception as e:
            print(f"❌ 保存学生反馈失败：{e}")
            return False

    def record_usage(self, stat_type: str, stat_value: str) -> bool:
        """
        记录使用统计

        Args:
            stat_type: 统计类型
            stat_value: 统计值

        Returns:
            是否成功
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            now = datetime.now().isoformat()

            # 检查是否已存在
            cursor.execute("""
                SELECT id, stat_count FROM usage_stats
                WHERE stat_type = ? AND stat_value = ?
            """, (stat_type, stat_value))

            row = cursor.fetchone()
            if row:
                # 更新计数
                cursor.execute("""
                    UPDATE usage_stats
                    SET stat_count = stat_count + 1
                    WHERE id = ?
                """, (row['id'],))
            else:
                # 插入新记录
                cursor.execute("""
                    INSERT INTO usage_stats
                    (stat_type, stat_value, stat_count, created_at)
                    VALUES (?, ?, 1, ?)
                """, (stat_type, stat_value, now))

            conn.commit()
            return True

        except Exception as e:
            print(f"❌ 记录使用统计失败：{e}")
            return False

    def get_statistics(self) -> Dict:
        """
        获取统计数据

        Returns:
            统计数据字典
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # 教学设计统计
            cursor.execute("SELECT COUNT(*) as count FROM teaching_designs")
            total_designs = cursor.fetchone()['count']

            cursor.execute("SELECT major, COUNT(*) as count FROM teaching_designs GROUP BY major")
            designs_by_major = {row['major']: row['count'] for row in cursor.fetchall()}

            # 评估统计
            cursor.execute("SELECT AVG(overall_score) as avg_score FROM evaluations")
            avg_score = cursor.fetchone()['avg_score'] or 0

            cursor.execute("SELECT grade, COUNT(*) as count FROM evaluations GROUP BY grade")
            evaluations_by_grade = {row['grade']: row['count'] for row in cursor.fetchall()}

            # 反馈统计
            cursor.execute("SELECT AVG(satisfaction) as avg_satisfaction FROM student_feedbacks")
            avg_satisfaction = cursor.fetchone()['avg_satisfaction'] or 0

            # 使用统计
            cursor.execute("""
                SELECT stat_type, stat_value, stat_count
                FROM usage_stats
                ORDER BY stat_count DESC
                LIMIT 10
            """)
            top_usage = [dict(row) for row in cursor.fetchall()]

            statistics = {
                "teaching_designs": {
                    "total": total_designs,
                    "by_major": designs_by_major
                },
                "evaluations": {
                    "average_score": round(avg_score, 2),
                    "by_grade": evaluations_by_grade
                },
                "student_feedbacks": {
                    "average_satisfaction": round(avg_satisfaction, 2)
                },
                "top_usage": top_usage
            }

            return statistics

        except Exception as e:
            print(f"❌ 获取统计数据失败：{e}")
            return {}

    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
            print("✅ 数据库连接已关闭")


def main():
    """主函数：测试数据库功能"""
    print("\n" + "="*60)
    print("💾 思政课程教学设计数据库系统")
    print("="*60 + "\n")

    # 创建数据库实例
    db = TeachingDesignDB()

    # 测试保存教学设计
    print("📝 测试保存教学设计...")
    test_design = {
        "id": "design_001",
        "course_name": "Python程序设计",
        "major": "计算机科学与技术",
        "grade": "本科二年级",
        "hours": "2学时",
        "teaching_objective": "知识传授与价值引领",
        "student_level": "中等",
        "teaching_style": "启发式",
        "design_content": "这是一个Python课程的教学设计方案...",
        "metadata": {
            "generation_id": "gen_001",
            "recommended_resources": []
        }
    }

    db.save_design(test_design)

    # 测试获取教学设计
    print("\n🔍 测试获取教学设计...")
    retrieved_design = db.get_design("design_001")
    if retrieved_design:
        print(f"✅ 找到教学设计：{retrieved_design['course_name']}")
    else:
        print("❌ 未找到教学设计")

    # 测试列出教学设计
    print("\n📋 测试列出教学设计...")
    designs = db.list_designs(filters={"major": "计算机"})
    print(f"✅ 找到 {len(designs)} 个教学设计")
    for design in designs:
        print(f"  - {design['course_name']} ({design['major']})")

    # 测试保存评估
    print("\n📊 测试保存评估结果...")
    test_evaluation = {
        "id": "eval_001",
        "design_id": "design_001",
        "overall_score": 85.5,
        "grade": "良好",
        "criterion_scores": {
            "教学目标": {"score": 90, "weight": 0.15},
            "教学内容": {"score": 85, "weight": 0.20}
        },
        "feedback": {
            "overall_comment": "整体设计良好",
            "strengths": ["目标明确"],
            "weaknesses": [],
            "suggestions": []
        }
    }

    db.save_evaluation(test_evaluation)

    # 测试保存反馈
    print("\n📝 测试保存学生反馈...")
    test_feedback = {
        "id": "fb_001",
        "design_id": "design_001",
        "scores": {
            "satisfaction": 8,
            "participation": 7,
            "understandability": 8,
            "interest": 7
        },
        "comments": "课程内容生动有趣",
        "evaluation": {
            "level": "优秀",
            "comment": "学生满意度很高",
            "action": "保持现有设计"
        }
    }

    db.save_feedback(test_feedback)

    # 测试使用统计
    print("\n📈 测试记录使用统计...")
    db.record_usage("course", "Python程序设计")
    db.record_usage("major", "计算机科学与技术")
    db.record_usage("method", "案例教学法")

    # 获取统计数据
    print("\n📊 获取统计数据...")
    stats = db.get_statistics()
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    # 关闭数据库
    db.close()

    print("\n✅ 数据库系统测试完成！\n")


if __name__ == "__main__":
    main()
