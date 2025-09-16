import React, { useEffect, useState } from "react";
import { getReservations, createReservation, cancelReservation } from "../services/api";

const vendingList = ["1F自販機", "2F自販機", "3F自販機"];

const Reservation: React.FC = () => {
  const [reservations, setReservations] = useState<any[]>([]);
  const [time, setTime] = useState("");
  const [place, setPlace] = useState(vendingList[0]);
  const [reminder, setReminder] = useState(true);

  useEffect(() => {
    getReservations().then(setReservations);
  }, []);

  const handleReserve = async () => {
    await createReservation({ reserved_time: time, vending_place: place, reminder_sent: reminder });
    getReservations().then(setReservations);
  };

  const handleCancel = async (id: string) => {
    await cancelReservation(id);
    getReservations().then(setReservations);
  };

  return (
    <div>
      <h3>予約枠管理</h3>
      <label>利用可能時間帯: 8:45～17:30</label>
      <input type="time" min="08:45" max="17:30" value={time} onChange={e => setTime(e.target.value)} />
      <select value={place} onChange={e => setPlace(e.target.value)}>
        {vendingList.map(v => <option key={v}>{v}</option>)}
      </select>
      <label>
        リマインダー設定
        <input type="checkbox" checked={reminder} onChange={e => setReminder(e.target.checked)} />
      </label>
      <button onClick={handleReserve}>予約する</button>
      <ul>
        {reservations.map(r =>
          <li key={r.id}>
            {r.reserved_time} {r.vending_place}
            <button onClick={() => handleCancel(r.id)}>キャンセル</button>
          </li>
        )}
      </ul>
    </div>
  );
};
export default Reservation;