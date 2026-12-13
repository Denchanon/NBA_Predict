# Learning log

จดทุกครั้งที่ทำงาน: วันนี้ทำอะไร, เจอปัญหาอะไร, แก้ยังไง, ได้เรียนรู้อะไร
ไฟล์นี้จะเป็นวัตถุดิบตอนเขียน README และตอนเตรียมสัมภาษณ์

---

## YYYY-MM-DD — Step x.x
- **ทำ:**
- **ปัญหา:**
- **แก้โดย:**
- **ได้เรียนรู้:**

---

## 2026-12-14 — Step 1.1–1.3
- **ทำ:**
  - Step 1.1: notebook `01_explore_nba_api.ipynb` สำรวจฤดูกาล 2024-25 จาก `LeagueGameFinder`
    - 2,802 แถว = 1,401 เกม ทุกเกมมี 2 แถว (แถวละทีม)
    - หลักแรกของ `SEASON_ID` บอกประเภทเกม: 1 preseason, 2 regular, 3 All-Star, 4 playoffs, 5 play-in, 6 NBA Cup final
    - รวมเป็น 1 แถวต่อเกมได้ 1,320 เกม (regular 1,230 = 30 × 82 ÷ 2 พอดี)
    - ทีมเหย้าชนะ 54.4% ใน regular season → baseline ของ Step 2.1
  - Step 1.2: เติม schema ให้ครบ แล้วรันลง DB
    - `games`: เพิ่ม `season_type` (เก็บแค่ Regular Season / Play-In / Playoffs) และ `is_neutral`
    - `team_game_stats`: PK `(game_id, team_id)` เก็บแค่ค่าดิบ ไม่เก็บ %
    - ทดสอบ constraint: FK, PK ซ้ำ, CHECK ปฏิเสธข้อมูลผิดได้ครบ
  - Step 1.3: `get_engine()` ใน `db.py` + `python -m nba_predict.db` เช็ค `SELECT 1`
- **ปัญหา:**
  - หาทีมเหย้าด้วย `"vs." in MATCHUP` แล้ว merge พัง (`MergeError: Merge keys are not unique`)
  - เพราะมี 9 เกมที่ทั้งสองแถวเป็น `"@"` เช่น `IND @ SAS` ทั้งแถว SAS และแถว IND → เกมสนามกลาง (ปารีส, เม็กซิโกซิตี้, NBA Cup ที่ลาสเวกัส) และ preseason บางเกม
- **แก้โดย:**
  - อ่านทีมเหย้าจากตัวข้อความ: `"A @ B"` → B เหย้า, `"A vs. B"` → A เหย้า แล้วเทียบกับ `TEAM_ABBREVIATION` ของแถว
  - เพิ่ม `is_neutral` ใน `games` ไว้บอกว่าเกมไหนไม่มีความได้เปรียบเจ้าบ้านจริง (ให้ Elo ไม่บวกแต้มเจ้าบ้าน)
- **ได้เรียนรู้:**
  - อย่าเชื่อกฎที่ดูง่ายจนกว่าจะเช็คกับข้อมูลทั้งหมด: ใส่ `validate="one_to_one"` ใน `merge` ทำให้เจอปัญหาทันที แทนที่จะได้ข้อมูลผิดเงียบๆ
  - เก็บค่าดิบดีกว่าเก็บ %: FG% ของหลายเกมคือ `sum(fgm) / sum(fga)` ไม่ใช่ค่าเฉลี่ยของ % แต่ละเกม
  - `game_id` ต้องเป็น `VARCHAR` เพราะขึ้นต้นด้วย `00` ถ้าเก็บเป็นตัวเลข 0 นำหน้าจะหาย
  - engine ของ SQLAlchemy มี connection pool อยู่ข้างใน ควรสร้างครั้งเดียวแล้วใช้ซ้ำ (`lru_cache`)
  - NBA Cup final ไม่นับในสถิติชนะ-แพ้ แต่รอบก่อนหน้าของ NBA Cup นับเป็น regular season ปกติ
- **ค้างไว้ / ครั้งหน้า:**
  - ตอบเช็คตัวเองของ Step 1.2 (ทำไม PK สองคอลัมน์, ไม่มี FK แล้วจะเกิดอะไร)
  - ใส่ข้อมูลตาราง `teams` (30 ทีม + conference ซึ่ง `nba_api` ไม่มีให้) ก่อนเริ่ม Step 1.4
  - Step 1.4: `fetch_season()`, `to_games_table()`, `save_games()` ใน `fetch_history.py`

---

## ผลการทดลอง (Phase 2)

| Model | Log loss | Brier | Accuracy |
|---|---|---|---|
| Home always wins | | | |
| Elo | | | |
| Logistic Regression | | | |
