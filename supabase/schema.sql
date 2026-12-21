-- Plataforma de avaliacao de provas e simulados
-- Rode este arquivo inteiro no SQL Editor do Supabase (projeto qrsyzvbwgrysrzqlmeqd).
-- Seguro para rodar mais de uma vez.

create extension if not exists pgcrypto;

-- ============ Catalogo (provas, questoes, edital) ============

create table if not exists public.provas (
  id uuid primary key default gen_random_uuid(),
  codigo text unique not null,
  banca text not null default 'Cesgranrio',
  orgao text not null,
  cargo text not null,
  ano int not null,
  nome text not null,
  tipo_questao text not null default 'abcde' check (tipo_questao in ('abcde','ce')),
  total_questoes int not null,
  gabarito_oficial boolean not null default false,
  fonte text,
  criado_em timestamptz not null default now()
);

create table if not exists public.questoes (
  id uuid primary key default gen_random_uuid(),
  prova_id uuid not null references public.provas(id) on delete cascade,
  numero int not null,
  bloco text not null,
  disciplina text not null,
  assunto text not null,
  gabarito text check (gabarito in ('A','B','C','D','E','ANULADA')),
  gabarito_confirmado boolean not null default true,
  enunciado text,
  unique (prova_id, numero)
);
create index if not exists questoes_prova_idx on public.questoes(prova_id);

-- Conteudo programatico de cada edital (para cruzar com os erros)
create table if not exists public.edital_topicos (
  id uuid primary key default gen_random_uuid(),
  edital text not null,
  bloco text not null,
  disciplina text not null,
  assunto text not null,
  unique (edital, disciplina, assunto)
);

-- ============ Dados do usuario ============

create table if not exists public.tentativas (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  prova_id uuid not null references public.provas(id) on delete cascade,
  modo text not null default 'cronometro' check (modo in ('cronometro','manual','importado')),
  iniciada_em timestamptz not null,
  finalizada_em timestamptz,
  observacao text,
  criado_em timestamptz not null default now(),
  check (finalizada_em is null or finalizada_em >= iniciada_em)
);
create index if not exists tentativas_user_idx on public.tentativas(user_id, iniciada_em desc);

create table if not exists public.respostas (
  id uuid primary key default gen_random_uuid(),
  tentativa_id uuid not null references public.tentativas(id) on delete cascade,
  questao_id uuid not null references public.questoes(id) on delete cascade,
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  resposta text check (resposta in ('A','B','C','D','E')),
  unique (tentativa_id, questao_id)
);
create index if not exists respostas_tentativa_idx on public.respostas(tentativa_id);

-- ============ Seguranca (RLS) ============

alter table public.provas enable row level security;
alter table public.questoes enable row level security;
alter table public.edital_topicos enable row level security;
alter table public.tentativas enable row level security;
alter table public.respostas enable row level security;

do $$
declare t text;
begin
  foreach t in array array['provas','questoes','edital_topicos'] loop
    execute format('drop policy if exists "catalogo_select" on public.%I', t);
    execute format('create policy "catalogo_select" on public.%I for select to authenticated using (true)', t);
  end loop;
end $$;

drop policy if exists "tentativas_dono" on public.tentativas;
create policy "tentativas_dono" on public.tentativas
  for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());

drop policy if exists "respostas_dono" on public.respostas;
create policy "respostas_dono" on public.respostas
  for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());

-- ============ Views de correcao e analise ============

create or replace view public.v_correcao with (security_invoker = true) as
select
  r.tentativa_id, t.user_id, t.prova_id, t.iniciada_em,
  q.id as questao_id, q.numero, q.bloco, q.disciplina, q.assunto,
  r.resposta, q.gabarito, q.gabarito_confirmado,
  case
    when q.gabarito is null then 'sem_gabarito'
    when q.gabarito = 'ANULADA' then 'anulada'
    when r.resposta is null then 'branco'
    when r.resposta = q.gabarito then 'acerto'
    else 'erro'
  end as resultado
from public.respostas r
join public.tentativas t on t.id = r.tentativa_id
join public.questoes q on q.id = r.questao_id;

create or replace view public.v_tentativas_resumo with (security_invoker = true) as
select
  t.id as tentativa_id, t.user_id, t.prova_id, p.nome as prova, p.ano,
  t.modo, t.iniciada_em, t.finalizada_em,
  round(extract(epoch from (t.finalizada_em - t.iniciada_em)) / 60.0, 1) as duracao_min,
  count(*) filter (where c.resultado = 'acerto') as acertos,
  count(*) filter (where c.resultado = 'erro') as erros,
  count(*) filter (where c.resultado = 'branco') as brancos,
  count(*) filter (where c.resultado in ('acerto','erro','branco')) as validas,
  round(100.0 * count(*) filter (where c.resultado = 'acerto')
        / nullif(count(*) filter (where c.resultado in ('acerto','erro','branco')), 0), 1) as percentual
from public.tentativas t
join public.provas p on p.id = t.prova_id
left join public.v_correcao c on c.tentativa_id = t.id
group by t.id, p.nome, p.ano;

create or replace view public.v_desempenho_assunto with (security_invoker = true) as
select
  c.user_id, c.bloco, c.disciplina, c.assunto,
  count(*) filter (where c.resultado in ('acerto','erro','branco')) as total,
  count(*) filter (where c.resultado = 'acerto') as acertos,
  count(*) filter (where c.resultado = 'erro') as erros,
  count(*) filter (where c.resultado = 'branco') as brancos,
  round(100.0 * count(*) filter (where c.resultado = 'acerto')
        / nullif(count(*) filter (where c.resultado in ('acerto','erro','branco')), 0), 1) as percentual
from public.v_correcao c
group by c.user_id, c.bloco, c.disciplina, c.assunto;

grant select on public.v_correcao, public.v_tentativas_resumo, public.v_desempenho_assunto to authenticated;
