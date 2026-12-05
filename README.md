# 💪 Health.io: your AI health companion

**Snap your plate. Scan your skin. Get a plan that knows you.**

Health.io is an AI-powered wellness app that puts a calorie tracker, a skin checker, a meal planner and a workout coach in one place. Each piece shares one profile, so the advice you get fits *your* goal, body and history, not a generic chart.

> Built for the **Claude Builder Club** submission. The AI layer runs on **Claude** (`claude-opus-5-5`) with vision, and can fall back to Gemini.

### 🔗 Try it live

**https://healthio-ai.streamlit.app**

| Demo login | |
|---|---|
| Username | `test1234` |
| Password | `itstest1234` |

The first load can take about 30 seconds if the app has been asleep. You can also create your own account under **Sign Up**.

---

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 🍎 | **AI Food Scanner** | Upload or take a photo of a meal. Claude identifies the items, estimates the portion, calories, protein, carbs and fat, and gives advice for your goal. The result is logged to today's nutrition automatically. |
| 🧴 | **AI Skin Scan** | A selfie-based *cosmetic* check for everyday concerns: acne, oiliness, dryness, dark circles, pigmentation and redness. You get a severity per concern, an AM/PM routine, home remedies, lifestyle tips, and a clear "see a dermatologist if…" section. |
| 💬 | **Health Assistant chat** | A personal chat that reads your profile and recent activity, so its answers are personalised. Chats are saved per user and can be exported. |
| 🍽️ | **Meal Planner** | Indian meal plans by goal, diet type, budget and meals per day, plus a follow-up chat to tweak the plan. |
| 🏋️ | **Workout Planner** | AI-generated workouts for your level, location and time, with a built-in exercise/rest timer and a video demo link for each exercise. |
| 📊 | **Workout Analytics** | Streaks (consecutive days), totals, calories burned and trends. |
| 🏠 | **Dashboard** | Today's calories and protein against your targets, a health score, and recent activity. |
| 💪 | **BMI** · 📜 **History** · 👤 **Profile** | A BMI calculator, a unified scan history, and the profile that personalises everything else. |

Every user has their own login and their own data. No one sees anyone else's scans, chats or workouts.

---

## 🧠 How Claude is used

All AI calls go through one module, [`ai/llm.py`](ai/llm.py):

- **Vision.** Food and face photos are resized and sent to Claude as base64 images, alongside a structured prompt.
- **Structured output.** The food scanner asks for strict JSON (food, portion, macros, confidence, advice). The app parses it robustly and writes the values straight into the nutrition tracker.
- **One safety-first system prompt.** Claude acts as a wellness assistant, never diagnoses, and points users to a professional for anything persistent or painful. Refusals and API errors are caught and shown as readable messages instead of crashing the page.
- **Swappable providers.** If `ANTHROPIC_API_KEY` is set, Claude is used. Otherwise the app falls back to `GEMINI_API_KEY`, so no page code changes either way.

```
Streamlit UI (views/*)  ──►  ai/  (prompts, meal_ai, workout_ai, chatbot)
                                   │
                                   ▼
                              ai/llm.py ──► Claude (claude-opus-5-5) │ Gemini fallback
                                   │
utils/*  ◄── per-user JSON store: data/users/<username>/…
```

---

## 🚀 Run it locally

```bash
git clone https://github.com/25f3004292/healthio.git
cd healthio
pip install -r requirements.txt
cp .env.example .env          # then put your ANTHROPIC_API_KEY in .env
streamlit run main.py
```

Open http://localhost:8501, create an account, fill in your **Profile**, and then try the Food Scanner.

## ☁️ Deploy (free, about 2 minutes)

1. Go to [share.streamlit.io](https://share.streamlit.io), click **New app**, and pick this repo with `main.py` as the entry file.
2. Under **Advanced settings → Secrets**, add:
   ```toml
   ANTHROPIC_API_KEY = "sk-ant-..."
   HEALTHIO_COOKIE_KEY = "any-long-random-string"
   DEMO_USERNAME = "test1234"      # optional: demo account recreated on every restart
   DEMO_PASSWORD = "itstest1234"
   ```
3. Deploy. The link works on phones too, and the scanners can use the phone camera directly.

---

## 🗂️ Project structure

```
main.py              Login gate + grouped sidebar navigation
auth.py              Sign-up / login (hashed passwords, streamlit-authenticator)
ai/llm.py            Provider layer: Claude / Gemini, vision, JSON extraction
ai/prompts.py        Personalised chat prompt
ai/meal_ai.py        Meal plan generation
ai/workout_ai.py     Workout generation + timing
ai/context.py        Per-user profile & history
utils/               Per-user storage: nutrition, workouts, streaks, scans, chat
views/               AI Assistant, Dashboard, BMI, Food Scanner, Skin Scan, Meal Planner,
                     Workout Planner, Analytics, History, Profile
```

## 🔒 Privacy & safety

- Passwords are stored only as bcrypt hashes. API keys come from `.env` or Streamlit secrets and are never committed.
- Photos are sent to the AI provider for analysis and are not saved by Health.io. Only the text result is kept in your history.
- **Health.io is not a medical device.** The skin scan is a cosmetic, general-wellness check, and calorie values are AI estimates from a photo. For medical concerns, see a qualified professional.

## 🛣️ Roadmap

- Barcode scanning for packaged food
- Weekly progress photos for skin, compared over time
- Wearable sync (steps, sleep) to inform recovery-aware workouts
- A database backend (SQLite / Postgres) in place of the JSON files, for multi-instance deploys
