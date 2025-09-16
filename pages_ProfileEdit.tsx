import React, { useEffect, useState } from "react";
import { getMyProfile, updateProfile } from "../services/api";
import { useNavigate } from "react-router-dom";

const ProfileEdit: React.FC = () => {
  const [profile, setProfile] = useState<any>({});
  const navigate = useNavigate();

  useEffect(() => {
    getMyProfile().then(setProfile);
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setProfile({ ...profile, [e.target.name]: e.target.value });
  };

  const handleSave = async () => {
    await updateProfile(profile);
    navigate("/");
  };

  return (
    <div>
      <h3>プロフィール編集</h3>
      <label>氏名</label>
      <input name="name" value={profile.name || ""} onChange={handleChange} />
      <label>部署</label>
      <input name="department" value={profile.department || ""} onChange={handleChange} />
      <label>趣味</label>
      <input name="hobbies" value={profile.hobbies || ""} onChange={handleChange} />
      <label>好きな飲み物</label>
      <input name="favorite_drink" value={profile.favorite_drink || ""} onChange={handleChange} />
      <label>自己PR</label>
      <textarea name="self_introduction" value={profile.self_introduction || ""} onChange={handleChange} />
      <button onClick={handleSave}>保存する</button>
    </div>
  );
};
export default ProfileEdit;