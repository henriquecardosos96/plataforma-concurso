# Plataforma de Estudos – Provas e Simulados

Web app leve (HTML + JS) para corrigir provas e simulados da Cesgranrio, registrar data e horários, e acompanhar a evolução. Dados no Supabase (projeto `plataforma-concurso`).

## O que faz
- Compara o que foi marcado com o gabarito e mostra acerto, erro e branco por questão.
- Registra data, hora de início e hora de fim (cronômetro, lançamento manual ou CSV).
- Painel: desempenho geral, última prova, volume de estudo, melhor e pior disciplina, evolução por prova e por bloco.
- Erros × conteúdo: assuntos fracos, erros por disciplina e cobertura do edital.
- Funciona sem login em modo local (dados só no navegador) ou com conta Supabase.

## Estrutura
- `docs/index.html` – o app inteiro (usa supabase-js e Chart.js por CDN).
- `docs/catalogo.json` – catálogo para o modo local.
- `supabase/schema.sql` – tabelas, RLS e views (já aplicado no projeto).
- `supabase/seed_prova47.sql` – Transpetro 2026.4, Prova 47, com gabarito oficial.
- `tools/build_data.py` – gera o catálogo e o seed.

## Modelo de dados
`provas` → `questoes` (disciplina, assunto, gabarito) · `edital_topicos` · `tentativas` (início, fim, modo) → `respostas`.
Catálogo é leitura para usuários logados. `tentativas` e `respostas` só o dono lê e escreve (RLS).
Views: `v_correcao`, `v_desempenho_assunto`.

## Como rodar
Abra `docs/index.html` num servidor estático (por exemplo `python -m http.server` dentro de `docs/`) ou publique no GitHub Pages / Vercel.
A chave usada no código é a *publishable* do Supabase, feita para o navegador; a segurança vem do RLS. Nunca coloque a chave `service_role` aqui.

## Adicionar novas provas
1. Extrair as questões e o gabarito da apostila.
2. Classificar por bloco, disciplina e assunto (mesma taxonomia da prova 47).
3. Gerar o SQL de carga como em `tools/build_data.py` e aplicar no Supabase.

## Limites conhecidos
- Gabarito carregado só da Prova 47. A apostila não traz gabarito das demais provas.
- Assuntos marcados "(revisar)" na prova 47 foram classificados pelo enunciado parcial.
- Questões 1–10 (Português) estão com assunto genérico.

## Publicar (GitHub Pages)
Settings > Pages > Source: *Deploy from a branch* > Branch `main` e pasta `/docs`.
