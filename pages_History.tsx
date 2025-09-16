import React, { useEffect, useState } from "react";
import { getHistory, getUnmatchedUsers } from "../services/api";

const History: React.FC = () => {
  const [history, setHistory] = useState<any[]>([]);
  const [unmatched, setUnmatched] = useState<any[]>([]);

  useEffect(() => {
    getHistory().then(setHistory);
    getUnmatchedUsers().then(setUnmatched);
  }, []);

  return (
    <div>
      <h3>利用履歴一覧</h3>
      <ul>
        {history.map(h =>
          <li key={h.id}>
            {h.created_at} {h.pairName} ({h.pairDepartment}) {h.count}回目
            {h.error && <span style={{color:"red"}}>規則違反</span>}
          </li>
        )}
      </ul>
      <h4>未交流者リスト</h4>
      <ul>
        {unmatched.map(u => <li key={u.id}>{u.name} ({u.department})</li>)}
      </ul>
      <button>未交流者とマッチ申請</button>
    </div>
  );
};
export default History;