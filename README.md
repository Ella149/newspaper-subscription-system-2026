# 邮局订报管理系统

基于 **Python + MySQL** 的报刊订阅管理桌面系统，课程设计与实现项目。

- 语言与库：Python 3、PyMySQL、tkinter / tkinter.ttk
- 数据库：MySQL 8（utf8mb4）
- 界面：桌面程序，查询结果统一用 `ttk.Treeview` 表格渲染

## 功能范围

系统按 **4 大模块 / 16 个子功能** 设计：

| 模块 | 子功能 |
| --- | --- |
| 客户信息管理 | 客户新增、客户修改、客户查询、客户删除 |
| 报纸信息管理 | 报纸录入、报纸改价、报纸查询、报纸删除 |
| 订单订阅管理 | 新建订阅订单、订单明细录入、付款状态修改、订单查询导出 |
| 数据统计与数据库交互 | 报纸订阅量统计、客户订阅记录查询、数据库连接、视图数据查询 |

仓库内代码完整实现了其中 9 个业务操作链路（客户新增 / 校验、报刊全量查询、订单创建、客户订单查询、报刊销售查询、两类统计等）；客户信息修改、订单明细删除等操作已在数据访问层提供函数，界面尚未逐一接入。

## 数据库设计

**4 张表、20 个字段、3 个外键约束**，金额字段统一使用 `DECIMAL` 避免浮点误差。

```
customer (1) ──< order_main (N)
order_main (1) ──< order_detail (N) >── (1) newspaper
```

| 表 | 主键 | 外键 |
| --- | --- | --- |
| customer | cust_id | — |
| newspaper | paper_id | — |
| order_main | order_id | cust_id → customer |
| order_detail | (order_id, paper_id) 复合主键 | order_id → order_main，paper_id → newspaper |

建表与删表顺序严格按外键依赖排列（先删明细表再删主表），脚本可重复执行。完整脚本见 `db_init.sql`。

## 项目结构

```
newspaper-subscription-system/
├── db_init.sql                建库建表脚本 + 示例数据
├── db_config.py               连接配置，全部读环境变量，仓库不含任何密码
├── db_operations.py           数据访问层：12 个函数，纯 SQL，不依赖界面库
├── newspaper_gui.py           界面层：tkinter + ttk.Treeview
├── test_db_operations.py      13 条 unittest，mock 打桩，无需数据库服务即可运行
└── requirements.txt           依赖清单
```

数据访问层与界面层分离：`db_operations.py` 可独立测试、独立复用，界面层随时可替换。

## 快速开始

**1. 安装依赖**

```bash
pip install -r requirements.txt
```

只有一个 PyMySQL（纯 Python 库），不需要安装数据库服务端。

**2. 建库建表**

```bash
mysql -u root -p < db_init.sql
```

**3. 配置连接信息**

连接参数从环境变量读取，代码里不写死账号密码。运行前把 `DB_USER`、`DB_PASSWORD` 设成本机 MySQL 的账号与密码即可；`DB_HOST`、`DB_PORT`、`DB_NAME` 已给默认值（localhost / 3306 / db_newspaper），不一致再覆盖。

**4. 启动界面**

```bash
python newspaper_gui.py
```

## 运行测试

测试用 mock 替身打桩数据库连接，**不需要安装或启动 MySQL**，在第 1 步装好依赖后即可运行：

```bash
python -m unittest discover -v
```

预期输出：

```
Ran 13 tests in 0.00Xs

OK
```

测试覆盖：

- 所有查询使用 `%s` 参数占位符，SQL 文本中不出现拼接的用户输入（防注入）
- 客户编号、订单号自动生成规则（空表从 `KH001` / `DD001` 起，之后按当前最大值递增）
- 订单总金额按「单价 × 份数」逐项累加后写入主表
- 一次下单写入 1 条订单主表记录 + N 条订单明细记录，并提交事务
- 统计与客户订单查询确实关联了 order_main / order_detail / newspaper / customer 等表
- 只读查询不触发 commit

## 实现要点

- **参数化查询**：全部 SQL 使用占位符绑定参数，不做字符串拼接，规避注入
- **事务完整性**：创建订单时先写 `order_main`，再逐条写 `order_detail`，最后统一 `commit`
- **编号自动生成**：`SELECT MAX(id)` 取当前最大编号后加一，按 `KH001` / `DD001` 规则补零
- **界面复用**：同一张 Treeview 表格动态切换表头，渲染 7 类查询结果
- **输入校验**：订阅份数仅接受正整数、必填项非空校验、下单前校验客户是否存在，数据库异常统一捕获并提示

## 已知局限

- 课程设计项目，面向单机单用户场景，未处理并发、权限与登录鉴权
- 界面为桌面程序，需本地安装 Python 与 MySQL 才能启动，无法在浏览器直接体验；数据层逻辑可用上面的测试命令直接验证
- 客户与订单编号采用 `MAX + 1` 生成，多用户并发写入时存在冲突风险，生产环境应改用数据库自增或独立发号器
- 16 个子功能中，界面接入 9 个业务操作，其余功能在数据访问层已实现但界面未挂载，属于可继续完善项
