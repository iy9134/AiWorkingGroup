import React, { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Application from "./pages/Application";
import MatchResult from "./pages/MatchResult";
import History from "./pages/History";
import ProfileEdit from "./pages/ProfileEdit";
import Reservation from "./pages/Reservation";
import { getMyProfile } from "./services/api";

// Appコンポーネント本体
const App: React.FC = () => {
  const [authed, setAuthed] = useState<boolean>(false);

  useEffect(() => {
    // 認証状態チェック
    // getMyProfile()が失敗した場合も安全にfalseへ
    getMyProfile()
      .then((profile) => setAuthed(Boolean(profile)))
      .catch(() => setAuthed(false));
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        {/* ログインページ。ログイン成功時に認証状態更新 */}
        <Route path="/login" element={<Login onLogin={() => setAuthed(true)} />} />
        {/* 以下、認証済みなら各ページ、未認証ならログイン画面へリダイレクト */}
        <Route path="/" element={authed ? <Dashboard /> : <Navigate to="/login" replace />} />
        <Route path="/application" element={authed ? <Application /> : <Navigate to="/login" replace />} />
        <Route path="/match" element={authed ? <MatchResult /> : <Navigate to="/login" replace />} />
        <Route path="/history" element={authed ? <History /> : <Navigate to="/login" replace />} />
        <Route path="/profile" element={authed ? <ProfileEdit /> : <Navigate to="/login" replace />} />
        <Route path="/reservation" element={authed ? <Reservation /> : <Navigate to="/login" replace />} />
        {/* 存在しないパスはログインへ */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
};

export default App;