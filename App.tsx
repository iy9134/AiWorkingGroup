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

const App: React.FC = () => {
  const [authed, setAuthed] = useState(false);

  useEffect(() => {
    // 認証状態チェック
    getMyProfile().then((profile) => setAuthed(!!profile));
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login onLogin={() => setAuthed(true)} />} />
        <Route path="/" element={authed ? <Dashboard /> : <Navigate to="/login" />} />
        <Route path="/application" element={authed ? <Application /> : <Navigate to="/login" />} />
        <Route path="/match" element={authed ? <MatchResult /> : <Navigate to="/login" />} />
        <Route path="/history" element={authed ? <History /> : <Navigate to="/login" />} />
        <Route path="/profile" element={authed ? <ProfileEdit /> : <Navigate to="/login" />} />
        <Route path="/reservation" element={authed ? <Reservation /> : <Navigate to="/login" />} />
      </Routes>
    </BrowserRouter>
  );
};
export default App;