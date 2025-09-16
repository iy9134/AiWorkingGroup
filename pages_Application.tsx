import React, { useState } from "react";
import { createApplication } from "../services/api";
import { useNavigate } from "react-router-dom";

const vendingList = ["1F自販機", "2F自販機", "3F自販機"];

const Application: React.FC = () => {
  const [time, setTime] = useState("");
  const [place, setPlace] = useState(vendingList[0]);
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const ok = await createApplication({ request_time: time, vending_place: place, reason });
    if (ok) navigate("/match");
    else setError("申請失敗または利用回数制限");
  };

  return (
    <form onSubmit={handleSubmit}>
      <h3>利用申請</h3>
      <label>希望時間帯</label>
      <input type="time" min="08:45" max="17:30" value={time} onChange={e => setTime(e.target.value)} />
      <label>待ち合わせ場所</label>
      <select value={place} onChange={e => setPlace(e.target.value)}>
        {vendingList.map(v => <option key={v}>{v}</option>)}
      </select>
      <label>申請理由</label>
      <input value={reason} onChange={e => setReason(e.target.value)} />
      <button type="submit">申請する</button>
      {error && <div style={{color:"red"}}>{error}</div>}
    </form>
  );
};
export default Application;