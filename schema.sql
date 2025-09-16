-- ユーザーテーブル
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_id VARCHAR(64) UNIQUE NOT NULL,
  password_hash VARCHAR(256) NOT NULL,
  name VARCHAR(64) NOT NULL,
  department VARCHAR(64),
  hobbies TEXT,
  favorite_drink VARCHAR(64),
  self_introduction TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 利用申請履歴
CREATE TABLE applications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  request_time TIMESTAMP NOT NULL,
  vending_place VARCHAR(64) NOT NULL,
  reason TEXT,
  status VARCHAR(32) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- マッチング履歴
CREATE TABLE matches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id_1 UUID REFERENCES users(id),
  user_id_2 UUID REFERENCES users(id),
  application_id_1 UUID REFERENCES applications(id),
  application_id_2 UUID REFERENCES applications(id),
  vending_place VARCHAR(64),
  match_time TIMESTAMP NOT NULL,
  message_1 TEXT,
  message_2 TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 予約情報
CREATE TABLE reservations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  reserved_time TIMESTAMP NOT NULL,
  vending_place VARCHAR(64) NOT NULL,
  status VARCHAR(32) NOT NULL,
  reminder_sent BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 会話話題履歴
CREATE TABLE topics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  match_id UUID REFERENCES matches(id),
  topic_text TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);