import json
G1="C B A E D A D C B B".split(); G2="B A D A B C C E C D".split()
G3="""C D B E C A B A B D E D A E D A A E B D C D C E C D B A E C A B A C B E D C B E A A D C A D D A E E""".split()
gab=G1+G2+G3
assert len(gab)==70
PT="Língua Portuguesa"; EN="Língua Inglesa"
tax={}
for n in range(1,11): tax[n]=("Conhecimentos Gerais",PT,"Interpretação e gramática (geral)")
for n in range(11,21): tax[n]=("Conhecimentos Gerais",EN,"Compreensão de texto e vocabulário")
E="Conhecimentos Específicos"
spec={
21:("Logística e Cadeia de Suprimentos","Efeito chicote"),
22:("Gestão de Estoques","Ponto de ressuprimento e estoque de segurança"),
23:("Engenharia Econômica","VPL e fluxo de caixa"),
24:("Logística e Cadeia de Suprimentos","Seleção de modal/serviço de transporte (revisar)"),
25:("Ergonomia e Segurança do Trabalho","Ergonomia e posto de trabalho"),
26:("Logística e Cadeia de Suprimentos","Localização e projeto de rede de terminais"),
27:("Logística e Cadeia de Suprimentos","Consolidação de cargas"),
28:("Custos e Decisão","Margem de contribuição e capacidade ociosa"),
29:("Engenharia Econômica","Análise de sensibilidade"),
30:("Gestão Ambiental e Sustentabilidade","Avaliação de projeto com impacto ambiental"),
31:("Licitações e Contratos","Impedimento e conflito de interesses (Lei 13.303)"),
32:("Estatística e Probabilidade","Teorema de Bayes"),
33:("Pesquisa Operacional","Mix de produção com recurso restritivo"),
34:("Gestão Ambiental e Sustentabilidade","Indicadores de ecoeficiência"),
35:("Organização do Trabalho","Polivalência e flexibilidade da mão de obra"),
36:("Ergonomia e Segurança do Trabalho","Hierarquia de controle de riscos"),
37:("Gestão de Projetos","Controle de mudanças de escopo"),
38:("Gestão da Inovação","Governança de portfólio de projetos"),
39:("Desenvolvimento de Produto","Mudança de projeto e engenharia de valor"),
40:("Estratégia","Indicadores de desempenho e BSC"),
41:("Desenvolvimento de Produto","Revisão de projeto"),
42:("Estratégia","Recursos e capacidades da empresa"),
43:("Gestão de Projetos","Rede de atividades e caminho crítico"),
44:("Gestão da Inovação","Inovação aberta"),
45:("Gestão da Inovação","Ciclo de vida da tecnologia e limites da melhoria incremental"),
46:("Estatística e Probabilidade","Séries temporais e médias"),
47:("Estatística e Probabilidade","Distribuições de probabilidade"),
48:("Licitações e Contratos","LC 123/2006 e empate ficto"),
49:("Licitações e Contratos","Conceitos da Lei 13.303"),
50:("Engenharia Econômica","Seleção de projetos e orçamento de capital (revisar)"),
51:("Licitações e Contratos","Licitação de obras (Lei 13.303)"),
52:("Teoria da Decisão","Valor Monetário Esperado (VME)"),
53:("Teoria da Decisão","Decisões programadas e não programadas"),
54:("Estratégia","Matriz importância-desempenho"),
55:("Gestão por Processos","BPM CBOK: ciclo de vida"),
56:("Qualidade","Capacidade do processo (Cp e Cpk)"),
57:("Organização do Trabalho","Administração científica"),
58:("Gestão da Informação","Qualidade de dados"),
59:("Confiabilidade e Manutenção","Taxa de falhas e vida útil"),
60:("Organização do Trabalho","Estudo de tempos e tempo-padrão"),
61:("Planejamento e Controle da Produção","S&OP"),
62:("Confiabilidade e Manutenção","CMMS e EAM"),
63:("Gestão do Conhecimento","Modelo SECI"),
64:("Planejamento e Controle da Produção","Eficiência, utilização e OEE"),
65:("Tecnologia da Informação","Computação em nuvem"),
66:("Gestão de Estoques","Revisão periódica"),
67:("Licitações e Contratos","Fiscalização de contratos"),
68:("Organização do Trabalho","Estruturas e arranjos organizacionais (revisar)"),
69:("Confiabilidade e Manutenção","Gestão de ativos"),
70:("Arranjo Físico","Projeto de layout e posto de trabalho"),
}
for n,(d,a) in spec.items(): tax[n]=(E,d,a)
prova={"codigo":"TRANSPETRO-2026.4-P47","banca":"Cesgranrio","orgao":"Transpetro","cargo":"Profissional Transpetro Nível Superior Júnior - Ênfase 19 Engenharia de Produção","ano":2026,"nome":"Transpetro 2026.4 - Prova 47 (Eng. Produção)","tipo_questao":"abcde","total_questoes":70,"gabarito_oficial":True,"fonte":"Apostila CESGRANRIO Eng. Produção, gabarito oficial de 11/08/2026"}
qs=[{"numero":n,"bloco":tax[n][0],"disciplina":tax[n][1],"assunto":tax[n][2],"gabarito":gab[n-1]} for n in range(1,71)]
json.dump({"provas":[prova],"questoes":{prova["codigo"]:qs}},open("docs/catalogo.json","w"),ensure_ascii=False,indent=1)
def q(s): return "'"+s.replace("'","''")+"'"
sql=["-- Carga inicial: Transpetro 2026.4 Prova 47. Rode depois do schema.sql.",
"insert into public.provas (codigo,banca,orgao,cargo,ano,nome,tipo_questao,total_questoes,gabarito_oficial,fonte) values ("+",".join([q(prova[k]) if isinstance(prova[k],str) else str(prova[k]).lower() for k in ["codigo","banca","orgao","cargo","ano","nome","tipo_questao","total_questoes","gabarito_oficial","fonte"]])+") on conflict (codigo) do nothing;",
"insert into public.questoes (prova_id,numero,bloco,disciplina,assunto,gabarito) select p.id,v.numero,v.bloco,v.disciplina,v.assunto,v.gabarito from public.provas p, (values"]
sql.append(",\n".join(f"({x['numero']},{q(x['bloco'])},{q(x['disciplina'])},{q(x['assunto'])},{q(x['gabarito'])})" for x in qs))
sql.append(") as v(numero,bloco,disciplina,assunto,gabarito) where p.codigo='TRANSPETRO-2026.4-P47' on conflict (prova_id,numero) do nothing;")
sql.append("insert into public.edital_topicos (edital,bloco,disciplina,assunto) select distinct 'Transpetro 2026.4 - Ênfase 19',bloco,disciplina,assunto from public.questoes q join public.provas p on p.id=q.prova_id where p.codigo='TRANSPETRO-2026.4-P47' on conflict do nothing;")
open("supabase/seed_prova47.sql","w").write("\n".join(sql)+"\n")
print(len(qs),"ok")
