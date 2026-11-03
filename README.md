# Pakka Tables

An offline practice app for the arithmetic that bank exams (IBPS, SBI, RRB) lean on:
multiplication tables, squares and square roots, cubes and cube roots, the
percentage–fraction table, and fast adding and subtracting. Drill until the answer comes before the doubt:
**8 × 6 = 48, every time.**

The whole app is one HTML file. It runs in any modern browser and ships to Android as a
small WebView app (about 165 KB) that works fully offline.

Current version: **1.33**

---

## Contents

- [Features](#features)
- [How it is built](#how-it-is-built)
- [Project structure](#project-structure)
- [Code guide](#code-guide)
- [Run the web version](#run-the-web-version)
- [Build the Android app](#build-the-android-app)
- [Promo video](#promo-video)
- [Privacy](#privacy)

---

## Features

### Practice

| Topic | What is covered | Choices before a drill |
|---|---|---|
| **Tables** | 1 to 25, × 1 to × 10 | Single tables or whole rows of five (1–5, 6–10, 11–15, 16–20, 21–25). **Ask me:** Multiply (12 × 9 = ?), Divide (108 ÷ 12 = ? and 108 ÷ 9 = ?) or Both |
| **Squares** | 1² to 60² | **Squares up to** 5, 10, 15 … 60. **Ask me:** square roots, squares or both |
| **Cubes** | 1³ to 20³ | **Cubes up to** 5, 10, 15, 20. **Ask me:** cube roots, cubes or both |
| **Percent** | The table 1/2 to 1/25 | Six conversions between fraction, mixed fraction and decimal, or quick sums (x% of N, "x is 25% less than y") |
| **Add/Sub** | Every fact up to 9 + 9 and 18 − 9, 2-digit and 3-digit sums, and chains of four numbers | **Level:** To 10, To 20, 2-digit, 3-digit, Chains. **Ask me:** Add, Subtract or Both |

- **Questions per round:** 10, 20, 30 or 50, chosen right above the drills.
- **Drills:**
  - **Smart practice** asks the facts you miss more often and brings every mistake back later in the round until you get it right.
  - **60-second sprint** asks as many as you can answer in a minute and keeps your best score per topic.
  - **Look-alike quiz** is multiple choice, with near-miss options such as 46, 48 and 84, 289, 298 and 324, or 85, 75 and 58.
- **Easy facts come up rarely:** the tables of 1 and 10, × 1 or × 10 in any table, and adding or subtracting facts that stay under 10 or are only ± 1.
- **Longer sums are new every time.** About 7 in 10 carry or borrow, some 3-digit ones start from 1000 or cross a 0 (503 − 278), and a chain's running total never drops below zero. A missed sum comes back first with the same numbers, then with new ones.
- **After a mistake** you see the right answer, a short way to work it out (for example "Near 50: 25 − 2 = 23, then 2² = 04 → 2304"), and you retype it to lock it in.
- **Fractions are typed the way they are written.** 4 16/21 is typed 4, 1, 6, /, 2, 1: after the whole number the cursor moves up to the fraction by itself. Fraction answers in the 5% steps drill must be in lowest terms.

### Learn

- **Tables:** every table from 1 to 25, with a memory hook for each one.
- **Squares and cubes:** the full lists (1–60 and 1–20), with the shortcuts used in the hints: numbers ending in 5, squares near 50, and how a cube's last digit gives away its root.
- **Percentage table**, in three views:
  - **Families:** halves, thirds, fifths, sevenths, ninths, elevenths, and the four to learn by heart, each with its rule.
  - **In order:** 1/2 to 1/25 straight through.
  - **5% steps:** 5% = 1/20 up to 100% = 1, the values "x% of N" sums use most.
- **Add & subtract**, in two views:
  - **Methods:** make 10, back to 10, in parts, round and fix, count up, from 100 or 1000, and a running total for chains. Each one has worked examples and its own drill.
  - **Facts to learn:** the 20 adding and 36 subtracting facts that cross 10, where most of the time goes.
- **Hide answers** turns any list into a self-test: say the answer, then tap to check.
- **Every Drill button opens a pop-up.** It shows the same choices as Practice (range, how to ask, how many questions), so a drill starts exactly as you want it.

### Progress

- Every fact has a level: **Not tried, Weak, Learning, Strong, Exam-ready**.
- **Exam-ready** means right three times in a row, typed in under 3 seconds (4 for squares, 5 for cubes and percentages, 5 to 10 for longer sums).
- Answer sheets for all 250 table facts, 60 squares, 20 cubes, 24 percentage rows, and the 45 adding and 81 subtracting facts. Tap any circle to see how you are doing on it. The six kinds of longer sums are listed with their accuracy, usual time and target time.
- **Trouble spots** list the facts you get wrong most, with the answers you typed, and can be drilled in one tap.
- Today's count, a day streak and best sprint scores.

---

## How it is built

- **`pakka-tables.html`** is the entire app: markup, styles and plain JavaScript in one file,
  with no framework and no build step. Progress and settings are kept in `localStorage`
  under the key `pakka-tables-v1`.
- **`android/`** wraps that page in a native app. `MainActivity` hosts a full-screen
  WebView and serves the page and its fonts from the APK's assets on
  `https://appassets.androidplatform.net`, so `localStorage` behaves exactly as in a browser
  and nothing is downloaded. The Android back button closes a round, a pop-up or a
  secondary tab before it leaves the app.
- The APK is built **without Gradle**, straight from the Android build tools: aapt2,
  javac, d8, zipalign and apksigner. Minimum Android 7.0 (API 24), target API 34.
- Light and dark themes follow the phone's setting. The launcher icon is an adaptive
  vector icon.

---

## Project structure

```
pakka-tables.html                      the whole app (markup, styles, script)
README.md
android/
  AndroidManifest.xml                  package app.pakka.tables, version, SDK levels
  build.sh                             builds and signs the APK
  make_page.py                         turns pakka-tables.html into the APK's index.html
  src/app/pakka/tables/MainActivity.java   the WebView host
  res/                                 app name, colours, light and dark themes, launcher icon
  app/assets/fonts/                    Bricolage Grotesque, IBM Plex Mono and Kalam, bundled for offline use
ad/
  ad.html                              the 24-second promo, drawn for any moment t by render(t)
  capture.mjs                          renders it frame by frame with Chrome and encodes it with ffmpeg
  audio.py                             synthesises the sound effects and beat from the animation's cues
  make.sh                              runs the steps above and writes ad/out/
  package.json                         playwright-core
```

---

## Code guide

`pakka-tables.html` is organised in commented sections (`/* ===== … ===== */`). The main ideas:

### Facts

Every fact has a short key, and progress is stored per key.

| Key | Fact |
|---|---|
| `8x6` | 8 × 6 (table 8, × 6). Asked as 8 × 6 = ? or, in Divide mode, 48 ÷ 8 = ? / 48 ÷ 6 = ? |
| `s17` | 17² = 289, asked as 17² = ? or √289 = ? |
| `c17` | 17³ = 4913, asked as 17³ = ? or ³√4913 = ? |
| `p8` | the 1/8 row of the percentage table: 1/8 = 12½% = 12.5% |
| `p7/20` | a 5% step that is not a 1/n row: 35% = 7/20 |
| `a8+5` | 8 + 5 = 13, bigger number first in the key; asked as 8 + 5 or 5 + 8 |
| `a13-5` | 13 − 5 = 8 |
| `a2+` | 2-digit adding. One key per kind of longer sum (`a2+`, `a2-`, `a3+`, `a3-`, `ac+`, `ac-`), with new numbers every time |

### Saved state

- `fresh()` is the empty state and `DEF` holds the default settings.
- `normalize()` checks everything read from `localStorage`, keeps only valid fact keys and
  settings, and moves settings from older versions to their new names (for example the
  old "squares up to 20 or 30" becomes the new range picker).
- `persist()` saves after every answer and every change of a setting.

### Levels and scheduling

- `record()` stores each answer: counts, the last eight results, a running average time,
  and the most common wrong answers.
- `level()` turns that into one of the five levels, using the topic's time limit.
- `weightOf()` decides how often a fact is picked. Weak facts the most, then Not tried,
  Learning, Strong and Exam-ready. Slow facts and facts not seen for a day get extra
  weight; easy table facts get much less.
- `pickKey()` draws the next fact by weight, avoids repeating recent ones, and serves
  mistakes again a few questions later (`queueRetry`).

### Questions

- `makeCoreQ()` builds table, square and cube questions, following the Ask me choice.
- `makePctQ()` builds percentage questions:

  | Type | Example |
  |---|---|
  | `f2p` | 1/8 = ?% as a decimal → 12.5 (16.66 and 16.67 both count) |
  | `f2m` | 1/8 = ?% as a mixed fraction → 12 1/2 |
  | `p2f` | 12.5% = ? as a fraction → 1/8 |
  | `d2m` | 12.5% = ?% as a mixed fraction |
  | `m2d` | 12½% = ?% as a decimal |
  | `of` | 12.5% of 640 = ? |
  | `chg` | x is 25% less than y, so x : y = ? : 4 |

  Formats are dealt like cards, so every format comes up once before any repeats.
- `makeAsQ()` builds add and subtract questions as a row of numbers with a sign each, so a
  fact, a 3-digit sum and a chain of four are drawn, checked and explained the same way.
- `pctHint()`, `sqHint()`, `rootHint()`, `cubeHint()`, `cubeRootHint()`, `asHint()` and `hint()` write
  the short explanation shown after a mistake.

### Typing answers

- The on-screen keypad shows a "." key for decimal answers and a "/" key for fractions.
  Answers are checked automatically as soon as they are complete.
- `readTyped()`, `typedRight()` and `typedHTML()` handle fractions and mixed fractions:
  the whole number ends after as many digits as the right answer has, then the cursor
  moves to the top and, after "/", to the bottom of the fraction.

### Screens

- `renderHome()` draws the Practice tab, `renderLearn()` the Learn tab and
  `renderProgress()` the Progress tab.
- The drill pop-up is shared by every Learn drill: `openDrillSheet()` for the percentage
  views, `openPowSheet()` for squares and cubes, `openTableSheet()` for a single table, and
  `openAsSheet()` for add and subtract.
- `startSession()`, `next()`, `submit()` and `finish()` run a round and its results screen.

---

## Run the web version

Open `pakka-tables.html` in Chrome, Edge or Firefox. That is all; there is nothing to
install. Fonts come from Google Fonts. Progress is saved in that browser.

---

## Build the Android app

The build script is written for **Windows with Git Bash** (it calls the `.exe` tools of the
Windows Android build tools, and runs d8 and apksigner from their jars so that paths with
spaces work).

### 1. Tools

Put these in a folder, for example `.tools/` in the project:

```
.tools/
  jdk-17…/        JDK 17 (for example Eclipse Temurin 17)
  android-14/     Android build-tools 34 for Windows (aapt2, d8, zipalign, apksigner)
  android-34/     Android platform 34 (android.jar)
```

The build-tools 34 download unpacks to a folder named `android-14`; keep that name. Python 3
must be on the PATH.

### 2. Build

```bash
export TOOLS="$(pwd -W)/.tools"
bash android/build.sh
```

The signed app is written to `android/dist/PakkaTables.apk`.

### 3. Signing key

The first build creates `android/pakka-release.keystore` and `android/keystore.properties`
(with a random password). Both are ignored by git. **Keep a safe copy of both.** Android
only installs an update over an existing app if it is signed with the same key. With a
new key the old app has to be uninstalled first, and its saved progress goes with it.

### 4. Release

Raise `android:versionCode` (by one) and `android:versionName` in
`android/AndroidManifest.xml` for every release, then build. Install with:

```bash
adb install -r android/dist/PakkaTables.apk
```

or copy the APK to the phone and open it. Installing over the old version keeps progress.

---

## Promo video

`ad/` renders a 24-second, 1080×1920, 60 fps promo for Reels, Shorts and WhatsApp Status.

Needs Node.js 20 or later, Google Chrome (`capture.mjs` uses the installed Chrome), Python 3
and ffmpeg in `.tools/ffmpeg/ffmpeg-*/bin/`.

```bash
cd ad
npm install
bash make.sh
```

It writes to `ad/out/`:

- `PakkaTables_Ad.mp4`, with the built-in beat
- `PakkaTables_Ad_for-trending-audio.mp4`, sound effects only, for adding a trending track
- `PakkaTables_Ad_cover.png`, a cover image

All sound is synthesised by `audio.py`, so there is nothing to license.

---

## Privacy

No account, no sign-in, no analytics and no network requests from the Android app. All
progress stays on the device. The web version only loads its fonts from Google Fonts.

---

Private project. All rights reserved.
