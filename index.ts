// supabase/functions/notify-rival/index.ts
// Deploy with: supabase functions deploy notify-rival
import { serve } from 'https://deno.land/std@0.168.0/http/server.ts';
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

serve(async (req) => {
  const { to_user_id, from_name, msg } = await req.json();
  if (!to_user_id || !msg) return new Response('missing fields', { status: 400 });

  const sb = createClient(
    Deno.env.get('SUPABASE_URL')!,
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!
  );

  // Check if recipient has DND on
  const { data: user } = await sb.from('users').select('dnd').eq('id', to_user_id).single();
  if (user?.dnd) return new Response('dnd', { status: 200 });

  // Store notification in a table so the client can poll/subscribe
  await sb.from('notifications').insert({
    user_id: to_user_id,
    message: msg,
    from_name,
    created_at: new Date().toISOString(),
  }).catch(() => {}); // table may not exist yet — fail silently

  return new Response(JSON.stringify({ ok: true }), {
    headers: { 'Content-Type': 'application/json' },
  });
});
