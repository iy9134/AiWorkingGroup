import { PrismaClient } from '@prisma/client';
const prisma = new PrismaClient();

// ユーザー取得
export async function getUserById(id: string) {
  return prisma.users.findUnique({ where: { id } });
}

// 利用申請登録
export async function createApplication(data: {
  user_id: string, request_time: Date, vending_place: string, reason?: string, status: string
}) {
  return prisma.applications.create({ data });
}

// マッチ生成
export async function createMatch(data: {
  user_id_1: string, user_id_2: string, application_id_1: string, application_id_2: string,
  vending_place: string, match_time: Date, message_1?: string, message_2?: string
}) {
  return prisma.matches.create({ data });
}

// 予約登録
export async function createReservation(data: {
  user_id: string, reserved_time: Date, vending_place: string, status: string
}) {
  return prisma.reservations.create({ data });
}

// 会話話題登録
export async function createTopic(data: { match_id: string, topic_text: string }) {
  return prisma.topics.create({ data });
}