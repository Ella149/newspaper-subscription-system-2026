"""邮局订报系统 —— 数据访问层单元测试。

这套测试用 mock 替身打桩数据库连接，**不需要安装或启动 MySQL 即可运行**：

    python -m unittest discover -s tests -v

覆盖点：
1. 所有查询走参数化占位符，不拼接 SQL 字符串（防注入）
2. 客户编号 / 订单号自动生成规则
3. 订单总金额按"单价 × 份数"逐项累加
4. 下单时订单主表与订单明细表同时写入并提交事务
5. 多表联查语句确实关联了对应的表
"""

import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import db_operations as db


class FakeCursor:
    """按 SQL 关键字路由返回结果的假游标。"""

    def __init__(self, rules, log):
        self.rules = rules
        self.log = log
        self.payload = None

    def execute(self, sql, params=None):
        normalized = " ".join(sql.split())
        self.log.append((normalized, params))
        for pattern, kind, value in self.rules:
            if re.search(pattern, normalized, re.IGNORECASE):
                self.payload = (kind, value)
                return
        self.payload = None

    def fetchone(self):
        if self.payload is None:
            return None
        kind, value = self.payload
        return value if kind == "one" else (value[0] if value else None)

    def fetchall(self):
        if self.payload is None:
            return []
        kind, value = self.payload
        return value if kind == "all" else [value]

    def close(self):
        pass


class FakeConnection:
    def __init__(self, rules):
        self.rules = rules
        self.log = []
        self.commits = 0
        self.closed = False

    def cursor(self):
        return FakeCursor(self.rules, self.log)

    def commit(self):
        self.commits += 1

    def close(self):
        self.closed = True

    def executed_sql(self):
        return [sql for sql, _ in self.log]

    def find(self, keyword):
        return [(s, p) for s, p in self.log if keyword.lower() in s.lower()]


def patch_conn(rules):
    fake = FakeConnection(rules)
    return mock.patch.object(db, "get_db_conn", return_value=fake), fake


class TestCheckCustomer(unittest.TestCase):
    def test_query_is_parameterized_not_concatenated(self):
        connector, fake = patch_conn([
            (r"FROM customer", "one", ("KH001", "张阿姨", "13800138001", "无锡", "214000")),
        ])
        with connector:
            row = db.check_customer("KH001")
        self.assertIsNotNone(row)
        sql, params = fake.find("FROM customer")[0]
        self.assertIn("cust_id=%s", sql)
        self.assertNotIn("KH001", sql, "客户编号不应被拼接进 SQL 文本")
        self.assertEqual(params, ["KH001"])

    def test_missing_customer_returns_none(self):
        connector, _ = patch_conn([(r"IMPOSSIBLE", "one", None)])
        with connector:
            self.assertIsNone(db.check_customer("KH999"))


class TestAddNewCustomer(unittest.TestCase):
    def test_id_is_KH001_when_table_empty(self):
        connector, fake = patch_conn([
            (r"SELECT MAX\(cust_id\)", "one", (None,)),
            (r"INSERT INTO customer", "one", None),
        ])
        with connector:
            new_id = db.add_new_customer("王小明", "13800000000", "无锡市", "214000")
        self.assertEqual(new_id, "KH001")

    def test_id_increments_from_current_max(self):
        connector, _ = patch_conn([
            (r"SELECT MAX\(cust_id\)", "one", ("KH009",)),
            (r"INSERT INTO customer", "one", None),
        ])
        with connector:
            new_id = db.add_new_customer("王小明", "13800000000", "无锡市", "214000")
        self.assertEqual(new_id, "KH010")

    def test_insert_and_commit(self):
        connector, fake = patch_conn([
            (r"SELECT MAX\(cust_id\)", "one", ("KH002",)),
            (r"INSERT INTO customer", "one", None),
        ])
        with connector:
            db.add_new_customer("李雷", "13900000000", "滨湖区", "214000")
        self.assertEqual(len(fake.find("INSERT INTO customer")), 1)
        self.assertEqual(fake.commits, 1, "写入后必须提交事务")


class TestCreateNewOrder(unittest.TestCase):
    RULES = [
        (r"SELECT MAX\(order_id\)", "one", ("DD001",)),
        (r"SELECT price FROM newspaper", "one", (1.50,)),
        (r"INSERT INTO order_main", "one", None),
        (r"INSERT INTO order_detail", "one", None),
    ]

    def test_order_id_follows_max(self):
        connector, _ = patch_conn(self.RULES)
        with connector:
            _, order_id = db.create_new_order("KH001", "FP001", [("B001", 30)])
        self.assertEqual(order_id, "DD002")

    def test_total_is_unit_price_times_count_summed(self):
        """B001 单价 1.50 × 30 份 = 45.00，B001 再来 1.50 × 10 份 = 15.00，合计 60.00。"""
        connector, fake = patch_conn(self.RULES)
        with connector:
            total, _ = db.create_new_order("KH001", "FP001", [("B001", 30), ("B001", 10)])
        self.assertAlmostEqual(total, 60.00, places=2)
        main_sql, main_params = fake.find("INSERT INTO order_main")[0]
        self.assertIn("total_amount", main_sql)
        self.assertAlmostEqual(main_params[3], 60.00, places=2)

    def test_writes_one_main_row_and_one_detail_row_per_paper(self):
        connector, fake = patch_conn(self.RULES)
        with connector:
            db.create_new_order("KH001", "FP001", [("B001", 30), ("B002", 50)])
        self.assertEqual(len(fake.find("INSERT INTO order_main")), 1)
        self.assertEqual(len(fake.find("INSERT INTO order_detail")), 2)
        self.assertGreaterEqual(fake.commits, 1)

    def test_detail_rows_bind_paper_id_and_count(self):
        connector, fake = patch_conn(self.RULES)
        with connector:
            db.create_new_order("KH001", "FP001", [("B001", 30), ("B002", 50)])
        details = fake.find("INSERT INTO order_detail")
        paper_ids = [params[1] for _, params in details]
        counts = [params[2] for _, params in details]
        self.assertEqual(paper_ids, ["B001", "B002"])
        self.assertEqual(counts, [30, 50])


class TestJoinQueries(unittest.TestCase):
    def test_customer_order_query_joins_three_tables(self):
        connector, fake = patch_conn([(r"FROM order_main", "all", [])])
        with connector:
            db.query_cust_all_order("KH001")
        sql = fake.find("FROM order_main")[0][0]
        for table in ("order_main", "order_detail", "newspaper"):
            self.assertIn(table, sql)
        self.assertEqual(sql.count("JOIN"), 2)

    def test_paper_sell_query_joins_three_tables(self):
        connector, fake = patch_conn([(r"FROM order_detail", "all", [])])
        with connector:
            db.query_paper_sell("B001")
        sql = fake.find("FROM order_detail")[0][0]
        for table in ("order_detail", "order_main", "customer"):
            self.assertIn(table, sql)

    def test_customer_stat_returns_aggregated_row(self):
        connector, _ = patch_conn([
            (r"COUNT\(DISTINCT d\.paper_id\)", "one", (2, 80, 144.0)),
        ])
        with connector:
            kinds, count, money = db.stat_cust_total("KH001")
        self.assertEqual((kinds, count, money), (2, 80, 144.0))


class TestSelectAllPaper(unittest.TestCase):
    def test_returns_all_rows(self):
        rows = [("B001", "人民日报", "人民日报社", "对开", 1.50),
                ("B002", "扬子晚报", "江苏报业集团", "四开", 0.80)]
        connector, fake = patch_conn([(r"SELECT \* FROM newspaper", "all", rows)])
        with connector:
            data = db.select_all_paper()
        self.assertEqual(len(data), 2)
        self.assertEqual(fake.commits, 0, "只读查询不应提交事务")


if __name__ == "__main__":
    unittest.main(verbosity=2)
