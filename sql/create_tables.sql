-- Tạo bảng customers
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    country VARCHAR(50),
    first_purchase_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tạo bảng products
CREATE TABLE IF NOT EXISTS products (
    stock_code VARCHAR(20) PRIMARY KEY,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tạo bảng transactions
CREATE TABLE IF NOT EXISTS transactions (
    invoice_no VARCHAR(20),
    stock_code VARCHAR(20),
    customer_id VARCHAR(20),
    quantity INTEGER,
    unit_price DECIMAL(10,2),
    invoice_date TIMESTAMP,
    country VARCHAR(50),
    total_amount DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (stock_code) REFERENCES products(stock_code)
);

-- Tạo indexes để tối ưu performance
CREATE INDEX idx_transactions_customer_id ON transactions(customer_id);
CREATE INDEX idx_transactions_invoice_date ON transactions(invoice_date);
CREATE INDEX idx_transactions_stock_code ON transactions(stock_code);
