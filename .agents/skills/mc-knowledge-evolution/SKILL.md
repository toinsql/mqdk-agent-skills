---
name: mc-knowledge-evolution
description: Evolua o MQDK depois de falhas reproduzíveis, tarefas repetidas ou regressões de skills. Use para converter evidência de projetos em testes, utilitários ou referências específicas da versão.
---

# Evolução baseada em evidências

Registre a reprodução mínima, versões reais, sintoma, causa demonstrada e correção. Identifique o limite de aplicação com um exemplo que deve passar e, quando possível, um que deve falhar. Use o escopo do projeto até confirmar que a mesma condição se aplica a outro contexto.

- Para erro reproduzível, prefira um teste, uma fixture e uma mensagem com ação verificável. Para trabalho mecânico repetido, reaproveite ferramentas e escolha um script com entradas e saídas explícitas. Para uma decisão de versão, registre o pin, evidência do JAR e fonte.
- Mude a skill apenas quando a decisão precisa aparecer durante seu fluxo. Mantenha uma fonte canônica e elimine documentação redundante.
- Antes de propagar, compare a mesma tarefa com e sem a mudança. Meça critérios atendidos, chamadas que falharam, correções, tokens e tempo quando disponíveis. Registre comandos e artefatos junto ao resultado e use o changelog para mudanças reutilizáveis. Deixe o que for experimental restrito a quem escolher experimentar.
- Use projetos de desenvolvimento para corrigir a skill e tarefas inéditas para medir o efeito. Na revisão seguinte, retire ou mova para fora da rota padrão orientações substituídas por um teste ou sem benefício demonstrado em uso repetido. Preserve a reprodução e a decisão no histórico.
