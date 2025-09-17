-- おごり自販機マッチングアプリ 統合設計書・画面仕様書に基づくDBスキーマ (PostgreSQL例)

-- 部署マスタ
CREATE TABLE departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- 社員情報 (ユーザ)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(50) NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id) ON DELETE RESTRICT,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 自己紹介カード (プロフィール)
CREATE TABLE profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    hobby VARCHAR(100),
    favorite_drink VARCHAR(50),
    self_pr TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 自販機マスタ
CREATE TABLE vending_machines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    location VARCHAR(100) NOT NULL
);

-- 利用申請・予約管理
CREATE TABLE reservations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    vending_machine_id INTEGER NOT NULL REFERENCES vending_machines(id) ON DELETE RESTRICT,
    datetime TIMESTAMP NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('reserved','cancelled','completed')),
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- マッチング結果
CREATE TABLE matchings (
    id SERIAL PRIMARY KEY,
    user1_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user2_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    vending_machine_id INTEGER NOT NULL REFERENCES vending_machines(id) ON DELETE RESTRICT,
    datetime TIMESTAMP NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('matched','completed','cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 利用履歴（規則違反含む）
CREATE TABLE histories (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    paired_user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    datetime TIMESTAMP NOT NULL,
    vending_machine_id INTEGER NOT NULL REFERENCES vending_machines(id) ON DELETE RESTRICT,
    violation_flag BOOLEAN DEFAULT FALSE,
    times INTEGER DEFAULT 1
);

-- 通知履歴
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL CHECK (type IN ('push','mail')),
    message TEXT NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- リマインダー設定
CREATE TABLE reminders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reservation_id INTEGER NOT NULL REFERENCES reservations(id) ON DELETE CASCADE,
    remind_at TIMESTAMP NOT NULL,
    enabled BOOLEAN DEFAULT TRUE
);

-- インデックス例
CREATE INDEX idx_reservations_user ON reservations(user_id);
CREATE INDEX idx_matchings_user1 ON matchings(user1_id);
CREATE INDEX idx_matchings_user2 ON matchings(user2_id);
CREATE INDEX idx_histories_user ON histories(user_id);
CREATE INDEX idx_histories_paired_user ON histories(paired_user_id);
CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_reminders_user ON reminders(user_id);

-- 画面・業務仕様に応じた追加制約例
-- 1日/週の利用回数制限や規則違反チェック等はアプリロジックで実装
-- 利用申請・予約・マッチングは業務規則に応じた処理（排他/重複管理等）をアプリで制御

-- サンプルデータ挿入例
-- INSERT INTO departments (name) VALUES ('営業部'), ('企画部'), ('IT部'), ('総務部');
-- INSERT INTO vending_machines (name, location) VALUES ('自販機A','1F'), ('自販機B','2F'), ('自販機C','3F');

-- 参考: パスワードは必ずハッシュ化してinsertすること