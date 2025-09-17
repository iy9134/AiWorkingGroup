# おごり自販機マッチングアプリ バックエンド主要実装例 (FastAPI + SQLAlchemy)
# DB設計は統合設計書・画面仕様書に準拠

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import sessionmaker, relationship, declarative_base, Session
from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt

DATABASE_URL = "sqlite:///./ogori.db"
SECRET_KEY = "secret" # 本番ではenv等で管理
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# DB準備
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Password hash
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# ER図に基づく主要テーブル
class Department(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"))
    password_hash = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    department = relationship("Department")
    profile = relationship("Profile", uselist=False, back_populates="user")

class Profile(Base):
    __tablename__ = "profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    hobby = Column(String(100))
    favorite_drink = Column(String(50))
    self_pr = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="profile")

class VendingMachine(Base):
    __tablename__ = "vending_machines"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    location = Column(String(100), nullable=False)

class Reservation(Base):
    __tablename__ = "reservations"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    vending_machine_id = Column(Integer, ForeignKey("vending_machines.id"))
    datetime = Column(DateTime, nullable=False)
    status = Column(String(20), nullable=False)
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class Matching(Base):
    __tablename__ = "matchings"
    id = Column(Integer, primary_key=True, index=True)
    user1_id = Column(Integer, ForeignKey("users.id"))
    user2_id = Column(Integer, ForeignKey("users.id"))
    vending_machine_id = Column(Integer, ForeignKey("vending_machines.id"))
    datetime = Column(DateTime, nullable=False)
    status = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class History(Base):
    __tablename__ = "histories"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    paired_user_id = Column(Integer, ForeignKey("users.id"))
    datetime = Column(DateTime, nullable=False)
    vending_machine_id = Column(Integer, ForeignKey("vending_machines.id"))
    violation_flag = Column(Boolean, default=False)
    times = Column(Integer, default=1)

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)

class Reminder(Base):
    __tablename__ = "reminders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    reservation_id = Column(Integer, ForeignKey("reservations.id"))
    remind_at = Column(DateTime, nullable=False)
    enabled = Column(Boolean, default=True)

# DB初期化
Base.metadata.create_all(bind=engine)

app = FastAPI(title="おごり自販機マッチングアプリ")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ユーザー認証・JWT
def authenticate_user(db: Session, employee_id: str, password: str):
    user = db.query(User).filter(User.employee_id == employee_id).first()
    if not user or not pwd_context.verify(password, user.password_hash):
        return None
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="認証失敗")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user

# APIエンドポイント例

@app.post("/auth/login")
def login(employee_id: str, password: str, db: Session = Depends(get_db)):
    user = authenticate_user(db, employee_id, password)
    if not user:
        raise HTTPException(status_code=400, detail="社員IDまたはパスワードが無効です")
    access_token = create_access_token(data={"sub": user.id})
    return {"access_token": access_token, "user": {"id": user.id, "name": user.name, "department": user.department.name}}

@app.get("/user/profile")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    return {
        "user": {"id": current_user.id, "name": current_user.name, "email": current_user.email, "department": current_user.department.name},
        "profile": {
            "hobby": profile.hobby if profile else "",
            "favorite_drink": profile.favorite_drink if profile else "",
            "self_pr": profile.self_pr if profile else ""
        }
    }

@app.put("/user/profile")
def update_profile(hobby: str = "", favorite_drink: str = "", self_pr: str = "", current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        profile = Profile(user_id=current_user.id)
    profile.hobby = hobby
    profile.favorite_drink = favorite_drink
    profile.self_pr = self_pr
    db.add(profile)
    db.commit()
    return {"result": "ok"}

# 他APIは統合設計書記載のエンドポイント・業務ロジックに準拠して追加

# 例: 予約申請
@app.post("/reservation/apply")
def reservation_apply(datetime_: str, vending_machine_id: int, reason: str = "", current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # 利用回数制限や規則違反チェックはここで実装
    dt = datetime.fromisoformat(datetime_)
    reservation = Reservation(user_id=current_user.id, vending_machine_id=vending_machine_id, datetime=dt, status="reserved", reason=reason)
    db.add(reservation)
    db.commit()
    return {"result": "reserved", "reservation_id": reservation.id}

# 例: 利用履歴取得
@app.get("/history")
def get_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    histories = db.query(History).filter(History.user_id == current_user.id).all()
    result = []
    for h in histories:
        paired_user = db.query(User).filter(User.id == h.paired_user_id).first()
        paired_dept = paired_user.department.name if paired_user else ""
        result.append({
            "datetime": h.datetime,
            "paired_user": paired_user.name if paired_user else "",
            "department": paired_dept,
            "times": h.times,
            "violation": h.violation_flag
        })
    return {"history": result}

# その他APIは統合設計書の設計と画面仕様をもとに追加してください