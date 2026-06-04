// db.js — Supabase data layer
// Replace these two values after creating your Supabase project
export const SUPABASE_URL = 'https://lbxdbbprpsgsgvrtwvji.supabase.co';
export const SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImxieGRiYnBycHNnc2d2cnR3dmppIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODA1OTY4MzgsImV4cCI6MjA5NjE3MjgzOH0.NqeAP7gkQYLxoJ4w5DdPg52OrkBXhHgtjJSnrO_UUMA';

import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';
export const sb = createClient(SUPABASE_URL, SUPABASE_KEY);

// ── Auth-style: users are identified by a UUID stored in localStorage
// (no password needed — share by invite code)
export function localUserId() {
  let id = localStorage.getItem('ishaan_uid');
  if (!id) { id = crypto.randomUUID(); localStorage.setItem('ishaan_uid', id); }
  return id;
}

// ── User ─────────────────────────────────────────────────────────────────────
export async function getUser(id) {
  const { data } = await sb.from('users').select('*').eq('id', id).single();
  return data;
}

export async function createUser(id, name) {
  const { data } = await sb.from('users').insert({ id, name }).select().single();
  return data;
}

export async function updateUser(id, patch) {
  await sb.from('users').update(patch).eq('id', id);
}

export async function getUserByInvite(code) {
  const { data } = await sb.from('users').select('*').eq('invite_code', code).single();
  return data;
}

// ── Link two users as rivals ──────────────────────────────────────────────────
export async function linkRivals(userId, rivalId) {
  await sb.from('users').update({ rival_id: rivalId, rival_type: 'real' }).eq('id', userId);
  await sb.from('users').update({ rival_id: userId,  rival_type: 'real' }).eq('id', rivalId);
  // upsert rivalry record
  const [u1, u2] = [userId, rivalId].sort();
  await sb.from('rivalry').upsert({ user1_id: u1, user2_id: u2 }, { onConflict: 'user1_id,user2_id' });
}

// ── Daily score ───────────────────────────────────────────────────────────────
export async function getDayScore(userId, date) {
  const { data } = await sb.from('daily_scores')
    .select('*').eq('user_id', userId).eq('date', date).single();
  return data;
}

export async function upsertDayScore(userId, date, patch) {
  const existing = await getDayScore(userId, date);
  if (existing) {
    await sb.from('daily_scores').update(patch).eq('user_id', userId).eq('date', date);
  } else {
    await sb.from('daily_scores').insert({ user_id: userId, date, ...patch });
  }
}

// ── Rivalry record ────────────────────────────────────────────────────────────
export async function getRivalry(userId, rivalId) {
  const [u1, u2] = [userId, rivalId].sort();
  const { data } = await sb.from('rivalry').select('*')
    .eq('user1_id', u1).eq('user2_id', u2).single();
  return data;
}

export async function recordDayResult(userId, rivalId, result) {
  // result: 'win' | 'loss' | 'draw'
  const [u1, u2] = [userId, rivalId].sort();
  const rec = await getRivalry(userId, rivalId);
  if (!rec) return;
  const isUser1 = userId === u1;
  const patch = {};
  if (result === 'draw') patch.draws = (rec.draws||0) + 1;
  else if (result === 'win')  patch[isUser1 ? 'wins_user1' : 'wins_user2'] = ((isUser1 ? rec.wins_user1 : rec.wins_user2)||0) + 1;
  else                        patch[isUser1 ? 'wins_user2' : 'wins_user1'] = ((isUser1 ? rec.wins_user2 : rec.wins_user1)||0) + 1;
  patch.updated_at = new Date().toISOString();
  await sb.from('rivalry').update(patch).eq('user1_id', u1).eq('user2_id', u2);
}

// ── Real-time subscription to rival's daily score ────────────────────────────
export function subscribeToRival(rivalId, date, callback) {
  return sb.channel('rival-score')
    .on('postgres_changes', {
      event: '*', schema: 'public', table: 'daily_scores',
      filter: `user_id=eq.${rivalId}`
    }, payload => {
      if (payload.new?.date === date) callback(payload.new);
    })
    .subscribe();
}

// ── Last 7 days scores for a user ─────────────────────────────────────────────
export async function getWeekScores(userId) {
  const d = new Date(); d.setDate(d.getDate()-6);
  const from = d.toISOString().slice(0,10);
  const { data } = await sb.from('daily_scores')
    .select('date,score_pct,habits_done,tasks_done,xp_earned')
    .eq('user_id', userId)
    .gte('date', from)
    .order('date');
  return data || [];
}
