import React, { useEffect, useState } from "react";
import { getLatestMatch, sendMatchMessage, suggestTopics, getProfileById } from "../services/api";

const MatchResult: React.FC = () => {
  const [match, setMatch] = useState<any>(null);
  const [message, setMessage] = useState("よろしくお願いします！");
  const [topics, setTopics] = useState<string[]>([]);
  const [profile, setProfile] = useState<any>(null);

  useEffect(() => {
    getLatestMatch().then(m => {
      setMatch(m);
      if (m) {
        getProfileById(m.user_id_2).then(setProfile);
        suggestTopics(m.id).then(setTopics);
      }
    });
  }, []);

  const handleSend = async () => {
    await sendMatchMessage(match.id, message);
    alert("送信しました");
  };

  if (!match) return <div>まだマッチングはありません</div>;

  return (
    <div>
      <h3>マッチング成立！</h3>
      <div>ペア相手: {profile?.name}（{profile?.department}）</div>
      <div>待ち合わせ: {match.vending_place} / {match.match_time}</div>
      <div>
        <label>一言メッセージ送信</label>
        <input value={message} onChange={e=>setMessage(e.target.value)} />
        <button onClick={handleSend}>送信</button>
      </div>
      <h4>相手の自己紹介カード</h4>
      <div>趣味: {profile?.hobbies}</div>
      <div>好きな飲み物: {profile?.favorite_drink}</div>
      <div>自己PR: {profile?.self_introduction}</div>
      <h4>AI話題提案</h4>
      <ul>
        {topics.map((t,i) => <li key={i}>{t}</li>)}
      </ul>
    </div>
  );
};
export default MatchResult;