# task.md — แผนงาน NBA Predict

> เป้าหมาย: ระบบที่ดึงข้อมูล NBA ทุกวัน → ทำนายผลรายเกม → จำลองฤดูกาลด้วย Monte Carlo → ให้ % โอกาสได้แชมป์ของแต่ละทีมผ่าน API

## วิธีใช้ไฟล์นี้
- ทำทีละ step ตามลำดับ เสร็จแล้วติ๊ก `[x]` และ commit
- **เขียนโค้ดเองก่อน** ติดตรงไหนค่อยถาม และให้ AI อธิบายหรือรีวิว ไม่ใช่เขียนแทน
- จบแต่ละ step ให้จดลง `NOTES.md` ว่าทำอะไร, เจอปัญหาอะไร, แก้ยังไง
- ตอบ **เช็คตัวเอง** ได้ก่อนค่อยไป step ถัดไป
- ทำให้รันได้ครบทั้งเส้นทางแบบง่ายๆ ก่อน แล้วค่อยกลับมาทำให้ดีขึ้น

---

## Phase 0 — Setup (ครึ่งวัน)

### Step 0.1 ติดตั้ง environment
- [ ] สร้าง virtual env: `python -m venv .venv && source .venv/bin/activate`
- [ ] `pip install -r requirements.txt && pip install -e .`
- [ ] `cp .env.example .env`
- [ ] `docker compose up -d` แล้วเช็คว่า Postgres รันอยู่ (`docker compose ps`)

**เสร็จเมื่อ:** `python -c "import nba_predict"` ไม่ error และต่อ Postgres ได้

**เช็คตัวเอง:** ทำไมต้องใช้ `.env` แทนการเขียนรหัสผ่านลงในโค้ด? `pip install -e .` ต่างจาก `pip install .` ยังไง?

---

## Phase 1 — Data pipeline (สัปดาห์ 1)

### Step 1.1 สำรวจข้อมูล
**ไฟล์:** `notebooks/01_explore_nba_api.ipynb` (สร้างเอง)
- [x] ใช้ `nba_api` (`leaguegamefinder.LeagueGameFinder`) ดึงผลเกมของฤดูกาลเดียว
- [x] ดูว่าแต่ละแถวคืออะไร: 1 เกมมีกี่แถว? คอลัมน์ไหนบอกทีมเหย้า/ทีมเยือน (ดูที่ `MATCHUP`: `vs.` = เหย้า, `@` = เยือน)
- [x] ดูว่ามีเกม preseason หรือ playoffs ปนมาไหม จะกรองยังไง (ดูที่ `SEASON_ID` / `GAME_ID`)

**เช็คตัวเอง:** 1 เกมใน dataframe มีกี่แถว? จะรวมเป็น 1 แถวต่อเกม (home vs away) ยังไง?

### Step 1.2 ออกแบบ schema
**ไฟล์:** `sql/schema.sql`
- [x] ตาราง `teams` (team_id, ชื่อย่อ, ชื่อเต็ม, conference)
- [x] ตาราง `games` (game_id, season, game_date, home_team_id, away_team_id, home_pts, away_pts, season_type)
- [x] ตาราง `team_game_stats` (game_id, team_id, สถิติดิบ เช่น FGM, FGA, OREB, DREB, AST, TOV) — PK เป็น `(game_id, team_id)` เก็บแค่ค่าดิบ ไม่เก็บ % (คำนวณทีหลังจาก `sum(fgm) / sum(fga)`)
- [x] ใส่ primary key / foreign key ให้ถูก
- [x] รัน schema: `docker compose exec -T db psql -U nba -d nba < sql/schema.sql`

**เช็คตัวเอง:** ทำไม `team_game_stats` ต้องใช้ PK สองคอลัมน์? ถ้าไม่มี foreign key จะเกิดปัญหาอะไรได้?

### Step 1.3 เชื่อม database
**ไฟล์:** `src/nba_predict/db.py`
- [x] เขียน `get_engine()` ด้วย SQLAlchemy โดยอ่าน URL จาก `config.py`
- [x] ลอง `SELECT 1` ให้ผ่าน

### Step 1.4 ดึงข้อมูลย้อนหลัง
**ไฟล์:** `src/nba_predict/ingest/fetch_history.py`
- [x] `fetch_season(season)` → dataframe ดิบ
- [x] `to_games_table(df)` → 1 แถวต่อเกม
- [x] `save_games(df)` → บันทึกลง DB ด้วย `INSERT ... ON CONFLICT (game_id) DO NOTHING`
- [x] วนดึงย้อนหลังประมาณ 10 ฤดูกาล ใส่ `time.sleep()` ระหว่าง request และ retry เมื่อ timeout
- [x] ใช้ `logging` แทน `print`
- [x] รัน: `python -m nba_predict.ingest.fetch_history`

**เสร็จเมื่อ:** มีเกมใน DB หลายหมื่นแถว และรันซ้ำแล้วจำนวนแถวไม่เพิ่ม

**เช็คตัวเอง:** idempotent คืออะไร และทำไมสำคัญกับ pipeline? ถ้า API ล่มตอนดึงฤดูกาลที่ 6 จะต้องเริ่มใหม่ทั้งหมดไหม?

### Step 1.5 อัปเดตรายวัน
**ไฟล์:** `src/nba_predict/ingest/daily_update.py`
- [x] หาวันที่ล่าสุดที่มีใน DB แล้วดึงเฉพาะเกมหลังจากนั้น
- [x] ใช้ฟังก์ชันจาก step 1.4 ซ้ำ ไม่ต้องเขียนใหม่

**เช็คตัวเอง:** ถ้าไม่ได้รันมา 5 วัน สคริปต์นี้ยังได้ข้อมูลครบไหม?

---

## Phase 2 — Baseline + Model (สัปดาห์ 2)

### Step 2.1 Baseline ง่ายที่สุด
**ไฟล์:** `src/nba_predict/models/baselines.py`
- [x] `home_always_wins()` ทายว่าทีมเหย้าชนะทุกเกม แล้ววัด accuracy บนฤดูกาลล่าสุด

### Step 2.2 Elo rating (เขียนเองตั้งแต่ศูนย์)
**ไฟล์:** `src/nba_predict/features/elo.py`, `tests/test_elo.py`
- [x] `expected_score(rating_a, rating_b)` = 1 / (1 + 10^((rb − ra)/400))
- [x] `update(...)` ปรับ rating หลังจบเกม (ลองค่า K = 20 และใส่ home advantage ประมาณ 100 แต้ม) → ใช้ 40 ตามข้อมูลจริง ดูใน NOTES
- [x] ข้ามฤดูกาลให้ดึง rating เข้าหาค่าเฉลี่ย (เช่นเก็บไว้ 75% ของ rating เดิม แล้วอีก 25% ดึงเข้าหา 1500)
- [x] เขียน test: ทีมที่ rating สูงกว่าต้องมีโอกาสชนะ > 0.5 และ rating รวมสองทีมต้องคงที่หลังอัปเดต
- [x] รัน `pytest`

**เช็คตัวเอง:** K สูงหรือต่ำมีผลยังไง? ทำไม rating รวมของสองทีมถึงคงที่?

### Step 2.3 สร้าง features (ระวัง leakage!)
**ไฟล์:** `src/nba_predict/features/build_features.py`
- [ ] Elo ของทั้งสองทีม **ก่อน** เกมเริ่ม
- [ ] ฟอร์ม 10 เกมล่าสุด (point differential เฉลี่ย) โดยใช้ `.shift(1)` ก่อน `.rolling()`
- [ ] จำนวนวันพัก และ back-to-back
- [ ] ทำ feature เป็นส่วนต่าง (ทีมเหย้า − ทีมเยือน)
- [ ] target: `home_win` (1/0)

**เช็คตัวเอง:** ถ้าลืม `.shift(1)` จะเกิดอะไรขึ้น? model จะดูเก่งขึ้นหรือแย่ลง และทำไมถึงอันตราย?

### Step 2.4 Train + Evaluate
**ไฟล์:** `src/nba_predict/models/train.py`, `src/nba_predict/models/evaluate.py`
- [ ] แบ่งตามเวลา: train ฤดูกาลเก่า แล้ว test ฤดูกาลล่าสุด (**ห้าม** random split)
- [ ] Logistic Regression (เชื่อมกับที่เรียนจาก Andrew Ng) และอย่าลืม scale features
- [ ] วัดผลด้วย log loss, Brier score, accuracy
- [ ] เทียบกับ home baseline และ Elo อย่างเดียว ใส่เป็นตารางใน `NOTES.md`
- [ ] ทำกราฟ calibration (`sklearn.calibration.calibration_curve`)
- [ ] (ถ้ามีเวลา) ลอง gradient boosting เทียบ
- [ ] บันทึก model ด้วย `joblib` ไว้ที่ `models_store/`

**เสร็จเมื่อ:** มีตารางเทียบ 3 แบบ และรู้ว่า model ชนะ Elo หรือไม่ ชนะเท่าไหร่

**เช็คตัวเอง:** ทำไม log loss ถึงสำคัญกว่า accuracy ในโจทย์ที่ต้องเอาความน่าจะเป็นไปจำลองต่อ? กราฟ calibration บอกอะไร?

---

## Phase 3 — Simulation + API (สัปดาห์ 3)

### Step 3.1 ตารางแข่งที่เหลือ
**ไฟล์:** `src/nba_predict/ingest/fetch_history.py` (เพิ่มฟังก์ชัน) หรือไฟล์ใหม่
- [ ] ดึงตารางเกมที่ยังไม่แข่งของฤดูกาลปัจจุบัน แล้วบันทึกลง DB (ตาราง `schedule`)

### Step 3.2 Monte Carlo
**ไฟล์:** `src/nba_predict/simulation/season_sim.py`
- [ ] `simulate_regular_season()` สุ่มผลเกมที่เหลือจากความน่าจะเป็นของ model (`np.random.rand() < p`)
- [ ] จัดอันดับในแต่ละ conference (เริ่มแบบง่าย: เรียงตามจำนวนชนะ ยังไม่ต้องทำ tiebreaker ครบ)
- [ ] `simulate_play_in()` อันดับ 7–10
- [ ] `simulate_series()` best-of-7 (ใครชนะ 4 เกมก่อน)
- [ ] `simulate_playoffs()` → แชมป์
- [ ] วน 10,000 รอบ แล้วนับ % แชมป์, % เข้าเพลย์ออฟ, % เข้ารอบชิง
- [ ] บันทึกผลลงตาราง `odds_history` (date, team_id, p_playoffs, p_finals, p_champion)

**เช็คตัวเอง:** ทำไมต้องจำลองหลายพันรอบ? ลอง 100 รอบเทียบกับ 10,000 รอบ ผลต่างกันแค่ไหน? การจำลองยังขาดอะไรที่โลกจริงมี (เช่นผู้เล่นเจ็บ)?

### Step 3.3 FastAPI
**ไฟล์:** `src/nba_predict/api/main.py`
- [ ] `GET /health`
- [ ] `GET /championship-odds` คืน % ล่าสุดของทุกทีม
- [ ] `GET /predict?home=BOS&away=LAL` คืนความน่าจะเป็นที่ทีมเหย้าชนะ
- [ ] `GET /teams/{abbr}/history` คืน % แชมป์ย้อนหลังตามวันที่
- [ ] ใช้ Pydantic model กำหนด response
- [ ] รัน: `uvicorn nba_predict.api.main:app --reload` แล้วเปิด `/docs`

### Step 3.4 Tests
- [ ] test `simulate_series` (ผลต้องจบที่ 4 ชนะเสมอ)
- [ ] test API ด้วย `fastapi.testclient.TestClient`

**เช็คตัวเอง:** ทำไม endpoint `/championship-odds` ควรอ่านผลจาก DB แทนการจำลองใหม่ทุกครั้งที่มีคนเรียก?

---

## Phase 4 — Deploy + นำเสนอ (สัปดาห์ 4)

### Step 4.1 รวม pipeline
**ไฟล์:** `src/nba_predict/pipeline.py` (สร้างเอง)
- [ ] รันตามลำดับ: daily_update → build features → predict → simulate → save odds

### Step 4.2 Docker
- [ ] เขียน `Dockerfile` สำหรับ API
- [ ] เพิ่ม service `api` ใน `docker-compose.yml` แล้ว `docker compose up` ต้องได้ทั้ง DB และ API

### Step 4.3 ตั้งเวลารันอัตโนมัติ
- [ ] `.github/workflows/daily.yml` ใช้ `schedule: cron` รัน pipeline วันละครั้ง
- [ ] เก็บ `DATABASE_URL` ไว้ใน GitHub Secrets

### Step 4.4 Deploy
- [ ] เลือก cloud ที่มี free tier สำหรับ Postgres และ API แล้ว deploy
- [ ] ทดสอบ URL จริงจากเครื่องอื่น

### Step 4.5 หน้าแสดงผล (ถ้ามีเวลา)
- [ ] Streamlit หรือหน้า HTML ง่ายๆ: ตาราง % แชมป์ + กราฟเส้นตามเวลา

### Step 4.6 README + Portfolio
- [ ] Architecture diagram
- [ ] ตารางผลเทียบกับ baseline + กราฟ calibration
- [ ] การตัดสินใจสำคัญและเหตุผล, ปัญหาที่เจอ (ดึงจาก `NOTES.md`)
- [ ] ลิงก์ demo
- [ ] ปักหมุด repo บน GitHub profile

---

## ถ้าเวลาไม่พอ ตัดตามลำดับนี้
1. Step 4.5 หน้าแสดงผล
2. Gradient boosting ใน step 2.4
3. Endpoint `/teams/{abbr}/history`

**ห้ามตัด:** pipeline (Phase 1), Elo baseline, การวัดผลแบบไม่มี leakage, README
