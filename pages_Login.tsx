import React, { useState } from "react";
import { login } from "../services/api";

const Login: React.FC<{ onLogin: () => void }> = ({ onLogin }) => {
  const [employeeId, setEmployeeId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const ok = await login(employeeId, password);
    if (ok) onLogin();
    else setError("ログイン失敗");
  };

  return (
    <form onSubmit={handleSubmit}>
      <h2>おごり自販機アプリ</h2>
      <input placeholder="社員ID" value={employeeId} onChange={e => setEmployeeId(e.target.value)} />
      <input type="password" placeholder="パスワード" value={password} onChange={e => setPassword(e.target.value)} />
      <button type="submit">ログイン</button>
      {error && <div style={{color:"red"}}>{error}</div>}
      <a href="#">パスワードを忘れた場合</a>
    </form>
  );
};
export default Login;