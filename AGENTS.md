# MQDK

Pacote de Agent Skills e ferramentas para Minecraft. O perfil de execução deste repositório é Java 21, Minecraft 1.21.1, NeoForge 21.1.x e Mojang Official Mappings. Preserve os pins do projeto consumidor.

- Use [README.md](README.md) para comandos e [docs/index.md](docs/index.md) para buscas.
- As skills em `.agents/skills` são a distribuição canônica. Mantenha as regras universais independentes da API e os detalhes da plataforma no perfil em `mc-quality-assurance/references/neoforge-1.21.1`.
- Reutilize as skills Minecraft instaladas para implementação. Preserve as originais e documente lacunas que justifiquem complementos.
- Use `mc-art-orchestrator` para criar, reformar ou auditar arte. GPT/ChatGPT dirige e critica. Nano Banana 3 pinta raster autoral. Vanilla+ é a direção padrão e a direção explícita do usuário prevalece. Abra duas âncoras do Minecraft 1.21.1 e a biblioteca antes do briefing. Use a ficha de `mc-asset-craft` para conferir forma, luz, material e encaixe, validar o PNG final e apresentar capturas de cada família em uso.
- Execute `uv run --no-project --with-requirements requirements-test.txt python -m unittest discover -s tests -v` após mudanças nas ferramentas. Use `uv run --no-project python evals/run.py` para avaliar seleção de skills ou comparar evidências de uso.
- Trabalhe com cópias descartáveis de mods de teste. Guarde logs e dados locais em `.mqdk-work` ou em diretórios temporários. Mantenha assets de terceiros e ferramentas de depuração fora dos produtos.
- Caso uma assinatura importe para a mudança, confira o jar e o código da versão resolvida. Registre o comando e o resultado dos testes executados. Atualize o changelog quando houver mudança de comportamento.
