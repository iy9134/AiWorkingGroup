// API通信サンプル (axios利用推奨)
import axios from "axios";

// 認証
export async function login(employeeId: string, password: string) {
  try {
    const res = await axios.post("/api/login", { employeeId, password });
    if (res.data.token) {
      axios.defaults.headers.common["Authorization"] = `Bearer ${res.data.token}`;
      return true;
    }
    return false;
  } catch {
    return false;
  }
}

// プロフィール取得・編集
export async function getMyProfile() {
  const res = await axios.get("/api/profile");
  return res.data;
}
export async function getProfileById(id: string) {
  const res = await axios.get(`/api/profile/${id}`);
  return res.data;
}
export async function updateProfile(profile: any) {
  await axios.put("/api/profile", profile);
}

// 履歴・未交流者
export async function getHistory() {
  const res = await axios.get("/api/applications/history");
  return res.data;
}
export async function getUnmatchedUsers() {
  const res = await axios.get("/api/users/unmatched");
  return res.data;
}

// 利用申請
export async function createApplication(data: any) {
  try {
    const res = await axios.post("/api/applications", data);
    return !!res.data;
  } catch {
    return false;
  }
}

// マッチ結果・話題提案
export async function getLatestMatch() {
  const res = await axios.get("/api/matches/today");
  return res.data;
}
export async function sendMatchMessage(matchId: string, message: string) {
  await axios.post("/api/matches/message", { matchId, message });
}
export async function suggestTopics(matchId: string) {
  const res = await axios.get(`/api/topics/suggest?match_id=${matchId}`);
  return res.data.topics || [];
}

// 予約
export async function getReservations() {
  const res = await axios.get("/api/reservations");
  return res.data;
}
export async function createReservation(data: any) {
  await axios.post("/api/reservations", data);
}
export async function cancelReservation(id: string) {
  await axios.put(`/api/reservations/${id}/cancel`);
}