import random

# 社員プロフィールデータ例
profile = {
    "name": "田中太郎",
    "department": "営業部",
    "hobbies": "野球、映画鑑賞",
    "favorite_drink": "コーヒー",
    "self_introduction": "新しい人と交流するのが好きです！"
}

# 汎用話題テンプレート
GENERAL_TOPICS = [
    "最近のおすすめランチは何ですか？",
    "好きな音楽ジャンルは？",
    "休日は何をして過ごしていますか？",
    "最近読んだ本や観た映画は？",
    "今年挑戦してみたいことはありますか？"
]

# プロフィールを元に個別話題生成
def generate_profile_topics(profile):
    topics = []
    if profile.get("hobbies"):
        topics.append(f"趣味の{profile['hobbies']}について教えてください！")
    if profile.get("favorite_drink"):
        topics.append(f"好きな飲み物は{profile['favorite_drink']}とのことですが、どんな時に飲みますか？")
    if profile.get("department"):
        topics.append(f"{profile['department']}のお仕事についてお聞きしたいです。")
    return topics

# 会話トピック自動生成関数
def suggest_conversation_topics(profile, n=5):
    topics = generate_profile_topics(profile)
    # 汎用話題からランダムに追加
    topics += random.sample(GENERAL_TOPICS, k=min(n - len(topics), len(GENERAL_TOPICS)))
    return topics[:n]

# 実行例
if __name__ == "__main__":
    topic_list = suggest_conversation_topics(profile, n=5)
    print("会話トピック提案:")
    for i, topic in enumerate(topic_list, 1):
        print(f"{i}. {topic}")