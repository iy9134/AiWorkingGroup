"""
おごり自販機マッチングアプリ バックエンド（FastAPI + SQLAlchemy版）
・DB（database_schema_Version1.py）と連携して本番運用できる形に修正
・ダミーデータ廃止、DBアクセス（SessionLocal）へ
・API仕様は基本そのまま、Profile, Applicationだけ実装（他も同様に拡張可能）
"""

from fastapi import FastAPI, HTTPException, Form, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from database_schema_Version1 import Base, User, Application, gen_uuid

import datetime

DATABASE_URL = "sqlite:///ogori_vending_app.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS: フロント連携用（必要な場合のみ）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DBセッションの依存関数 ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 利用申請API（DB保存） ---
@app.post("/api/applications")
def create_application(
    user_id: str = Form(...),
    request_time: str = Form(...),  # ISO8601形式で送ること（例: "2025-09-16T15:30:00"）
    vending_place: str = Form(...),
    reason: str = Form(""),
    db: Session = Depends(get_db)
):
    # 利用回数制限などのロジックは必要に応じて追加
    app_obj = Application(
        id=gen_uuid(),
        user_id=user_id,
        request_time=datetime.datetime.fromisoformat(request_time),
        vending_place=vending_place,
        reason=reason
    )
    db.add(app_obj)
    db.commit()
    db.refresh(app_obj)
    return JSONResponse(content={"ok": True, "id": app_obj.id})

# --- プロフィール取得API（DBから） ---
@app.get("/api/profile/{user_id}")
def get_profile(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Profile not found")
    # API設計に合わせて返却
    return {
        "id": user.id,
        "name": user.name,
        "department": user.department,
        "hobbies": user.hobbies,
        "favorite_drink": user.favorite_drink,
        "self_introduction": user.self_introduction
    }

# --- 申請フォームHTML（例） ---
@app.get("/application", response_class=HTMLResponse)
async def application_form():
    # vending_list: DBに自販機マスタがあればそちら参照
    vending_list = ["1F自販機", "2F自販機", "3F自販機"]
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <title>自販機利用申請</title>
      <style>
        body {{ font-family: Arial; background: #f9f9f9; }}
        .form-container {{ background: #fff; padding: 2em; margin: auto; width: 350px; border-radius: 8px; box-shadow: 0 2px 8px #ccc; }}
        label, input, select {{ display: block; margin-bottom: 1em; width: 100%; }}
        button {{ background: #007bff; color: #fff; border: none; padding: 0.7em; border-radius: 4px; }}
      </style>
    </head>
    <body>
      <div class="form-container">
        <h3>利用申請</h3>
        <form method="post" action="/api/applications">
          <label>ユーザーID</label>
          <input name="user_id" required />
          <label>希望時間帯（例: 2025-09-16T15:30:00）</label>
          <input type="text" name="request_time" required />
          <label>待ち合わせ場所</label>
          <select name="vending_place">
            {''.join([f'<option value="{v}">{v}</option>' for v in vending_list])}
          </select>
          <label>申請理由</label>
          <input name="reason" />
          <button type="submit">申請する</button>
        </form>
      </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

# --- ダッシュボード画面HTML（例） ---
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(db: Session = Depends(get_db)):
    # サンプル: DBから最初のユーザーを表示
    user = db.query(User).first()
    profile = user if user else None
    name = profile.name if profile else "未登録"
    department = profile.department if profile else "-"
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <title>ダッシュボード</title>
      <style>
        body {{ font-family: Arial; background: #eef; }}
        .main {{ margin: auto; width: 400px; background: #fff; padding: 2em; border-radius: 8px; box-shadow: 0 2px 8px #ccc; }}
        h3 {{ margin-bottom: 0.5em; }}
        ul {{ padding-left: 1.2em; }}
        .btn {{ display: inline-block; margin: 0.5em 0; background: #28a745; color: #fff; padding: 0.5em 1em; border-radius: 4px; text-decoration: none; }}
      </style>
    </head>
    <body>
      <div class="main">
        <h3>こんにちは、{name}さん</h3>
        <div>部署: {department}</div>
        <div>本日の利用状況: 1/3回</div>
        <a class="btn" href="/application">利用申請</a>
        <a class="btn" href="#">利用履歴</a>
        <a class="btn" href="#">プロフィール編集</a>
        <h4>おすすめ交流</h4>
        <ul>
          <li>山田花子 (技術部)</li>
          <li>鈴木一郎 (企画部)</li>
          <li>佐藤美咲 (総務部)</li>
        </ul>
        <h4>予約状況</h4>
        <ul>
          <li>15:30 / 2F自販機</li>
        </ul>
        <a class="btn" href="#">予約枠管理</a>
      </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)