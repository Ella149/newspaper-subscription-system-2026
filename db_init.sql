-- 创建数据库
CREATE DATABASE IF NOT EXISTS db_newspaper DEFAULT CHARACTER SET utf8mb4;
USE db_newspaper;

-- 先删订单明细表
DROP TABLE IF EXISTS order_detail;
-- 再删订单主表
DROP TABLE IF EXISTS order_main;
-- 再删报刊、客户表
DROP TABLE IF EXISTS newspaper;
DROP TABLE IF EXISTS customer;

-- 1、客户表
CREATE TABLE customer(
    cust_id CHAR(5) PRIMARY KEY,
    cust_name VARCHAR(20),
    phone VARCHAR(11),
    address VARCHAR(100),
    postcode VARCHAR(10)
);
INSERT INTO customer VALUES
('KH001','张阿姨','13800138001','无锡市梁溪区XX小区','214000'),
('KH002','李大爷','13900139002','无锡市滨湖区XX街道','214000');

-- 2、报刊表
CREATE TABLE newspaper(
    paper_id CHAR(4) PRIMARY KEY,
    paper_name VARCHAR(30),
    press VARCHAR(40),
    size VARCHAR(10),
    price DECIMAL(5,2)
);
INSERT INTO newspaper VALUES
('B001','人民日报','人民日报社','对开',1.50),
('B002','扬子晚报','江苏报业集团','四开',0.80);

-- 3、订单主表（包含total_amount、create_date所有必填字段）
CREATE TABLE order_main(
    order_id CHAR(5) PRIMARY KEY,
    cust_id CHAR(5),
    invoice_no VARCHAR(20),
    total_amount DECIMAL(8,2),
    create_date DATE,
    pay_status TINYINT,
    FOREIGN KEY(cust_id) REFERENCES customer(cust_id)
);
INSERT INTO order_main VALUES
('DD001','KH001','FP20260705',90.00,'2026-07-01',1),
('DD002','KH002','FP20260702',24.00,'2026-07-03',0);

-- 4、订单明细表（最后创建，依赖两张主表）
CREATE TABLE order_detail(
    order_id CHAR(5),
    paper_id CHAR(4),
    count INT,
    subtotal DECIMAL(8,2),
    PRIMARY KEY(order_id,paper_id),
    FOREIGN KEY(order_id) REFERENCES order_main(order_id),
    FOREIGN KEY(paper_id) REFERENCES newspaper(paper_id)
);
INSERT INTO order_detail VALUES
('DD001','B001',30,45.00),
('DD001','B002',50,40.00),
('DD002','B002',30,24.00);
