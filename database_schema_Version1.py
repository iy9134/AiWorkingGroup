"""
おごり自販機アプリ データベーススキーマ例（SQLAlchemyベース・コメント多め）

・主要テーブル（users, applications, matches, reservations, topics）
・AI連携や規則判定を考慮した設計
・UUID主キー採用（sqliteならString, PostgreSQLならUUID型）
・created_at, updated_at等のタイムスタンプあり
"""

from sqlalchemy import (
    Column, String, Integer, Text, DateTime, Boolean, ForeignKey, func, create_engine, Enum
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import uuid
import datetime

Base = declarative_base()

def gen_uuid():
    """UUID文字列生成関数（sqlite向け）"""
    return str(uuid.uuid4())

# --- 1. ユーザー情報テーブル（users） ---
class User(Base):
    __tablename__ = "users"
    # UUID主キー（社内IDと紐付く可能性もあるが、内部的にはUUID管理が安全）
    id = Column(String(36), primary_key=True, default=gen_uuid)
    employee_id = Column(String(32), unique=True, nullable=False)  # 社員ID（ログインID）
    password_hash = Column(String(128), nullable=False)            # パスワード（ハッシュ化必須）
    name = Column(String(64), nullable=False)                      # 氏名
    department = Column(String(64), nullable=False)                # 部署名
    hobbies = Column(Text)                                         # 趣味
    favorite_drink = Column(String(32))                            # 好きな飲み物
    self_introduction = Column(Text)                               # 自己紹介
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # 利用申請履歴とのリレーション
    applications = relationship("Application", back_populates="user")
    reservations = relationship("Reservation", back_populates="user")
    # matches: ペア履歴はuser_id_1, user_id_2両方から参照するため後述

# --- 2. 利用申請履歴テーブル（applications） ---
class Application(Base):
    __tablename__ = "applications"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    request_time = Column(DateTime, nullable=False)                # 利用希望時間
    vending_place = Column(String(32), nullable=False)             # 自販機場所
    reason = Column(Text)                                          # 利用申請理由
    status = Column(Enum("pending", "matched", "cancelled", name="application_status"), default="pending")
    created_at = Column(DateTime, default=func.now())

    user = relationship("User", back_populates="applications")
    # matches: 利用申請からマッチング（後述）

# --- 3. マッチング履歴テーブル（matches） ---
class Match(Base):
    __tablename__ = "matches"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id_1 = Column(String(36), ForeignKey("users.id"), nullable=False)
    user_id_2 = Column(String(36), ForeignKey("users.id"), nullable=False)
    application_id_1 = Column(String(36), ForeignKey("applications.id"), nullable=False)
    application_id_2 = Column(String(36), ForeignKey("applications.id"), nullable=False)
    vending_place = Column(String(32), nullable=False)
    match_time = Column(DateTime, nullable=False)
    message_1 = Column(Text)                                       # 一言メッセージ（1→2）
    message_2 = Column(Text)                                       # 一言メッセージ（2→1）
    created_at = Column(DateTime, default=func.now())

    # ペア両方とリレーション（User, Application）
    user1 = relationship("User", foreign_keys=[user_id_1])
    user2 = relationship("User", foreign_keys=[user_id_2])
    app1 = relationship("Application", foreign_keys=[application_id_1])
    app2 = relationship("Application", foreign_keys=[application_id_2])
    topics = relationship("Topic", back_populates="match")

# --- 4. 予約情報テーブル（reservations） ---
class Reservation(Base):
    __tablename__ = "reservations"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    reserved_time = Column(DateTime, nullable=False)
    vending_place = Column(String(32), nullable=False)
    status = Column(Enum("confirmed", "cancelled", name="reservation_status"), default="confirmed")
    reminder_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())

    user = relationship("User", back_populates="reservations")

# --- 5. 会話話題履歴テーブル（topics） ---
class Topic(Base):
    __tablename__ = "topics"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    match_id = Column(String(36), ForeignKey("matches.id"), nullable=False)
    topic_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now())

    match = relationship("Match", back_populates="topics")

# --- DB作成例 ---
if __name__ == "__main__":
    # SQLite例（PostgreSQLの場合はURL変更）
    engine = create_engine("sqlite:///ogori_vending_app.db")
    Base.metadata.create_all(engine)
    print("DBテーブル作成完了 (ogori_vending_app.db)")
    # サンプルデータ登録も可能

"""
【補足】
・テーブル間の関係が明確なのでSQL集計/AI連携も容易
・利用回数集計: applications テーブルで1日/週の申請数をSQLで算出
・未交流者抽出: matches テーブルからuser_id単位で未ペアユーザーを抽出
・AI連携: topics/matchesを使い、プロフィール+履歴を渡して話題生成APIに
・認証: password_hash列は必ずハッシュ化保存
・created_at/updated_atで監査や運用ログも記録可能
"""