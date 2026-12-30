import tkinter as tk
from tkinter import messagebox, ttk

from db_operations import (
    get_db_conn,
    check_customer,
    add_new_customer,
    update_cust_phone,
    delete_order_detail,
    query_cust_all_order,
    stat_cust_total,
    select_all_paper,
    get_paper_price,
    query_paper_sell,
    stat_paper_total,
    create_new_order,
)

class NewspaperSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("邮局订报管理子系统【表格展示版】")
        self.root.geometry("950x650")
        self.root.resizable(False, False)

        # 客户信息输入区
        tk.Label(root,text="客户编号:",font=("微软雅黑",10)).place(x=20,y=15)
        self.var_cid = tk.StringVar()
        tk.Entry(root,textvariable=self.var_cid,width=12).place(x=90,y=15)
        tk.Label(root,text="姓名:",font=("微软雅黑",10)).place(x=160,y=15)
        self.var_cname = tk.StringVar()
        tk.Entry(root,textvariable=self.var_cname,width=10).place(x=200,y=15)
        tk.Label(root,text="电话:",font=("微软雅黑",10)).place(x=280,y=15)
        self.var_phone = tk.StringVar()
        tk.Entry(root,textvariable=self.var_phone,width=12).place(x=320,y=15)
        tk.Label(root,text="地址:",font=("微软雅黑",10)).place(x=420,y=15)
        self.var_addr = tk.StringVar()
        tk.Entry(root,textvariable=self.var_addr,width=20).place(x=460,y=15)
        tk.Label(root,text="邮编:",font=("微软雅黑",10)).place(x=630,y=15)
        self.var_post = tk.StringVar()
        tk.Entry(root,textvariable=self.var_post,width=10).place(x=670,y=15)
        tk.Button(root,text="新增客户",command=self.add_cust_btn,bg="#bcebff",width=8).place(x=760,y=12)

        # 订阅报刊输入区
        tk.Label(root,text="发票号:",font=("微软雅黑",10)).place(x=20,y=50)
        self.var_invoice = tk.StringVar(value="FP2026070001")
        tk.Entry(root,textvariable=self.var_invoice,width=22).place(x=80,y=50)
        tk.Label(root,text="订阅报刊:",font=("微软雅黑",10)).place(x=250,y=50)
        self.paper_box = ttk.Combobox(root,values=["B001 人民日报","B002 扬子晚报"],width=16)
        self.paper_box.place(x=320,y=50)
        self.paper_box.current(0)
        tk.Label(root,text="份数:",font=("微软雅黑",10)).place(x=490,y=50)
        self.var_num = tk.StringVar(value="2")
        tk.Entry(root,textvariable=self.var_num,width=8).place(x=530,y=50)
        tk.Button(root,text="加入订阅清单",command=self.add_paper_list,bg="#d9ffdd",width=10).place(x=600,y=48)
        self.paper_list = []

        # 功能按钮第一行
        btn_y = 90
        tk.Button(root,text="校验客户",command=self.check_cust_btn,width=10,bg="#bcebff").place(x=20,y=btn_y)
        tk.Button(root,text="生成订单(开票)",command=self.make_order_btn,width=12,bg="#96f096").place(x=120,y=btn_y)
        tk.Button(root,text="清空输入",command=self.clear_all,width=10,bg="#ffd6e0").place(x=250,y=btn_y)
        tk.Button(root,text="查询全部报刊",command=self.show_all_paper,width=12,bg="#fff2b3").place(x=360,y=btn_y)
        tk.Button(root,text="查询全部客户",command=self.show_all_cust,width=12,bg="#e5ccff").place(x=490,y=btn_y)

        # 功能按钮第二行
        btn_y2 = 125
        tk.Button(root,text="查该客户全部订单",command=self.query_cust_order,width=14,bg="#ffdfb3").place(x=20,y=btn_y2)
        tk.Button(root,text="查报刊全部销售",command=self.query_paper_sell_btn,width=14,bg="#b3eaff").place(x=160,y=btn_y2)
        tk.Button(root,text="客户订阅统计",command=self.stat_cust_btn,width=12,bg="#ffc2b3").place(x=300,y=btn_y2)
        tk.Button(root,text="报刊销售统计",command=self.stat_paper_btn,width=12,bg="#d3ffb3").place(x=420,y=btn_y2)
        tk.Button(root,text="清空订阅清单",command=self.clear_paper_list,width=12,bg="#ffb3b3").place(x=540,y=btn_y2)

        # ==========核心修改：创建表格Treeview，替代原来的Text文本框==========
        table_frame = tk.Frame(root)
        table_frame.place(x=15, y=160, width=920, height=450)
        # 滚动条
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        # 表格控件
        self.table = ttk.Treeview(table_frame, yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set, show="headings")
        scroll_y.config(command=self.table.yview)
        scroll_x.config(command=self.table.xview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table.pack(fill=tk.BOTH, expand=True)

    # 清空表格所有数据
    def clear_table(self):
        for item in self.table.get_children():
            self.table.delete(item)

    # 新增客户
    def add_cust_btn(self):
        name = self.var_cname.get().strip()
        phone = self.var_phone.get().strip()
        addr = self.var_addr.get().strip()
        post = self.var_post.get().strip()
        if not all([name,phone,addr,post]):
            messagebox.showwarning("提示","客户信息不能空！")
            return
        newcid = add_new_customer(name,phone,addr,post)
        messagebox.showinfo("新增成功",f"自动生成客户编号：{newcid}")

    # 校验客户
    def check_cust_btn(self):
        cid = self.var_cid.get().strip()
        if not cid:
            messagebox.showwarning("提示","输入客户编号！")
            return
        res = check_customer(cid)
        self.clear_table()
        if res:
            # 设置客户表头
            self.table["columns"] = ("cust_id","name","phone","addr","post")
            self.table.heading("cust_id", text="客户编号")
            self.table.heading("name", text="姓名")
            self.table.heading("phone", text="电话")
            self.table.heading("addr", text="地址")
            self.table.heading("post", text="邮编")
            self.table.column("cust_id", width=80)
            self.table.column("name", width=80)
            self.table.column("phone", width=110)
            self.table.column("addr", width=320)
            self.table.column("post", width=80)
            self.table.insert("", tk.END, values=res)
        else:
            messagebox.showerror("查询结果",f"客户{cid}不存在")

    # 加入订阅清单（保留份数负数/非法字符校验）
    def add_paper_list(self):
        paper_str = self.paper_box.get()
        pid = paper_str.split(" ")[0]
        num_str = self.var_num.get().strip()
        # 校验是否纯数字
        if not num_str.isdigit():
            messagebox.showerror("输入错误","份数仅允许正整数，不能输入文字、符号、小数！")
            return
        num = int(num_str)
        if num <= 0:
            messagebox.showerror("输入错误","订阅份数不能为0或负数，请输入1及以上数字！")
            return
        self.paper_list.append((pid,num))
        messagebox.showinfo("添加成功",f"已添加：{paper_str} {num}份")

    # 生成订单
    def make_order_btn(self):
        cid = self.var_cid.get().strip()
        inv = self.var_invoice.get().strip()
        if not cid or not inv:
            messagebox.showwarning("提示","客户编号、发票号不能为空")
            return
        if not self.paper_list:
            messagebox.showwarning("提示","请先加入订阅报刊清单！")
            return
        if not check_customer(cid):
            messagebox.showerror("错误","客户不存在，无法下单")
            return
        try:
            total,oid = create_new_order(cid,inv,self.paper_list)
            messagebox.showinfo("订购成功",f"订单{oid}创建完成，总金额{total}元")
            self.paper_list.clear()
        except Exception as e:
            messagebox.showerror("创建失败",str(e))

    # 查询全部报刊 表格展示
    def show_all_paper(self):
        data = select_all_paper()
        self.clear_table()
        # 设置报刊表头
        self.table["columns"] = ("pid","pname","press","size","price")
        self.table.heading("pid", text="报刊编号")
        self.table.heading("pname", text="报刊名称")
        self.table.heading("press", text="出版社")
        self.table.heading("size", text="版面")
        self.table.heading("price", text="单价(元)")
        self.table.column("pid", width=80)
        self.table.column("pname", width=140)
        self.table.column("press", width=220)
        self.table.column("size", width=100)
        self.table.column("price", width=80)
        for row in data:
            self.table.insert("", tk.END, values=row)

    # 查询全部客户 表格展示
    def show_all_cust(self):
        conn = get_db_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customer")
        data = cur.fetchall()
        cur.close()
        conn.close()
        self.clear_table()
        # 客户表头
        self.table["columns"] = ("cid","cname","phone","addr","post")
        self.table.heading("cid", text="客户编号")
        self.table.heading("cname", text="姓名")
        self.table.heading("phone", text="联系电话")
        self.table.heading("addr", text="地址")
        self.table.heading("post", text="邮编")
        self.table.column("cid", width=80)
        self.table.column("cname", width=80)
        self.table.column("phone", width=110)
        self.table.column("addr", width=350)
        self.table.column("post", width=80)
        for row in data:
            self.table.insert("", tk.END, values=row)

    # 查询客户所有订单 表格展示
    def query_cust_order(self):
        cid = self.var_cid.get().strip()
        if not cid:
            messagebox.showwarning("提示","输入客户编号")
            return
        data = query_cust_all_order(cid)
        self.clear_table()
        # 订单详情表头
        self.table["columns"] = ("oid","invoice","total","date","pname","count","sub")
        self.table.heading("oid", text="订单号")
        self.table.heading("invoice", text="发票号")
        self.table.heading("total", text="订单总额")
        self.table.heading("date", text="下单日期")
        self.table.heading("pname", text="报刊名称")
        self.table.heading("count", text="订阅份数")
        self.table.heading("sub", text="小计金额")
        self.table.column("oid", width=80)
        self.table.column("invoice", width=130)
        self.table.column("total", width=90)
        self.table.column("date", width=100)
        self.table.column("pname", width=120)
        self.table.column("count", width=80)
        self.table.column("sub", width=90)
        if not data:
            messagebox.showinfo("提示","该客户暂无任何订单记录")
            return
        for row in data:
            self.table.insert("", tk.END, values=row)

    # 查询报刊销售记录 表格展示
    def query_paper_sell_btn(self):
        paper_str = self.paper_box.get()
        pid = paper_str.split(" ")[0]
        data = query_paper_sell(pid)
        self.clear_table()
        # 销售记录表头
        self.table["columns"] = ("oid","cname","count","sub","date")
        self.table.heading("oid", text="订单号")
        self.table.heading("cname", text="订阅客户")
        self.table.heading("count", text="份数")
        self.table.heading("sub", text="小计")
        self.table.heading("date", text="订购日期")
        self.table.column("oid", width=80)
        self.table.column("cname", width=120)
        self.table.column("count", width=80)
        self.table.column("sub", width=90)
        self.table.column("date", width=110)
        if not data:
            messagebox.showinfo("提示",f"{paper_str}暂无销售记录")
            return
        for row in data:
            self.table.insert("", tk.END, values=row)

    # 客户统计表格
    def stat_cust_btn(self):
        cid = self.var_cid.get().strip()
        if not cid:
            messagebox.showwarning("输入客户编号")
            return
        res = stat_cust_total(cid)
        kind,count,money = res[0] or 0, res[1] or 0, res[2] or 0
        self.clear_table()
        self.table["columns"] = ("type","num")
        self.table.heading("type", text="统计项目")
        self.table.heading("num", text="数值")
        self.table.column("type", width=180)
        self.table.column("num", width=120)
        self.table.insert("", tk.END, values=["订阅报刊种类", f"{kind} 种"])
        self.table.insert("", tk.END, values=["总订阅份数", f"{count} 份"])
        self.table.insert("", tk.END, values=["累计消费总额", f"{money} 元"])

    # 报刊销售统计表格
    def stat_paper_btn(self):
        paper_str = self.paper_box.get()
        pid = paper_str.split(" ")[0]
        res = stat_paper_total(pid)
        count,money = res[0] or 0, res[1] or 0
        self.clear_table()
        self.table["columns"] = ("type","num")
        self.table.heading("type", text="统计项目")
        self.table.heading("num", text="数值")
        self.table.column("type", width=180)
        self.table.column("num", width=120)
        self.table.insert("", tk.END, values=["总订购份数", f"{count} 份"])
        self.table.insert("", tk.END, values=["累计销售金额", f"{money} 元"])

    def clear_paper_list(self):
        self.paper_list.clear()
        messagebox.showinfo("提示","订阅清单已全部清空")

    def clear_all(self):
        self.var_cid.set("")
        self.var_cname.set("")
        self.var_phone.set("")
        self.var_addr.set("")
        self.var_post.set("")
        self.var_invoice.set("FP2026070001")
        self.var_num.set("2")
        self.paper_list.clear()
        self.clear_table()

if __name__ == "__main__":
    win = tk.Tk()
    app = NewspaperSystemGUI(win)
    win.mainloop()