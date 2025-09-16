-- ==============================
-- ユーザー管理関連
-- ==============================

-- ユーザーテーブル: 社員の基本情報・プロフィールを管理
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),             -- ユニークID
  employee_id VARCHAR(64) UNIQUE NOT NULL,                   -- 社員ID（ログイン用）
  password_hash VARCHAR(256) NOT NULL,                       -- パスワード（ハッシュ化保存）
  name VARCHAR(64) NOT NULL,                                 -- 氏名
  department VARCHAR(64),                                    -- 部署
  hobbies TEXT,                                              -- 趣味
  favorite_drink VARCHAR(64),                                -- 好きな飲み物
  self_introduction TEXT,                                    -- 自己紹介
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,            -- 登録日時
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             -- 更新日時
);

-- ==============================
-- 利用申請・予約関連
-- ==============================

-- 利用申請履歴テーブル: 自販機利用申請の履歴を管理
CREATE TABLE applications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),             -- ユニークID
  user_id UUID REFERENCES users(id),                         -- 利用者ID（FK:users）
  request_time TIMESTAMP NOT NULL,                           -- 利用希望時間
  vending_place VARCHAR(64) NOT NULL,                        -- 自販機場所
  reason TEXT,                                               -- 利用申請理由（任意）
  status VARCHAR(32) NOT NULL,                               -- ステータス: pending/matched/cancelled
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             -- 申請日時
);

-- 予約情報テーブル: 利用希望時間帯の予約枠を管理
CREATE TABLE reservations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),             -- ユニークID
  user_id UUID REFERENCES users(id),                         -- 利用者ID（FK:users）
  reserved_time TIMESTAMP NOT NULL,                          -- 予約希望時間
  vending_place VARCHAR(64) NOT NULL,                        -- 予約自販機
  status VARCHAR(32) NOT NULL,                               -- ステータス: confirmed/cancelled
  reminder_sent BOOLEAN DEFAULT FALSE,                       -- リマインダー通知済みフラグ
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             -- 予約日時
);

-- ==============================
-- マッチング・履歴関連
-- ==============================

-- マッチング履歴テーブル: ペア成立履歴を管理
CREATE TABLE matches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),             -- ユニークID
  user_id_1 UUID REFERENCES users(id),                       -- ペア社員1（FK:users）
  user_id_2 UUID REFERENCES users(id),                       -- ペア社員2（FK:users）
  application_id_1 UUID REFERENCES applications(id),         -- 利用申請ID1（FK:applications）
  application_id_2 UUID REFERENCES applications(id),         -- 利用申請ID2（FK:applications）
  vending_place VARCHAR(64),                                 -- 待ち合わせ自販機
  match_time TIMESTAMP NOT NULL,                             -- 待ち合わせ時間
  message_1 TEXT,                                            -- 一言メッセージ（1→2）
  message_2 TEXT,                                            -- 一言メッセージ（2→1）
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             -- マッチ成立日時
);

-- ==============================
-- 会話支援・AI話題関連
-- ==============================

-- 会話話題履歴テーブル: AI提案された会話トピックの履歴
CREATE TABLE topics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),             -- ユニークID
  match_id UUID REFERENCES matches(id),                      -- マッチID（FK:matches）
  topic_text TEXT NOT NULL,                                  -- 話題内容
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP             -- 提案日時
);

-- ==============================
-- 備考: 集計や管理用途
-- ==============================
-- 利用回数や同週ペア成立履歴はSQL集計で管理
-- 未交流者リストはmatchesテーブルから抽出