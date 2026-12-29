"""SQLite study database — paths, schema, and low-level query helpers."""
from __future__ import annotations

import contextlib
import datetime
import os
import sqlite3
import sys
import tempfile

from lyceum import goal_history
from lyceum import grid_cards
from lyceum.db import db_location

# STUDY_DIR holds user sidecar content (excerpts, session.json, HANDOFF, Workflow)
# and is intentionally inside OneDrive — those are plain files the companion
# platform also reads, and they sync safely.
STUDY_DIR = os.path.expanduser(r"~\OneDrive\Documents\BookReader")
# The LIVE database, however, is opened from a LOCAL (non-synced) directory to
# avoid OneDrive's background daemon racing SQLite's file locks (see db_location).
# Older installs kept it at STUDY_DIR/study.db; that file is migrated once.
_LEGACY_DB = os.path.join(STUDY_DIR, "study.db")
STUDY_DB = db_location.live_db_path()


@contextlib.contextmanager
def temp_study_db():
    """Blessed DB isolation for headless tests and smoke scripts.

    Points ``STUDY_DB`` at a fresh temp file for the duration, asserts it is
    NOT the live database, and restores + deletes it on exit. Use this
    instead of hand-rolling the redirect — forgetting to patch ``STUDY_DB``
    (while only setting a legacy ``DB_PATH``) is exactly what leaked test
    rows into the real study.db twice; see Former-Bugs-and-Regressions.
    """
    global STUDY_DB
    fd, tmp = tempfile.mkstemp(suffix=".study.db")
    os.close(fd)
    prev = STUDY_DB
    STUDY_DB = tmp
    db_location.assert_not_live_db(STUDY_DB)   # loud failure if it's live
    try:
        yield tmp
    finally:
        STUDY_DB = prev
        try:
            os.remove(tmp)
        except OSError:
            pass

STUDY_SCHEMA = """
CREATE TABLE IF NOT EXISTS highlights (
    id INTEGER PRIMARY KEY,
    book TEXT NOT NULL,
    start_offset INTEGER NOT NULL,
    end_offset INTEGER NOT NULL,
    text TEXT,
    color TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_highlights_book ON highlights(book);

CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    -- QA-06, owner's decision 2026-12-03: topics nest one level.
    -- NULL = a top-level topic. Existing installs get this column by
    -- additive ALTER in init_study_db(); fresh ones get it here, and the
    -- two must stay in step or a new machine behaves differently from
    -- his.
    parent_id INTEGER REFERENCES topics(id) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS topic_entries (
    id INTEGER PRIMARY KEY,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    source_book TEXT,
    source_offset INTEGER,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_entries_topic ON topic_entries(topic_id);

CREATE TABLE IF NOT EXISTS bookmarks (
    id INTEGER PRIMARY KEY,
    book TEXT NOT NULL,
    position INTEGER NOT NULL,
    label TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bookmarks_book ON bookmarks(book);

CREATE TABLE IF NOT EXISTS glossary (
    id INTEGER PRIMARY KEY,
    term TEXT NOT NULL COLLATE NOCASE UNIQUE,
    definition TEXT NOT NULL,
    source TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Commentary store (2026-07-12): a structured, searchable set of
-- commentary entries (title + body), modeled on the glossary table so
-- the Commentary tab works like the Glossary tab. Title is NOT unique
-- (unlike glossary term) — you may keep several notes with similar
-- titles. Additive; the file-based commentary viewer still works.
CREATE TABLE IF NOT EXISTS commentaries (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    source TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_commentaries_title
    ON commentaries(title COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS journal (
    id INTEGER PRIMARY KEY,
    entry_date TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_journal_date ON journal(entry_date);

CREATE TABLE IF NOT EXISTS eisenhower (
    quadrant TEXT PRIMARY KEY,
    body TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

-- Lines taken off the active march and Do Now counts. The row stays.
CREATE TABLE IF NOT EXISTS archived_work (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    source_id INTEGER,
    body TEXT NOT NULL,
    archived_at TEXT NOT NULL
);

-- Treasury doors the person has opened. The next-door line reads this.
CREATE TABLE IF NOT EXISTS treasury_doors (
    door TEXT PRIMARY KEY,
    used_at TEXT NOT NULL
);

-- Planning doors that have been opened. Treasury stays off the peer
-- row until Ideas is in this table.
CREATE TABLE IF NOT EXISTS planning_doors (
    door TEXT PRIMARY KEY,
    used_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS study_notes (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    body TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

-- Study Notes archive: one row per saved note entry (master-detail). The old
-- single-blob study_notes row is migrated into the first entry on first run.
CREATE TABLE IF NOT EXISTS study_note_entries (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',
    body TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_study_note_entries ON study_note_entries(updated_at);

-- Eisenhower Matrix task-completion ticker.
-- matrix_pomodoros: one row per focus block started via the Matrix timer.
-- matrix_task_log: one row per completed task line (checkbox [ ] -> [x]),
-- with optional link to the active pomodoro for per-block + daily + best
-- aggregate statistics.
CREATE TABLE IF NOT EXISTS matrix_pomodoros (
    id INTEGER PRIMARY KEY,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    duration_minutes INTEGER NOT NULL DEFAULT 25,
    completed_count INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_matrix_pom_when ON matrix_pomodoros(started_at);

CREATE TABLE IF NOT EXISTS matrix_task_log (
    id INTEGER PRIMARY KEY,
    task_text TEXT NOT NULL DEFAULT '',
    quadrant TEXT NOT NULL DEFAULT 'do',     -- do | delegate | later | schedule
    completed_at TEXT NOT NULL,
    pomodoro_id INTEGER                       -- nullable: null = no active block
);
CREATE INDEX IF NOT EXISTS idx_matrix_log_when ON matrix_task_log(completed_at);
CREATE INDEX IF NOT EXISTS idx_matrix_log_pom ON matrix_task_log(pomodoro_id);

CREATE TABLE IF NOT EXISTS day_blocks (
    id INTEGER PRIMARY KEY,
    block_date TEXT NOT NULL,
    slot_order INTEGER NOT NULL,
    duration_min INTEGER NOT NULL,
    title TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    done INTEGER NOT NULL DEFAULT 0,
    is_current INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_blocks_date ON day_blocks(block_date);

CREATE TABLE IF NOT EXISTS workflow_folders (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT '',
    date_label TEXT NOT NULL DEFAULT '',
    color TEXT NOT NULL DEFAULT 'green',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(name COLLATE NOCASE)
);

CREATE TABLE IF NOT EXISTS audits (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',
    subject TEXT NOT NULL DEFAULT '',
    overall_grade TEXT NOT NULL DEFAULT '',
    mentors_note TEXT NOT NULL DEFAULT '',
    findings_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prompts (
    id INTEGER PRIMARY KEY,
    prompt TEXT NOT NULL DEFAULT '',
    purpose TEXT NOT NULL DEFAULT '',
    refs TEXT NOT NULL DEFAULT '',
    iterations TEXT NOT NULL DEFAULT '',
    ai_tools TEXT NOT NULL DEFAULT '',
    input_type TEXT NOT NULL DEFAULT '',
    output_type TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Prompt Library: a standalone archive of prompt + response pairs,
-- deliberately separate from the Books library (which is .md files on
-- disk). Surfaced by the green "Prompt Library" toolbar button.
CREATE TABLE IF NOT EXISTS prompt_library (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',
    prompt TEXT NOT NULL DEFAULT '',
    response TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    archived_at TEXT                      -- NULL = active; set = archived, row kept
);

-- Daily Planner (Sunsama-style): one row per task, assigned to a day,
-- with a time estimate and done flag. Surfaced by the 🗓 Planner study tab.
CREATE TABLE IF NOT EXISTS planner_tasks (
    id INTEGER PRIMARY KEY,
    day TEXT NOT NULL,                 -- YYYY-MM-DD
    title TEXT NOT NULL DEFAULT '',
    minutes INTEGER NOT NULL DEFAULT 25,
    done INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    -- GATE-30 G3 / Law 8: which goal filed this row, when one did.
    -- NULL for a hand-typed planner task and for every row written
    -- before this column existed; those keep the title-based guard.
    goal_id INTEGER DEFAULT NULL,
    -- NULL = still on the active day. Set = archived, row kept.
    archived_at TEXT DEFAULT NULL
);
CREATE INDEX IF NOT EXISTS idx_planner_day ON planner_tasks(day);
-- NOTE: idx_planner_goal_day is created in init_study_db(), AFTER the
-- additive migration that guarantees planner_tasks.goal_id exists. It
-- cannot live here: executescript() would reach it before the ALTER on a
-- pre-existing database, raise "no such column: goal_id", and abort the
-- remainder of this script -- silently skipping every migration below it.

-- Zig Ziglar Performance Planner, folded into the 🗓 Planner calendar.
-- wheel_of_life: one row per dated self-assessment snapshot, each of the
-- 7 "spokes" rated 1 (poor) - 10 (excellent). Keeping snapshots lets you
-- watch the wheel get rounder over time.
CREATE TABLE IF NOT EXISTS wheel_of_life (
    id INTEGER PRIMARY KEY,
    snapshot_date TEXT NOT NULL,       -- YYYY-MM-DD
    mental INTEGER NOT NULL DEFAULT 5,
    spiritual INTEGER NOT NULL DEFAULT 5,
    physical INTEGER NOT NULL DEFAULT 5,
    family INTEGER NOT NULL DEFAULT 5,
    financial INTEGER NOT NULL DEFAULT 5,
    career INTEGER NOT NULL DEFAULT 5,
    social INTEGER NOT NULL DEFAULT 5,
    -- REQ-HOME-01 (owner's approval, 2026-12-05): the eighth spoke.
    -- "It should be set up the same way the mental, the spiritual, the
    -- physical, the family, the financial, the career and the social are
    -- set up. It's just the 8th spoke." The seven could not hold a broken
    -- pipe, a dead breaker or a shower that needs replacing -- real,
    -- dated, costed work with nowhere to live on the wheel.
    -- DEFAULT NULL, deliberately, unlike its seven siblings: every
    -- snapshot taken before this column existed was rated WITHOUT this
    -- question being asked. Defaulting to 5 would put a self-assessment
    -- in the owner's history that he never made, and the trend graph
    -- would plot it as fact (Law 5).
    environment INTEGER DEFAULT NULL,
    created_at TEXT NOT NULL
);

-- goals: Ziglar's goal-setting worksheet. Each goal is tied to one life
-- area (a Wheel spoke) and carries the "why", obstacles, what you need,
-- a plan of action, target date, and a 0-100 progress reading.
-- GATE-07: AUTOINCREMENT stops rowid REUSE, which is the second link
-- in the adoption chain. Belt and braces with the cascade above: if any
-- connection ever forgets PRAGMA foreign_keys=ON (SQLite defaults it
-- OFF), the cascade silently stops and reuse would re-open the hole.
CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL DEFAULT '',
    life_area TEXT NOT NULL DEFAULT 'mental',
    why TEXT NOT NULL DEFAULT '',          -- benefits / what's in it for me
    obstacles TEXT NOT NULL DEFAULT '',
    skills_needed TEXT NOT NULL DEFAULT '',
    people_needed TEXT NOT NULL DEFAULT '',
    action_plan TEXT NOT NULL DEFAULT '',
    if_then TEXT NOT NULL DEFAULT '',      -- Batch 17 (#6): implementation intention
    measurement TEXT NOT NULL DEFAULT '',  -- Batch 17 (#6): how you'll know you arrived
    target_date TEXT NOT NULL DEFAULT '',  -- YYYY-MM-DD or ''
    progress INTEGER NOT NULL DEFAULT 0,   -- 0-100
    status TEXT NOT NULL DEFAULT 'active', -- active | done | parked
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_goals_area ON goals(life_area);

-- Idea Warehouse (Ziglar's "master list" / idea warehouse): capture every
-- task the moment it comes to mind so nothing is trusted to memory. Each
-- item carries an ABCDE priority (A=must-do … E=eliminate), a "Big Three"
-- flag (the Rule of Three — the 3 tasks worth 90% of the value), and, once
-- scheduled onto the calendar, the day it was sent to.
CREATE TABLE IF NOT EXISTS master_tasks (
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL DEFAULT '',
    priority TEXT NOT NULL DEFAULT '',      -- '' or A | B | C | D | E
    big_three INTEGER NOT NULL DEFAULT 0,   -- 1 = a "Big Three" for today
    scheduled_day TEXT NOT NULL DEFAULT '', -- YYYY-MM-DD once sent to calendar
    status TEXT NOT NULL DEFAULT 'open',    -- open | done | scheduled
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_master_status ON master_tasks(status);

-- Quadrant-II weekly roles (Covey): organize the week by the roles you play
-- (Student, Parent, CNA, …) and set 1-2 important-but-not-urgent goals for
-- each, so planning rises above day-to-day urgency. One row per role per week.
CREATE TABLE IF NOT EXISTS weekly_roles (
    id INTEGER PRIMARY KEY,
    week_monday TEXT NOT NULL,        -- YYYY-MM-DD, the Monday of the week
    role TEXT NOT NULL DEFAULT '',
    goal1 TEXT NOT NULL DEFAULT '',
    goal2 TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_roles_week ON weekly_roles(week_monday);

-- Compelling Scoreboard (4 Disciplines of Execution): track 2-3 daily LEAD
-- measures (the activities you control — "studied 20 min" — not lag results
-- like "lost 5 lbs"). `lead_measures` holds the definitions; `lead_measure_marks`
-- records which measure was checked off on which day, so streaks can be counted.
CREATE TABLE IF NOT EXISTS lead_measures (
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lead_measure_marks (
    measure_id INTEGER NOT NULL,
    day TEXT NOT NULL,                 -- YYYY-MM-DD
    done INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    PRIMARY KEY (measure_id, day)
);
CREATE INDEX IF NOT EXISTS idx_lmm_day ON lead_measure_marks(day);

-- "Not-To-Do" list (Brian Tracy) + distraction blocklist (James Clear's
-- "make it invisible"). kind='rule' is a low-value behavior to STOP doing
-- (a commitment you keep by seeing it); kind='site' is a domain the blocker
-- redirects in the hosts file while a focus block is active.
CREATE TABLE IF NOT EXISTS not_to_do (
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL DEFAULT 'rule',   -- 'rule' (behavior) | 'site' (domain)
    sort_order INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_nottodo_kind ON not_to_do(kind);

-- "Winner's Time Log" (Zig Ziglar) / time audit (Brian Tracy, James Clear):
-- a low-friction chime from 5 min to 2 hr asks "what did you just work on?" and
-- one tap files the answer here. One row per logged interval; the weekly pie
-- chart sums `minutes` by `category`. Tracking where the minutes actually go
-- is, in Ziglar's words, a "freeing factor," not a limiting one.
CREATE TABLE IF NOT EXISTS time_log (
    id INTEGER PRIMARY KEY,
    log_date TEXT NOT NULL,             -- YYYY-MM-DD (used by the weekly chart)
    logged_at TEXT NOT NULL,            -- HH:MM the interval was filed
    category TEXT NOT NULL DEFAULT '',  -- "A-1 Task" | "Studying" | "Distracted" …
    note TEXT NOT NULL DEFAULT '',
    minutes INTEGER NOT NULL DEFAULT 60,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_timelog_date ON time_log(log_date);

-- "After-Action Review" (Brian Tracy / James Clear): experience alone doesn't
-- improve you — EVALUATED experience does. One reflection per day, two
-- questions ("what did I do right?" / "what would I do differently?") plus an
-- optional 1-5 self-rating, so the week can be reviewed and habits fine-tuned.
CREATE TABLE IF NOT EXISTS daily_review (
    id INTEGER PRIMARY KEY,
    review_date TEXT NOT NULL UNIQUE,   -- YYYY-MM-DD, one review per day
    did_right TEXT NOT NULL DEFAULT '',
    do_differently TEXT NOT NULL DEFAULT '',
    rating INTEGER NOT NULL DEFAULT 0,  -- 0 = unrated, else 1-5
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- "Pay Yourself First" (George S. Clason / Bach): a part of all you earn is
-- yours to keep. Each paycheck's savings cut (gross * save_pct) is recorded
-- here and locked into the Financial Independence balance BEFORE the rest is
-- budgeted. `budget_items` then allocates only the spendable remainder.
CREATE TABLE IF NOT EXISTS paychecks (
    id INTEGER PRIMARY KEY,
    pay_date TEXT NOT NULL,            -- YYYY-MM-DD
    gross REAL NOT NULL DEFAULT 0,
    save_pct REAL NOT NULL DEFAULT 10, -- percent paid to yourself first
    saved REAL NOT NULL DEFAULT 0,     -- gross * save_pct/100 (the locked cut)
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS budget_items (
    id INTEGER PRIMARY KEY,
    paycheck_id INTEGER NOT NULL,      -- draws from this paycheck's spendable
    category TEXT NOT NULL DEFAULT '',
    amount REAL NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_budget_paycheck ON budget_items(paycheck_id);

-- "Latte Factor" (David Bach): the small daily leaks — coffees, snacks,
-- subscriptions — that sink the ship. Fast-entry of any purchase; the weekly
-- total shows what slipped through and what it could have become if saved.
CREATE TABLE IF NOT EXISTS small_expenses (
    id INTEGER PRIMARY KEY,
    spend_date TEXT NOT NULL,          -- YYYY-MM-DD
    amount REAL NOT NULL DEFAULT 0,
    label TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_smallexp_date ON small_expenses(spend_date);

-- "Dream Bucket" (Dave Ramsey): save cash for big goals (fridge, washer,
-- dryer, car) to avoid debt. A visual progress bar fills as you transfer in
-- money you saved by skipping a purchase — an instant dopamine reward.
CREATE TABLE IF NOT EXISTS dream_buckets (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL DEFAULT '',
    target REAL NOT NULL DEFAULT 0,
    saved REAL NOT NULL DEFAULT 0,
    emoji TEXT NOT NULL DEFAULT '🎯',
    image_path TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 7-Day Purchase Delay (the "30-day rule" / frugality): fast money decisions
-- are usually poor ones. A wanted non-essential is locked with a countdown;
-- you can't mark it "bought" until the timer hits zero — by then the urge has
-- usually cooled and you let it go. Dropped items tally "money kept".
CREATE TABLE IF NOT EXISTS wishlist (
    id INTEGER PRIMARY KEY,
    item TEXT NOT NULL DEFAULT '',
    price REAL NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    unlock_at TEXT NOT NULL,                  -- ISO; buying allowed only after
    status TEXT NOT NULL DEFAULT 'waiting',   -- waiting | bought | dropped
    decided_at TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_wishlist_status ON wishlist(status);

-- "Save More Tomorrow" (Thaler/Benartzi) + the Wedge Theory: commit FUTURE
-- money. A signed contract says that when you get a raise, half the increase
-- is swept to savings before you ever see it. One contract row (id=1) plus a
-- log of raises and the monthly/annual savings each one wedged off.
CREATE TABLE IF NOT EXISTS smart_contract (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    signed INTEGER NOT NULL DEFAULT 0,
    signer TEXT NOT NULL DEFAULT '',
    base_wage REAL NOT NULL DEFAULT 0,
    current_wage REAL NOT NULL DEFAULT 0,
    hours_per_week REAL NOT NULL DEFAULT 40,
    wedge_pct REAL NOT NULL DEFAULT 50,
    signed_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS raises (
    id INTEGER PRIMARY KEY,
    old_wage REAL NOT NULL,
    new_wage REAL NOT NULL,
    wedge_pct REAL NOT NULL DEFAULT 50,
    hours_per_week REAL NOT NULL DEFAULT 40,
    monthly_wedge REAL NOT NULL DEFAULT 0,
    annual_wedge REAL NOT NULL DEFAULT 0,
    raised_at TEXT NOT NULL,
    created_at TEXT NOT NULL
);

-- Zero-Based Budgeting auditor: every recurring charge must re-earn its place.
-- Every ~90 days the audit walks each one and asks "knowing what you know now,
-- would you sign up for this again today?" — a No cancels the drain.
CREATE TABLE IF NOT EXISTS subscriptions (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL DEFAULT '',
    amount REAL NOT NULL DEFAULT 0,
    cycle TEXT NOT NULL DEFAULT 'monthly',   -- monthly | yearly
    active INTEGER NOT NULL DEFAULT 1,
    last_reviewed TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- V2MOM "Why" engine (Sinek's Why + Robbins' V2MOM): a major goal can't be
-- saved until you've written your WHY (values) and named the OBSTACLES in the
-- way. Vision/Values/Methods/Obstacles/Measurement — knowing why beats how.
CREATE TABLE IF NOT EXISTS v2mom_goals (
    id INTEGER PRIMARY KEY,
    vision TEXT NOT NULL DEFAULT '',
    values_why TEXT NOT NULL DEFAULT '',     -- the WHY (required to save)
    methods TEXT NOT NULL DEFAULT '',
    obstacles TEXT NOT NULL DEFAULT '',      -- required to save
    if_then TEXT NOT NULL DEFAULT '',        -- optional implementation intention
    measurement TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active',    -- active | done | parked
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Daily "10-Goal" spiral notebook (Brian Tracy): each morning, rewrite your
-- top 10 goals FROM MEMORY in the present tense ("I earn $80,000 …"). Writing
-- them daily programs them into the subconscious. One row per day; what stays
-- top-of-mind day to day reveals what matters most.
CREATE TABLE IF NOT EXISTS goal_journal (
    id INTEGER PRIMARY KEY,
    entry_date TEXT NOT NULL UNIQUE,   -- YYYY-MM-DD, one per day
    goals TEXT NOT NULL DEFAULT '',     -- the goals, newline-separated
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Batch 17 (#8 Phase 1): Per-goal daily 10-step lists with carry-over.
-- Additive table keeping legacy `goal_journal` (goal_id = 0 / General) intact.
CREATE TABLE IF NOT EXISTS goal_daily_steps (
    id INTEGER PRIMARY KEY,
    goal_id INTEGER NOT NULL DEFAULT 0,
    entry_date TEXT NOT NULL,           -- YYYY-MM-DD
    goals TEXT NOT NULL DEFAULT '',     -- newline-separated daily steps
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(goal_id, entry_date)
);
CREATE INDEX IF NOT EXISTS idx_goal_daily_steps_goal_date
    ON goal_daily_steps(goal_id, entry_date DESC);

-- A→B→Z systems / checklists (James Clear: systems beat goals; Brian Tracy:
-- a checklist makes success 10x likelier). A 'system' is the big goal (Z); its
-- ordered steps are the process. You only ever need to know the next step (B).
CREATE TABLE IF NOT EXISTS systems (
    id INTEGER PRIMARY KEY,
    goal TEXT NOT NULL DEFAULT '',      -- the destination (Z)
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS system_steps (
    id INTEGER PRIMARY KEY,
    system_id INTEGER NOT NULL,
    step TEXT NOT NULL DEFAULT '',
    done INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_steps_system ON system_steps(system_id);

-- Lag measures (4DX): the RESULTS you ultimately want (lose 20 lbs, earn
-- $80k) — you can't manage these directly. They pair with the lead_measures
-- (the daily activities you DO control) to make the lead-vs-lag link explicit.
CREATE TABLE IF NOT EXISTS lag_measures (
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL DEFAULT '',
    current REAL NOT NULL DEFAULT 0,
    target REAL NOT NULL DEFAULT 0,
    unit TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Habit stacking + Two-Minute Rule (James Clear). Each habit is a formula —
-- "After I [cue], I will [new habit]" — with a 2-minute gateway version that
-- makes starting trivial. habit_marks logs the days done so streaks can build.
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY,
    cue TEXT NOT NULL DEFAULT '',          -- the existing habit (anchor)
    new_habit TEXT NOT NULL DEFAULT '',    -- the new behavior
    two_min TEXT NOT NULL DEFAULT '',      -- the 2-minute gateway version
    -- GATE-27 S1 / Law 4: the red streak banner instructed the user to
    -- "Pick an exact time: At ___ I will do this habit" and printed that
    -- blank literally. No control accepted a time and no column stored
    -- one. `cue` is Clear's habit-stacking anchor ("After I X, I will Y");
    -- the banner was asking for Gollwitzer's implementation intention
    -- ("at TIME, in PLACE"). The coaching text and the data model
    -- implemented two different theories. This is the missing half.
    at_time TEXT NOT NULL DEFAULT '',      -- e.g. "07:00"; '' = not set
    -- GATE-23 S1: a habit had no way to end. Every day between creation and
    -- today that was never ticked was painted a red miss, forever, including
    -- for habits abandoned months ago -- so the tracker reported 96% failure
    -- across twelve habits regardless of behaviour. Retiring a habit stops
    -- the calendar scoring days the owner never intended to keep, WITHOUT
    -- deleting the history he did build.
    retired_on TEXT NOT NULL DEFAULT '',   -- YYYY-MM-DD; '' = still running
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS habit_marks (
    habit_id INTEGER NOT NULL,
    day TEXT NOT NULL,                      -- YYYY-MM-DD
    -- GATE-23 S1 / GATE-27 S2 / Law 5. This table recorded COMPLETIONS and
    -- nothing else, so the calendar had two states for the past: a row
    -- (green) or no row (red). "No row" means nobody clicked. It does not
    -- mean the owner failed -- and the same conflation fed classify_lapse(),
    -- so the red "you have lapsed twice, start fresh" banner fired on days
    -- he had worked.
    --
    -- 'done' and 'missed' are now different facts, and a day with no row at
    -- all is a third fact the display must leave neutral. Only an explicit
    -- 'missed' is ever red: red is something the owner SAYS, never something
    -- the app assumes. DEFAULT 'done' is what makes every row written before
    -- this column existed keep meaning exactly what it meant when it was
    -- written.
    status TEXT NOT NULL DEFAULT 'done',    -- 'done' | 'missed'
    created_at TEXT NOT NULL,
    PRIMARY KEY (habit_id, day)
);

-- Bill Sentinel (Sprint F): prospective-memory scaffolding for bills. The
-- app cannot pay anything — it tracks which bills are AUTOMATED (autopay,
-- green, silent) and cues the ones that still depend on memory. Rows are
-- archived, never deleted.
CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    amount_cents INTEGER NOT NULL DEFAULT 0,
    due_day INTEGER NOT NULL DEFAULT 1,      -- 1-31, clamped to month end
    autopay INTEGER NOT NULL DEFAULT 0,      -- 1 = automated (the goal state)
    last_paid TEXT,                           -- YYYY-MM-DD of last manual pay
    archived INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

-- PERT "back from the future" planner: start from the target date and schedule
-- every milestone BACKWARD to reveal when each must begin — and what to do today.
CREATE TABLE IF NOT EXISTS pert_plans (
    id INTEGER PRIMARY KEY,
    goal TEXT NOT NULL DEFAULT '',
    target_date TEXT NOT NULL DEFAULT '',   -- YYYY-MM-DD (the ideal future result)
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pert_steps (
    id INTEGER PRIMARY KEY,
    plan_id INTEGER NOT NULL,
    name TEXT NOT NULL DEFAULT '',
    weeks REAL NOT NULL DEFAULT 1,          -- duration in weeks
    sort_order INTEGER NOT NULL DEFAULT 0,  -- chronological order (first..last)
    done INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pert_steps ON pert_steps(plan_id);

-- "Blue-Sky" vision board (Tracy / Robbins): images of the life you want,
-- compiled into a daily slideshow (optional music) to vividly program the
-- reticular activating system before each day begins.
CREATE TABLE IF NOT EXISTS vision_images (
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL DEFAULT '',
    caption TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

-- Financial-defense expense ledger (The Millionaire Next Door): capture and
-- categorize every expense over months to see where the money actually goes.
-- The four "Core Defense" categories (Rent/Utilities/Food/Transportation) are
-- surfaced against the Core Four targets so survival needs are clearly met.
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    spend_date TEXT NOT NULL,              -- YYYY-MM-DD
    amount REAL NOT NULL DEFAULT 0,
    category TEXT NOT NULL DEFAULT 'Other',
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(spend_date);

-- Three-Bucket asset allocation (Tony Robbins): split your money across a
-- Security bucket (can't-afford-to-lose: cash/bonds/TIPS), a Risk/Growth
-- bucket (stocks/equities/real estate), and a Dream bucket (strategic
-- splurges). Each holding lives in one bucket; the mix is your allocation.
CREATE TABLE IF NOT EXISTS asset_holdings (
    id INTEGER PRIMARY KEY,
    bucket TEXT NOT NULL DEFAULT 'security',   -- security | growth | dream
    name TEXT NOT NULL DEFAULT '',
    amount REAL NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

-- Appointments / implementation-intentions with a real clock time. Built from
-- the Idea Warehouse "Intention" builder: stating WHO/WHERE and an exact time
-- makes follow-through far more likely (James Clear). Each appointment is
-- mirrored onto the day-level Planner (planner_id links the row) AND drives up
-- to three Windows-scheduled reminders (T-60/-30/-15 min) that flash a
-- light-teal OpenDyslexic alert — so the reminder fires even with the app
-- closed. when_dt is local wall-clock 'YYYY-MM-DD HH:MM'.
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',         -- the behavior / what ("get a haircut")
    who TEXT NOT NULL DEFAULT '',           -- who you're meeting
    location TEXT NOT NULL DEFAULT '',      -- where you're supposed to be
    when_dt TEXT NOT NULL,                  -- 'YYYY-MM-DD HH:MM' (local)
    notes TEXT NOT NULL DEFAULT '',
    planner_id INTEGER,                     -- linked planner_tasks row, if mirrored
    status TEXT NOT NULL DEFAULT 'open',    -- open | done | cancelled
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_appt_when ON appointments(when_dt);

-- Voice Memory: a personal dictation correction dictionary. Whisper can't be
-- retrained locally, so instead we learn at the TEXT layer — each row maps a
-- phrase the recognizer kept producing (`heard`, stored lowercased as the
-- match key) to what the user actually meant (`meant`). _append_dictation
-- applies these to every dictated phrase, and the distinct `meant` terms also
-- bias Whisper via initial_prompt. `hits` counts how often it's been applied
-- (so the list can surface the most valuable fixes). Accent/pronunciation
-- adaptation, the practical way.
CREATE TABLE IF NOT EXISTS voice_corrections (
    id INTEGER PRIMARY KEY,
    heard TEXT NOT NULL,                 -- lowercased key (what Whisper produced)
    meant TEXT NOT NULL,                 -- the replacement the user wants
    hits INTEGER NOT NULL DEFAULT 0,     -- times auto-applied
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_voice_heard ON voice_corrections(heard);

-- Goal check-ins: a timestamped 1-10 self-rating logged repeatedly over the
-- life of a goal. Combined with the goal's baseline + target_level (added to
-- the goals table), this turns the vague Progress % into a measured journey —
-- progress = (latest - baseline) / (target - baseline) — and gives a real
-- series to graph. Honest descriptive tracking, no estimation.
-- GATE-07 (2026-12-04): the FOREIGN KEY and the CASCADE are the whole
-- defect. Without them, deleting a goal left its check-ins behind;
-- SQLite then REUSED the freed rowid for the next goal, and that goal
-- adopted a dead goal's history. The owner created one goal, logged one
-- check-in, and was shown a graph running back to June.
-- `connect()` sets PRAGMA foreign_keys=ON -- a declared key that is not
-- enforced is worse than none, so that pragma is gated, not assumed.
CREATE TABLE IF NOT EXISTS goal_checkins (
    id INTEGER PRIMARY KEY,
    goal_id INTEGER NOT NULL,
    value INTEGER NOT NULL,        -- 1-10 self-rating at logged_at
    logged_at TEXT NOT NULL,
    FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_goal_checkins ON goal_checkins(goal_id, logged_at);

-- Job-readiness check-ins: one honest self-audit per day across the six
-- pillars hiring actually checks (lyceum/job_readiness.py). scores is the
-- kernel's JSON encoding {pillar: 0-4}; pct is the derived 0-100 readiness so
-- history can be listed without re-deriving. Same-day saves REPLACE the day's
-- row (one honest look per day); rows are never deleted — the history is the
-- point.
CREATE TABLE IF NOT EXISTS job_readiness_checks (
    id INTEGER PRIMARY KEY,
    check_date TEXT NOT NULL UNIQUE,   -- YYYY-MM-DD
    scores TEXT NOT NULL,              -- JSON {pillar_key: 0-4}
    pct INTEGER NOT NULL,              -- derived readiness 0-100
    note TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_job_readiness_date
    ON job_readiness_checks(check_date);

-- ── Spaced-repetition memory training (RELAY-SRS-001, Sprint 1) ────────────
-- Additive only. Scheduling is delegated to py-fsrs (MIT); lyceum/srs.py is
-- the sole writer. fsrs_card_json is the single source of truth for scheduler
-- state; due/state/lapses/reps are denormalized copies kept in step by
-- srs.py so plain SQL can answer "what's due" without deserializing JSON.

CREATE TABLE IF NOT EXISTS memory_decks (
    deck_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,          -- e.g. 'Glossary', 'Peg System 00-99'
    deck_type   TEXT NOT NULL DEFAULT 'basic'  -- 'basic' | 'glossary' | 'peg'
                CHECK (deck_type IN ('basic','glossary','peg','palace','faces')),
    created_at  TEXT NOT NULL,                 -- ISO 8601 UTC
    archived    INTEGER NOT NULL DEFAULT 0     -- 0/1; soft delete, never hard-delete
);

CREATE TABLE IF NOT EXISTS memory_cards (
    card_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    deck_id         INTEGER NOT NULL REFERENCES memory_decks(deck_id),
    front           TEXT NOT NULL,             -- prompt (term, number, image path label)
    back            TEXT NOT NULL,             -- answer (definition, peg word, name)
    media_path      TEXT,                      -- optional image (faces, vision-board style)
    source_kind     TEXT NOT NULL DEFAULT 'manual'
                    CHECK (source_kind IN ('manual','glossary','excerpt','peg','palace','faces')),
    source_ref      TEXT,                      -- glossary term / excerpt doc_id / peg number
    -- D-06 (2026-12-10): a FRESH database was born with the pre-QA-19
    -- tier vocabulary and the migration below then rebuilt the table --
    -- self-healing, so it never bit, but a new install briefly held a
    -- schema the app no longer believes in. grid_cards (lyceum/grid_cards.py)
    -- already carried the current words; this table did not.
    zone            TEXT NOT NULL DEFAULT 'HEAVY'
                    CHECK (zone IN ('LIGHT','MEDIUM','HEAVY')),
    cognitive_load  INTEGER CHECK (cognitive_load BETWEEN 1 AND 10),
    tags            TEXT NOT NULL DEFAULT '[]',  -- JSON array, lowercase_underscore
    fsrs_card_json  TEXT NOT NULL,             -- authoritative: py-fsrs Card.to_dict() as JSON
    due             TEXT NOT NULL,             -- ISO 8601 UTC, denormalized for fast queries
    state           TEXT NOT NULL DEFAULT 'new'
                    CHECK (state IN ('new','learning','review','relearning')),
    lapses          INTEGER NOT NULL DEFAULT 0,
    reps            INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT NOT NULL,
    suspended       INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_memory_cards_due
    ON memory_cards (suspended, due);
CREATE INDEX IF NOT EXISTS idx_memory_cards_deck
    ON memory_cards (deck_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_memory_cards_source
    ON memory_cards (source_kind, source_ref)
    WHERE source_ref IS NOT NULL;              -- prevents duplicate glossary imports

-- Append-only: never UPDATE or DELETE — this is the FSRS optimizer's future
-- training data and the dashboard's lead-measure feed.
CREATE TABLE IF NOT EXISTS memory_review_log (
    review_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id         INTEGER NOT NULL REFERENCES memory_cards(card_id),
    rating          INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 4),
                    -- 1=Again 2=Hard 3=Good 4=Easy (py-fsrs Rating values)
    reviewed_at     TEXT NOT NULL,             -- ISO 8601 UTC
    review_duration_ms INTEGER,                -- optional; UI supplies later
    scheduled_days  REAL,                      -- interval FSRS assigned at this review
    state_before    TEXT NOT NULL,
    state_after     TEXT NOT NULL,
    session_load    INTEGER CHECK (session_load BETWEEN 1 AND 10)
                    -- optional cognitive-load stamp for the session
);

CREATE INDEX IF NOT EXISTS idx_review_log_card ON memory_review_log (card_id);
CREATE INDEX IF NOT EXISTS idx_review_log_time ON memory_review_log (reviewed_at);

-- ── Reward-Draw: variable-ratio reward engine (Sprint: Reward-Draw v1) ──────
-- Additive only. lyceum/reward_engine.py is the sole writer. The pool holds
-- unlockable payloads; every entry MUST carry a named source from the owner's
-- library (the engine refuses unsourced payloads — honesty gate). The log is
-- append-only: it is the pity-guarantee's memory and the audit trail; never
-- UPDATE or DELETE.

CREATE TABLE IF NOT EXISTS reward_pool (
    pool_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    tier        TEXT NOT NULL
                CHECK (tier IN ('STANDARD','UNCOMMON','RARE')),
    payload     TEXT NOT NULL,                 -- what the user sees (quote, flourish)
    source      TEXT NOT NULL,                 -- named library source; never blank
    retired     INTEGER NOT NULL DEFAULT 0,    -- 0/1; soft retire, never hard-delete
    created_at  TEXT NOT NULL                  -- ISO 8601 UTC
);

CREATE INDEX IF NOT EXISTS idx_reward_pool_tier ON reward_pool (retired, tier);

CREATE TABLE IF NOT EXISTS reward_log (
    reward_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    event       TEXT NOT NULL,                 -- the completion that earned it
    tier        TEXT NOT NULL
                CHECK (tier IN ('STANDARD','UNCOMMON','RARE')),
    payload     TEXT NOT NULL,
    source      TEXT NOT NULL,
    created_at  TEXT NOT NULL                  -- ISO 8601 UTC
);

CREATE INDEX IF NOT EXISTS idx_reward_log_time ON reward_log (created_at);
"""


# ── W-05a: is the planner's (goal, day) uniqueness rule actually installed?
#
# DEFAULT CLOSED. Grok's correction in review, and the reasoning is the
# W-07b shape: a flag that starts OPEN and is only closed on the failure
# path stays open on every path that forgets to set it. So this starts
# refused and is opened in exactly one place -- after the owning
# transaction has COMMITTED and the installed rule has been read back.
#
# Held in memory, never in the database: the next launch runs the
# migration again and must get a fresh answer.
_PLANNER_GOAL_LINK_OK = False


def planner_goal_links_available() -> bool:
    """True only when a goal-linked planner write is safe to attempt.

    False means the UNIQUE rule is missing, so the only thing standing
    between two connections and a duplicate row would be the
    check-then-act guard that W-05 removed. Manual planner tasks are
    unaffected and must keep working.
    """
    return _PLANNER_GOAL_LINK_OK


def verify_planner_unique_rule(con) -> bool:
    """Read the INSTALLED rule back. Do not trust that we asked for it.

    `CREATE UNIQUE INDEX IF NOT EXISTS` treats "a thing with that name
    exists" as success, so an index of the same name with the wrong
    columns, the wrong uniqueness, or an INVERTED predicate satisfies the
    statement and leaves no error. `PRAGMA index_list` reports uniqueness
    but CANNOT see the predicate, so the WHERE clause is read from the
    stored CREATE text.
    """
    try:
        row = con.execute(
            "SELECT sql FROM sqlite_master WHERE type='index' "
            "AND name='ux_planner_goal_day'").fetchone()
        if not row or not row[0]:
            return False
        sql = " ".join(row[0].split()).lower()
        if "unique" not in sql:
            return False
        if "where goal_id is not null" not in sql:
            return False          # an inverted or absent predicate
        cols = [r[2] for r in con.execute(
            "PRAGMA index_info(ux_planner_goal_day)").fetchall()]
        if cols != ["goal_id", "day"]:
            return False
        uniq = {r[1]: r[2] for r in con.execute(
            "PRAGMA index_list(planner_tasks)").fetchall()}
        return bool(uniq.get("ux_planner_goal_day"))
    except sqlite3.Error:
        return False


def init_study_db() -> None:
    """Create the study database and its tables if they don't exist."""
    try:
        os.makedirs(STUDY_DIR, exist_ok=True)          # sidecars (OneDrive)
    except OSError as e:
        print(f"[lyceum.db] Could not create {STUDY_DIR}: {e}", file=sys.stderr)
    try:
        os.makedirs(db_location.live_db_dir(), exist_ok=True)   # live DB (local)
    except OSError as e:
        print(f"[lyceum.db] Could not create live DB dir: {e}", file=sys.stderr)
        return
    # One-time, non-destructive migration of any older OneDrive-resident DB to the
    # new local location. MUST run before connect() creates an empty live file.
    #
    # GATE-33 / Law 11. This used to run unconditionally, which meant it also
    # fired when STUDY_DB had been redirected to a temp path -- so every
    # headless test that redirected the database and called init_study_db()
    # received a COPY of the owner's legacy OneDrive database (4 habits, 39
    # time_log rows, 8 daily_review rows) instead of an empty schema. Tests
    # believed they were running against a fresh database and were not: a
    # count assertion could pass for the wrong reason, and personal rows
    # travelled into any fixture or failure output.
    #
    # The project already had a guard for this exact family --
    # db_location.assert_not_live_db(), written after a headless run polluted
    # the live study.db TWICE -- but it guarded only the live path. The same
    # fault came back through the legacy door, which the guard never named.
    #
    # Migrating a legacy database into an arbitrary path is meaningless
    # anyway: the migration exists to carry the owner's data to the ONE live
    # location, so that is the only target it may write to.
    if db_location.is_live_db(STUDY_DB):
        db_location.migrate_legacy_if_needed(STUDY_DB, _LEGACY_DB)
    try:
        con = connect()
        con.executescript(STUDY_SCHEMA)
        # Note cards on the A1 grid. Additive, and the schema comes from
        # the kernel that owns the rules rather than being retyped here --
        # a second copy of a schema drifts from the first, and the drift
        # is silent until a row will not read.
        con.executescript(grid_cards.GRID_SCHEMA)
        # Lightweight migration: add baseline/target columns to an older goals
        # table (CREATE IF NOT EXISTS won't add columns to an existing table).
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(goals)").fetchall()}
            for col in ("baseline", "target_level"):
                if col not in have:
                    con.execute(
                        f"ALTER TABLE goals ADD COLUMN {col} "
                        "INTEGER NOT NULL DEFAULT 0")
        except sqlite3.Error:
            pass
        # One-time data backfill: goals.target_date written before GATE-08.
        # GATE-08 fixed the WRITE path (dates are normalised to ISO as they
        # enter), but rows already stored keep whatever the owner typed --
        # "12/10/2026". Every accountability feature parses ISO, so such a
        # goal reads as NO DATE SET: it cannot go overdue, fall behind, or
        # be on track, and nothing says so. The fix on the write path is
        # invisible to rows that predate it, which is exactly the kind of
        # half-fix this sweep keeps finding.
        try:
            from lyceum import dates as _dates
            bad = con.execute(
                "SELECT id, target_date FROM goals "
                "WHERE target_date <> '' "
                "AND target_date NOT GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-"
                "[0-9][0-9]'").fetchall()
            for gid, raw in bad:
                iso = _dates.normalise(raw)
                if iso:                      # unparseable rows are LEFT ALONE
                    con.execute("UPDATE goals SET target_date=? WHERE id=?",
                                (iso, gid))
        except Exception:
            pass
        # Additive migration: habits.at_time -- GATE-27 S1. See the schema
        # comment: the banner asked for a time the app could not store.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(habits)").fetchall()}
            if "at_time" not in have:
                con.execute("ALTER TABLE habits ADD COLUMN at_time "
                            "TEXT NOT NULL DEFAULT ''")
            # Additive migration: habits.retired_on -- GATE-23 S1. See the
            # schema comment: a habit had no way to end, so abandoned ones
            # kept accruing red cells forever.
            if "retired_on" not in have:
                con.execute("ALTER TABLE habits ADD COLUMN retired_on "
                            "TEXT NOT NULL DEFAULT ''")
        except sqlite3.Error:
            pass
        # Additive migration: habit_marks.status -- GATE-23 S1 / GATE-27 S2.
        # DEFAULT 'done' is load-bearing: every existing row was written by a
        # completion click, and the whole point of this column is that the
        # app must stop inferring failure from silence. Backfilling anything
        # else would be inventing the very data the defect invented (Law 5).
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(habit_marks)").fetchall()}
            if "status" not in have:
                con.execute("ALTER TABLE habit_marks ADD COLUMN status "
                            "TEXT NOT NULL DEFAULT 'done'")
        except sqlite3.Error:
            pass
        # Additive migration: wheel_of_life.environment -- REQ-HOME-01, the
        # eighth spoke. NULL for every pre-existing snapshot: see the schema
        # comment for why this one does not default to 5 like the other seven.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(wheel_of_life)").fetchall()}
            if "environment" not in have:
                con.execute("ALTER TABLE wheel_of_life ADD COLUMN "
                            "environment INTEGER DEFAULT NULL")
        except sqlite3.Error:
            pass
        # Additive migration: planner_tasks.goal_id -- GATE-30 G3 / Law 8.
        # The add-to-calendar duplicate guard compared a COMPOSED DISPLAY
        # TITLE ("<goal>: <first step>"). That string grows the moment the
        # plan-of-action field is filled in, so the second click found no
        # match and filed a second row for the same goal on the same day.
        # The guard was never broken -- it was keyed on a value that moves.
        # DEFAULT NULL on purpose: the 150+ rows already in the planner were
        # never filed by a goal, and giving them a parent they never had
        # would be inventing data (Law 5).
        # W-05a (2026-12-11). This block used to run WITHOUT a rollback
        # boundary: the detach below ran, and if the index statement then
        # failed, the `except` logged it and execution fell through to
        # `con.commit()` further down -- which made the DETACH DURABLE
        # with NO uniqueness rule. Links already removed, nothing stopping
        # the next duplicate: a state neither version of this file
        # intended.
        #
        # That is the W-04 lesson in reverse, in the same sprint that
        # fixed it. Law 11, ninth occurrence.
        #
        # SAVEPOINT, not BEGIN: `connect()` leaves isolation_level at ''
        # so the first write already opened a transaction, and a nested
        # BEGIN raises "cannot start a transaction within a transaction"
        # (measured). And ROLLBACK TO, never a bare ROLLBACK -- a bare
        # one would discard every migration opened since `connect()`,
        # including the column add below.
        #
        # The savepoint opens BEFORE the first detach. One opened after
        # that UPDATE could not put the link back.
        _planner_sp = False
        try:
            con.execute("SAVEPOINT planner_upgrade")
            _planner_sp = True
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(planner_tasks)").fetchall()}
            if "goal_id" not in have:
                con.execute("ALTER TABLE planner_tasks ADD COLUMN goal_id "
                            "INTEGER DEFAULT NULL")
            # Unconditional: the column is guaranteed by this point on both
            # the fresh and the migrated path, and IF NOT EXISTS makes a
            # second call free.
            con.execute("CREATE INDEX IF NOT EXISTS idx_planner_goal_day "
                        "ON planner_tasks(goal_id, day)")

            # ---- W-05 (2026-12-11): make the (goal_id, day) invariant
            # REAL rather than advisory.
            #
            # `_planner_insert_task` enforced "one row per goal per day"
            # with a SELECT followed by an INSERT. That is check-then-act
            # (time-of-check to time-of-use), and Codex ran two
            # connections through it: BOTH passed the check and BOTH
            # inserted. An invariant enforced in application code between
            # two connections is not enforced -- it belongs in the
            # schema, where the database holds it.
            #
            # WHY HERE and not in the CREATE script: a unique index in the
            # main script runs BEFORE the ALTER above on an old database,
            # where planner_tasks has no goal_id column at all, and the
            # whole migration aborts. The note at the top of this file
            # already warns about that for the plain index. Grok's review
            # caught that I had not carried the warning across.
            #
            # The partial predicate states the intent: manual tasks carry
            # goal_id = NULL and MANY may legitimately share one day.
            # SQLite already treats NULLs as distinct in a unique index,
            # so the predicate is not what protects them -- it is what
            # tells the next reader that they are meant to be protected.
            _dupes = con.execute(
                "SELECT goal_id, day, COUNT(*) FROM planner_tasks "
                "WHERE goal_id IS NOT NULL "
                "GROUP BY goal_id, day HAVING COUNT(*) > 1").fetchall()
            for _gid, _day, _n in _dupes:
                # KEEP the most recently updated row, not the lowest id.
                # Grok's correction, and the reasoning is sound: these
                # duplicates were filed LATER, usually because the plan
                # text changed, so the older row is the stale one.
                _rows = con.execute(
                    "SELECT id, title FROM planner_tasks "
                    "WHERE goal_id=? AND day=? "
                    "ORDER BY updated_at DESC, id DESC",
                    (_gid, _day)).fetchall()
                for _rid, _rtitle in _rows[1:]:
                    # DETACHED, NEVER DELETED. The task survives on that
                    # day as an unlinked one, so nothing the owner meant
                    # to do disappears -- only the goal link goes. Logged
                    # with everything needed to reverse it by hand.
                    print(f"[lyceum.db] W-05 detach: planner row {_rid} "
                          f"day={_day} goal_id={_gid} title={_rtitle!r} "
                          "— goal link removed, task KEPT on that day as "
                          "an unlinked task", file=sys.stderr)
                    con.execute(
                        "UPDATE planner_tasks SET goal_id=NULL WHERE id=?",
                        (_rid,))
            if _dupes:
                print(f"[lyceum.db] W-05: detached "
                      f"{sum(n - 1 for _g, _d, n in _dupes)} duplicate "
                      f"planner row(s) across {len(_dupes)} goal/day "
                      "group(s); deleted 0", file=sys.stderr)
            con.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_planner_goal_day "
                "ON planner_tasks(goal_id, day) "
                "WHERE goal_id IS NOT NULL")
            # Read the rule back INSIDE the boundary. If it is not the
            # rule we asked for, this is a failure and the detach goes
            # back with it.
            if not verify_planner_unique_rule(con):
                raise sqlite3.Error(
                    "ux_planner_goal_day is absent or does not match "
                    "(unique, (goal_id, day), WHERE goal_id IS NOT NULL)")
            con.execute("RELEASE planner_upgrade")
            _planner_sp = False
        except sqlite3.Error as e:
            # W-05: this was a bare `pass`. A failure here now leaves a
            # trace, because a migration that silently does not happen is
            # the hardest kind to find later.
            #
            # W-05a: and it now UNDOES the detach, so the owner's goal
            # links are exactly as they were before this attempt.
            if _planner_sp:
                try:
                    con.execute("ROLLBACK TO planner_upgrade")
                    con.execute("RELEASE planner_upgrade")
                except sqlite3.Error as e2:
                    print(f"[lyceum.db] planner_tasks migration: could NOT "
                          f"roll back — {e2}", file=sys.stderr)
            print(f"[lyceum.db] planner_tasks migration FAILED, rolled "
                  f"back, goal links unchanged: {e}", file=sys.stderr)
        # Additive migration: V2MOM if-then plan line (implementation
        # intentions — Gollwitzer & Sheeran 2006). Optional, never required.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(v2mom_goals)").fetchall()}
            if "if_then" not in have:
                con.execute("ALTER TABLE v2mom_goals ADD COLUMN if_then "
                            "TEXT NOT NULL DEFAULT ''")
        except sqlite3.Error:
            pass
        # Additive migration: Batch 17 (#6) consolidate Compass's two unique
        # fields (if_then, measurement) directly onto `goals` so Vision/Why/
        # Methods/Obstacles are never asked twice.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(goals)").fetchall()}
            if "if_then" not in have:
                con.execute("ALTER TABLE goals ADD COLUMN if_then "
                            "TEXT NOT NULL DEFAULT ''")
            if "measurement" not in have:
                con.execute("ALTER TABLE goals ADD COLUMN measurement "
                            "TEXT NOT NULL DEFAULT ''")
        except sqlite3.Error:
            pass
        # Additive migration: prompt_library.archived_at — entries archive,
        # never delete (owner QA find 2026-07-20). NULL = active.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(prompt_library)").fetchall()}
            if "archived_at" not in have:
                con.execute("ALTER TABLE prompt_library "
                            "ADD COLUMN archived_at TEXT")
        except sqlite3.Error:
            pass
        # Additive migration: topics.parent_id — QA-06, decided by the
        # owner 2026-12-03. He described the list as "the main topic and a
        # subtopic"; the table had no parent, so the two rows were
        # siblings and nothing in the schema expressed containment. He was
        # about to build a filing habit on a hierarchy that did not exist,
        # and filing habits are expensive to undo once there are hundreds
        # of rows -- which is why this was put to him as an architect's
        # call rather than guessed at.
        #
        # NULL parent_id means a top-level topic, so every existing row
        # stays exactly what it was. No backfill, no default to fight.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(topics)").fetchall()}
            if "parent_id" not in have:
                con.execute("ALTER TABLE topics ADD COLUMN parent_id INTEGER")
        except sqlite3.Error:
            pass
        # Data migration: quadrant key 'eliminate' -> 'later'.
        #
        # QA sweep 2026-12, Assistant-Notes §5, decided by the owner
        # 2026-12-03: OPTION (a) -- keep the gentler screen label
        # "⏳ Do Later" and rename the stored key to match it.
        #
        # Why (a) and not (b) or (c): Eisenhower's fourth quadrant DELETES
        # the task; "Do Later" DEFERS it. Those are different decisions
        # and the app had one of each -- the key said eliminate, the
        # screen said defer. The owner twice described his own matrix as
        # "do now, defer, schedule, delegate", and the foreman corrected
        # him off the schema; the correction was wrong and he was reading
        # the label accurately. The schema was the thing out of step, so
        # the schema moved.
        #
        # Idempotent by WHERE clause. The eisenhower row is a PRIMARY KEY,
        # so if a 'later' row somehow already exists the rename would
        # collide -- in that case the stale 'eliminate' row is dropped
        # instead, and only when it is empty, so no body is ever
        # destroyed by a migration.
        try:
            tabs = {r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            if "eisenhower" in tabs:
                _has_later = con.execute(
                    "SELECT COUNT(*) FROM eisenhower WHERE quadrant='later'"
                ).fetchone()[0]
                if _has_later:
                    con.execute(
                        "DELETE FROM eisenhower WHERE quadrant='eliminate' "
                        "AND COALESCE(TRIM(body),'')=''")
                else:
                    con.execute("UPDATE eisenhower SET quadrant='later' "
                                "WHERE quadrant='eliminate'")
            if "matrix_task_log" in tabs:
                # The completion history. These rows feed the scoreboard's
                # `best` figure, so losing them would silently change a
                # number the owner reads.
                con.execute("UPDATE matrix_task_log SET quadrant='later' "
                            "WHERE quadrant='eliminate'")
        except sqlite3.Error:
            pass
        # Active planner rows hide when archived_at is set. The row stays.
        try:
            have = {r[1] for r in con.execute(
                "PRAGMA table_info(planner_tasks)").fetchall()}
            if "archived_at" not in have:
                con.execute("ALTER TABLE planner_tasks "
                            "ADD COLUMN archived_at TEXT DEFAULT NULL")
        except sqlite3.Error:
            pass
        con.commit()
        # W-05a: the ONE place the goal-link gate opens. After the owning
        # transaction has committed -- `RELEASE` of a savepoint does not
        # commit anything, so durability is here and not above -- and only
        # if the installed rule still reads back correctly.
        global _PLANNER_GOAL_LINK_OK
        _PLANNER_GOAL_LINK_OK = verify_planner_unique_rule(con)
        if not _PLANNER_GOAL_LINK_OK:
            print("[lyceum.db] goal-linked planner writes are REFUSED for "
                  "this run: the (goal, day) uniqueness rule is not "
                  "installed. Manual planner tasks are unaffected.",
                  file=sys.stderr)
        # QA-19: cognitive-load tiers renamed off colour words.
        # GREEN/YELLOW/RED -> HEAVY/MEDIUM/LIGHT, meaning preserved
        # exactly (GREEN was the HARDEST tier, so GREEN becomes HEAVY).
        # Its own function because it REBUILDS two tables, and a table
        # rebuild does not belong inlined in a list of ALTERs.
        _migrate_zone_vocabulary(con)
        # GATE-07: cut the inheritance chain. After the vocabulary
        # rebuild, so both table rebuilds happen in one pass.
        _migrate_goal_checkin_integrity(con)
        con.close()
    except sqlite3.Error as e:
        print(f"[lyceum.db] DB init error: {e}", file=sys.stderr)
    # Best-effort: drop a consistent, frozen backup into the synced folder so the
    # user keeps an OneDrive copy without the live file ever being sync-contended.
    try:
        db_location.snapshot(STUDY_DB,
                             os.path.join(db_location.backup_dir(STUDY_DIR), "study.db"))
    except Exception:
        pass


def _migrate_goal_checkin_integrity(con) -> None:
    """GATE-07: stop a new goal inheriting a deleted goal's history.

    Three links, all of which must be cut:

    1. `goal_checkins` had no FOREIGN KEY and no cascade, so deleting a
       goal left its check-ins behind.
    2. `id INTEGER PRIMARY KEY` is the rowid and SQLite REUSES it when
       the highest row goes, so a new goal can be born on a dead goal's
       number.
    3. Nothing noticed, so the graph, the progress figure and the
       accountability maths read a stranger's data as the owner's own.

    Its own function because it REBUILDS two tables and because it
    DELETES the owner's rows -- that does not belong inlined in a list
    of ALTERs. Per shop law the removal names what goes: every deleted
    row is written to a dated export beside the database BEFORE the
    delete runs, so nothing is lost and the decision is reversible.

    Idempotent: once both tables carry their constraints it returns at
    the first check and touches nothing.
    """
    try:
        ck_sql = con.execute(
            "SELECT sql FROM sqlite_master WHERE name='goal_checkins'"
        ).fetchone()
        g_sql = con.execute(
            "SELECT sql FROM sqlite_master WHERE name='goals'").fetchone()
    except sqlite3.Error:
        return
    if not ck_sql or not g_sql:
        return                                  # fresh DB: schema is right
    has_fk = "REFERENCES goals" in (ck_sql[0] or "")
    has_autoinc = "AUTOINCREMENT" in (g_sql[0] or "")
    if has_fk and has_autoinc:
        return                                  # already migrated

    try:
        goals = {r[0]: r[1] for r in
                 con.execute("SELECT id, created_at FROM goals")}
        rows = con.execute(
            "SELECT id, goal_id, value, logged_at FROM goal_checkins "
            "ORDER BY id").fetchall()
    except sqlite3.Error:
        return

    gone = goal_history.removable(rows, goals)
    if gone:
        # Write the export FIRST. If this fails, nothing is deleted.
        try:
            stamp = datetime.date.today().isoformat()
            out = os.path.join(os.path.dirname(STUDY_DB) or ".",
                               f"removed_goal_checkins_{stamp}.md")
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(chr(10).join(
                    goal_history.export_lines(rows, goals)) + chr(10))
            print(f"[lyceum.db] GATE-07: {len(gone)} false check-ins "
                  f"exported to {out}", file=sys.stderr)
        except OSError as e:
            print(f"[lyceum.db] GATE-07 ABORTED -- could not write the "
                  f"export ({e}); no rows deleted", file=sys.stderr)
            return

    try:
        con.execute("PRAGMA foreign_keys=OFF")
        con.execute("BEGIN")
        if gone:
            con.executemany("DELETE FROM goal_checkins WHERE id=?",
                            [(r[0],) for r in gone])
        _rebuild_with_constraints(con)
        con.execute("COMMIT")
    except sqlite3.Error as e:
        try:
            con.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        print(f"[lyceum.db] GATE-07 migration rolled back: {e}",
              file=sys.stderr)
        return
    finally:
        try:
            con.execute("PRAGMA foreign_keys=ON")
        except sqlite3.Error:
            pass

    bad = con.execute("PRAGMA foreign_key_check").fetchall()
    if bad:
        print(f"[lyceum.db] GATE-07: {len(bad)} rows still violate the "
              f"new key -- investigate before trusting the graphs",
              file=sys.stderr)


def _rebuild_with_constraints(con) -> None:
    """Rebuild `goals` with AUTOINCREMENT and `goal_checkins` with the
    cascade, preserving every column and every row.

    Columns are read from the live table rather than assumed: `goals`
    has been ALTERed twice (``baseline``, ``target_level``) and a
    hard-coded column list would silently drop them.
    """
    for table, pk_decl, extra in (
            ("goals", "id INTEGER PRIMARY KEY AUTOINCREMENT", ""),
            ("goal_checkins", "id INTEGER PRIMARY KEY",
             ", FOREIGN KEY (goal_id) REFERENCES goals(id) "
             "ON DELETE CASCADE")):
        info = con.execute(f"PRAGMA table_info({table})").fetchall()
        if not info:
            continue
        cols = [r[1] for r in info]
        defs = []
        for cid, name, ctype, notnull, dflt, pk in info:
            if pk:
                defs.append(pk_decl)
                continue
            piece = f"{name} {ctype or 'TEXT'}"
            if notnull:
                piece += " NOT NULL"
            if dflt is not None:
                piece += f" DEFAULT {dflt}"
            defs.append(piece)
        tmp = f"{table}__gate07"
        before = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        collist = ", ".join(cols)
        con.execute(f"DROP TABLE IF EXISTS {tmp}")
        con.execute(f"CREATE TABLE {tmp} ({', '.join(defs)}{extra})")
        con.execute(f"INSERT INTO {tmp} ({collist}) "
                    f"SELECT {collist} FROM {table}")
        after = con.execute(f"SELECT COUNT(*) FROM {tmp}").fetchone()[0]
        if after != before:
            raise sqlite3.Error(
                f"{table}: copied {after} of {before} rows; rolling back "
                "rather than dropping the original")
        con.execute(f"DROP TABLE {table}")
        con.execute(f"ALTER TABLE {tmp} RENAME TO {table}")


def _migrate_zone_vocabulary(con) -> None:
    """QA-19: rename the cognitive-load tiers off colour words.

    GREEN/YELLOW/RED -> HEAVY/MEDIUM/LIGHT. Meaning is preserved exactly:
    GREEN was the HARDEST tier (load 7-10), so GREEN becomes HEAVY. The
    collision this ends is that the Priority Matrix uses GREEN for
    "Do Now" and RED for "Delegate" -- green meant "go" on one tab and
    "hardest" on another.

    Two tables store a tier behind a CHECK constraint, and SQLite cannot
    ALTER a CHECK, so each must be REBUILT. That is the most invasive
    thing in this migration file, so it is written to be boring:

    * **Guarded.** It runs only while the old CHECK text is still in
      `sqlite_master`. Once rebuilt the guard is false and this is a
      no-op forever -- which is also what makes it idempotent.
    * **Column-driven.** Columns are read from `PRAGMA table_info` and
      copied by NAME, so a table that has gained a column elsewhere is
      not silently truncated to the shape this function was written
      against.
    * **One transaction per table**, so a failure leaves the original in
      place rather than half a table.
    * **Mapping from one source.** The CASE expression comes from
      `lyceum.zones.sql_case()`, the same place the Python read path
      uses, because a second copy of a mapping is the copy that drifts.
    * **Row count asserted** before the old table is dropped. If the
      copy did not bring everything, it raises and the transaction rolls
      back with the original untouched.

    `memory_cards` is referenced by `memory_review_log.card_id`. The
    rebuild preserves `card_id` values exactly and runs with foreign
    keys off, so those references stay valid; `integrity_check` is run
    afterwards to prove it rather than assume it.
    """
    from lyceum import zones

    def needs_rebuild(table: str) -> bool:
        row = con.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table,)).fetchone()
        if not row or not row[0]:
            return False
        return "'GREEN'" in row[0]

    for table in ("grid_cards", "memory_cards"):
        if not needs_rebuild(table):
            continue
        try:
            create_sql = con.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                (table,)).fetchone()[0]
            # The new table differs from the old ONLY in the tier
            # vocabulary, so it is built by rewriting the stored CREATE
            # rather than by retyping the schema -- a retyped schema
            # drops whatever the original had that this function did not
            # know about.
            new_sql = (create_sql
                       .replace("'GREEN','YELLOW','RED'",
                                "'LIGHT','MEDIUM','HEAVY'")
                       .replace("DEFAULT 'GREEN'", "DEFAULT 'HEAVY'"))
            tmp = f"{table}__qa19_new"
            new_sql = new_sql.replace(f"CREATE TABLE {table}",
                                      f"CREATE TABLE {tmp}", 1)
            new_sql = new_sql.replace(f'CREATE TABLE "{table}"',
                                      f"CREATE TABLE {tmp}", 1)
            if tmp not in new_sql:
                continue                      # unrecognised shape: leave it
            cols = [r[1] for r in con.execute(
                f"PRAGMA table_info({table})")]
            if "zone" not in cols:
                continue
            before = con.execute(
                f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            picked = ", ".join(
                (zones.sql_case("zone") + " AS zone") if c == "zone" else c
                for c in cols)
            collist = ", ".join(cols)

            con.execute("PRAGMA foreign_keys=OFF")
            con.execute("BEGIN")
            con.execute(f"DROP TABLE IF EXISTS {tmp}")
            con.execute(new_sql)
            con.execute(f"INSERT INTO {tmp} ({collist}) "
                        f"SELECT {picked} FROM {table}")
            after = con.execute(
                f"SELECT COUNT(*) FROM {tmp}").fetchone()[0]
            if after != before:
                raise sqlite3.Error(
                    f"{table}: copied {after} of {before} rows; "
                    "rolling back rather than dropping the original")
            con.execute(f"DROP TABLE {table}")
            con.execute(f"ALTER TABLE {tmp} RENAME TO {table}")
            con.execute("COMMIT")
            # Indexes named on the old table went with it. Re-running the
            # schema restores them, since every index is IF NOT EXISTS.
            try:
                con.executescript(STUDY_SCHEMA)
                con.executescript(grid_cards.GRID_SCHEMA)
                con.commit()
            except sqlite3.Error:
                pass
            bad = con.execute("PRAGMA foreign_key_check").fetchall()
            if bad:
                print(f"[lyceum.db] QA-19 {table}: foreign_key_check "
                      f"reported {len(bad)} row(s)", file=sys.stderr)
        except sqlite3.Error as e:
            try:
                con.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            print(f"[lyceum.db] QA-19 zone migration skipped for "
                  f"{table}: {e}", file=sys.stderr)
        finally:
            try:
                con.execute("PRAGMA foreign_keys=ON")
            except sqlite3.Error:
                pass


def connect() -> sqlite3.Connection:
    """Return a fresh connection. Each caller closes it after use."""
    con = sqlite3.connect(STUDY_DB)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def db_query(sql: str, params: tuple = ()) -> list[tuple]:
    con = connect()
    try:
        return con.execute(sql, params).fetchall()
    finally:
        con.close()


def db_exec(sql: str, params: tuple = ()) -> int:
    """Execute a write; return the last inserted rowid (or 0)."""
    con = connect()
    try:
        cur = con.execute(sql, params)
        con.commit()
        return cur.lastrowid or 0
    finally:
        con.close()


@contextlib.contextmanager
def transaction():
    """One atomic unit of work — ACID's 'A' (Atomicity).

    Use for any logical operation made of MORE THAN ONE statement that must
    all succeed or all fail together (e.g. delete a parent row and its child
    rows, or wipe-and-reinsert a set). Within the block, run statements on the
    yielded connection::

        with transaction() as con:
            con.execute("DELETE FROM child  WHERE parent_id=?", (pid,))
            con.execute("DELETE FROM parent WHERE id=?",        (pid,))

    sqlite3's connection context manager commits on a clean exit and issues a
    ROLLBACK if the block raises, so a crash partway through leaves the database
    exactly as it was — no orphaned or half-written rows. The connection is
    always closed afterward.
    """
    con = connect()
    try:
        with con:          # commit on success; ROLLBACK on any exception
            yield con
    finally:
        con.close()

# ── note cards on the A1 grid ────────────────────────────────────────────
# Rules live in lyceum/grid_cards.py. These move dicts in and out and decide
# nothing: a reader asking what a cell MEANS goes to the kernel, a reader
# asking where it is STORED stays here.
#
# Not memory_cards. Those are FSRS flashcards — scheduled, reviewed, due.
# These are filing: a place to put a thought so it can be found again by a
# coordinate. A grid card is never scheduled and never becomes due.

_GRID_COLS = "cell, title, body, zone, load, created_at, updated_at"


def _grid_row(row) -> dict:
    """One sqlite tuple as the dict the kernel expects."""
    return dict(zip(_GRID_COLS.replace(" ", "").split(","), row))


def save_grid_card(card: dict) -> str:
    """Write a card. The cell is UNIQUE, so this replaces by address.

    Two cards at H5 would make "go to H5" ambiguous, which defeats the
    whole point of an address — so the address, not a row id, is what
    identity means here.
    """
    db_exec(
        f"INSERT INTO grid_cards ({_GRID_COLS}) VALUES (?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(cell) DO UPDATE SET "
        "title=excluded.title, body=excluded.body, zone=excluded.zone, "
        "load=excluded.load, updated_at=excluded.updated_at",
        (card["cell"], card["title"], card.get("body", ""), card["zone"],
         card.get("load"), card["created_at"], card.get("updated_at")),
    )
    return card["cell"]


def grid_cards_all() -> list[dict]:
    """Every card. Order is the caller's business — the owner has two
    reading directions and the store must not pick one for him."""
    return [_grid_row(r) for r in
            db_query(f"SELECT {_GRID_COLS} FROM grid_cards")]


def grid_card_at(cell: str):
    """One card by address, or None."""
    rows = db_query(f"SELECT {_GRID_COLS} FROM grid_cards WHERE cell = ?",
                    (str(cell).upper(),))
    return _grid_row(rows[0]) if rows else None


def save_grid_link(link: dict) -> int:
    """Join two cards. Append-only; a link is a fact about a moment."""
    return db_exec(
        "INSERT INTO grid_card_links (src, dst, relation) VALUES (?, ?, ?)",
        (link["src"], link["dst"], link["relation"]),
    )


def grid_links(cell: str | None = None) -> list[dict]:
    """Links, optionally only those touching one card."""
    sql = "SELECT src, dst, relation FROM grid_card_links"
    params: tuple = ()
    if cell is not None:
        sql += " WHERE src = ? OR dst = ?"
        up = str(cell).upper()
        params = (up, up)
    sql += " ORDER BY id"
    return [{"src": r[0], "dst": r[1], "relation": r[2]}
            for r in db_query(sql, params)]
