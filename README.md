# MQDK Agent Skills

Pacote de oito skills do Minecraft Quality Development Kit (MQDK), com direção artística Vanilla+ por padrão e perfil técnico Minecraft Java 1.21.1, NeoForge 21.1.x, Java 21 e Mojang Official Mappings.

## Instalar

Requer Python 3.11+. Clone este repositório e execute a partir da pasta clonada.

No projeto atual:

~~~powershell
python scripts/skills.py install --project 'C:\Meus Mods\Demo' --dry-run
python scripts/skills.py install --project 'C:\Meus Mods\Demo'
~~~

Na conta de usuário do Codex:

~~~powershell
python scripts/skills.py install --user --dry-run
python scripts/skills.py install --user
~~~

Use o mesmo escopo em update e remove. O instalador verifica colisões e alterações locais, calcula hashes e não substitui skills externas.

## Pacotes de arte

GPT/ChatGPT dirige e critica a arte. Nano Banana 3 pinta o raster. O gerador reúne inventário versionado por ID, folhas alinhadas, máscaras, prompts, revisão localizada e ZIP para handoff manual. A prévia de API é local. [Demonstração reproduzível](fixtures/art-pack/README.md) · [Comandos e contratos](.agents/skills/mc-art-orchestrator/references/workflow.md)

## Skills incluídas

- [mc-art-orchestrator](.agents/skills/mc-art-orchestrator/SKILL.md) — entrada para criação, reforma e auditoria de arte com briefing para Nano Banana 3.
- mc-art-direction — direção artística e biblioteca curada por especialidade.
- mc-asset-craft — preparação, integração e validação de assets, incluindo revisão em jogo.
- mc-game-design — loops, progressão e balanceamento survival.
- mc-game-feel — timing, responsividade e leitura audiovisual.
- mc-knowledge-evolution — evoluir o kit a partir de evidências reproduzíveis.
- mc-quality-assurance — QA de mods, ferramentas de compatibilidade e perfil NeoForge 1.21.1.
- mc-quality-orchestrator — coordenar entregas de ponta a ponta usando as skills pertinentes.

O pacote também inclui o fixture NeoForge 1.21.1 e o laboratório visual referenciados pelas skills de QA e arte. Não contém skills de terceiros, mods-piloto, benchmarks ou dados locais do ambiente.

As dependências opcionais variam por ferramenta. Verifique a documentação da skill antes de usar Blockbench, MCTest, Pillow ou integrações externas.
