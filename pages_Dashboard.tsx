import React, { useEffect, useState } from "react";
import { getMyProfile, getHistory, getUnmatchedUsers, getReservations } from "../services/api";
import { Link } from "react-router-dom";

const Dashboard: React.FC = () => {
  const [profile, setProfile] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [unmatched, setUnmatched] = useState<any[]>([]);
  const [reservations, setReservations] = useState<any[]>([]);

  useEffect(() => {
    getMyProfile().then(setProfile);
    getHistory().then(setHistory);
    getUnmatchedUsers().then(setUnmatched);
    getReservations().then(setReservations);
  }, []);

  const usedCount = history.filter(h => h.status === "matched").length;

  return (
    <div>
      <h3>こんにちは、{profile?.name}さん</h3>
      <div>部署: {profile?.department}</div>
      <div>本日の利用状況: {usedCount}/3回</div>
      <Link to="/application"><button>利用申請</button></Link>
      <Link to="/history"><button>利用履歴</button></Link>
      <Link to="/profile"><button>プロフィール編集</button></Link>
      <h4>おすすめ交流</h4>
      <ul>
        {unmatched.slice(0,3).map(u => <li key={u.id}>{u.name} ({u.department})</li>)}
      </ul>
      <h4>予約状況</h4>
      <ul>
        {reservations.map(r => <li key={r.id}>{r.reserved_time} / {r.vending_place}</li>)}
      </ul>
      <Link to="/reservation"><button>予約枠管理</button></Link>
    </div>
  );
};
export default Dashboard;