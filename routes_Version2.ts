import express from 'express';
import { getUserById, createApplication, createMatch, createReservation, createTopic } from './prisma-models';
const router = express.Router();

// ユーザー情報取得
router.get('/api/profile/:id', async (req, res) => {
  const user = await getUserById(req.params.id);
  res.json(user);
});

// 利用申請
router.post('/api/applications', async (req, res) => {
  const app = await createApplication(req.body);
  res.json(app);
});

// マッチ生成
router.post('/api/matches', async (req, res) => {
  const match = await createMatch(req.body);
  res.json(match);
});

// 予約登録
router.post('/api/reservations', async (req, res) => {
  const reservation = await createReservation(req.body);
  res.json(reservation);
});

// 会話話題
router.post('/api/topics', async (req, res) => {
  const topic = await createTopic(req.body);
  res.json(topic);
});

export default router;