import pymysql

from db_config import DB

# 数据库连接
def get_db_conn():
    conn = pymysql.connect(
        host=DB["host"],
        port=DB["port"],
        user=DB["user"],
        password=DB["password"],
        database=DB["database"],
        charset=DB["charset"]
    )
    return conn

# 1.客户相关
def check_customer(cust_id):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customer WHERE cust_id=%s", [cust_id])
    res = cur.fetchone()
    cur.close()
    conn.close()
    return res

def add_new_customer(name,phone,addr,post):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT MAX(cust_id) FROM customer")
    max_id = cur.fetchone()[0]
    if max_id is None:
        new_cid = "KH001"
    else:
        num = int(max_id[2:]) + 1
        new_cid = f"KH{num:03d}"
    cur.execute("INSERT INTO customer(cust_id,cust_name,phone,address,postcode) VALUES(%s,%s,%s,%s,%s)",
                [new_cid,name,phone,addr,post])
    conn.commit()
    cur.close()
    conn.close()
    return new_cid

def update_cust_phone(cid,new_phone):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("UPDATE customer SET phone=%s WHERE cust_id=%s", [new_phone,cid])
    conn.commit()
    cur.close()
    conn.close()

def delete_order_detail(oid,pid):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM order_detail WHERE order_id=%s AND paper_id=%s", [oid,pid])
    conn.commit()
    cur.close()
    conn.close()

# 查询客户全部订单
def query_cust_all_order(cid):
    conn = get_db_conn()
    cur = conn.cursor()
    sql = """
    SELECT o.order_id,o.invoice_no,o.total_amount,o.create_date,p.paper_name,d.count,d.subtotal
    FROM order_main o
    JOIN order_detail d ON o.order_id=d.order_id
    JOIN newspaper p ON d.paper_id=p.paper_id
    WHERE o.cust_id=%s
    """
    cur.execute(sql,[cid])
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def stat_cust_total(cid):
    conn = get_db_conn()
    cur = conn.cursor()
    sql = """
    SELECT COUNT(DISTINCT d.paper_id),SUM(d.count),SUM(d.subtotal)
    FROM order_main o JOIN order_detail d ON o.order_id=d.order_id WHERE o.cust_id=%s
    """
    cur.execute(sql,[cid])
    res = cur.fetchone()
    cur.close()
    conn.close()
    return res

# 2.报刊相关
def select_all_paper():
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM newspaper")
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def get_paper_price(paper_id):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT price FROM newspaper WHERE paper_id=%s", [paper_id])
    price = cur.fetchone()[0]
    cur.close()
    conn.close()
    return price

def query_paper_sell(pid):
    conn = get_db_conn()
    cur = conn.cursor()
    sql = """
    SELECT o.order_id,c.cust_name,d.count,d.subtotal,o.create_date
    FROM order_detail d
    JOIN order_main o ON d.order_id=o.order_id
    JOIN customer c ON o.cust_id=c.cust_id
    WHERE d.paper_id=%s
    """
    cur.execute(sql,[pid])
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def stat_paper_total(pid):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT SUM(count),SUM(subtotal) FROM order_detail WHERE paper_id=%s",[pid])
    res = cur.fetchone()
    cur.close()
    conn.close()
    return res

# 3.创建订单
def create_new_order(cust_id, invoice, paper_list):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT MAX(order_id) FROM order_main")
    max_oid = cur.fetchone()[0]
    if max_oid is None:
        order_id = "DD001"
    else:
        num = int(max_oid[2:]) + 1
        order_id = f"DD{num:03d}"
    total = 0
    for pid, num in paper_list:
        p = get_paper_price(pid)
        sub = p * num
        total += sub
    cur.execute("INSERT INTO order_main(order_id,cust_id,invoice_no,total_amount,create_date,pay_status) VALUES(%s,%s,%s,%s,CURDATE(),0)",
                [order_id,cust_id,invoice,total])
    for pid, num in paper_list:
        p = get_paper_price(pid)
        sub = p * num
        cur.execute("INSERT INTO order_detail(order_id,paper_id,count,subtotal) VALUES(%s,%s,%s,%s)",
                    [order_id,pid,num,sub])
    conn.commit()
    cur.close()
    conn.close()
    return total, order_id

# 界面主体（修改：删除Text文本框，改用Treeview表格）
