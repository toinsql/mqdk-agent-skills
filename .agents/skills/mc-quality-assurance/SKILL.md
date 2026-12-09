---
name: mc-quality-assurance
description: Prove qualidade de mods Minecraft com verificações estáticas, Gradle, cenários reproduzíveis, multiplayer, capturas e inspeção do JAR. Use para planejar e executar QA e relatar evidências verificáveis.
---

# QA de mods Minecraft

Escolha evidências pelo risco. Use JUnit para lógica pura, GameTest para estado no mundo, cliente para interfaces e percepção, e servidor dedicado com dois clientes para autoridade, persistência e observadores. Teste o pacote final separado do ambiente de desenvolvimento.

- Leia [perfil NeoForge 1.21.1](references/neoforge-1.21.1/index.md) para tarefas, assinaturas, roteiro de validação e fixtures. Preserve versões do consumidor.
- Use [cenários](templates/cenarios.json) com pré-condições, ações e resultado esperado. Cubra o caso nominal, falha pertinente, baixa taxa de quadros ou latência quando necessário, reentrada, save e restart. Controle seed, coordenadas, escala da GUI e inventário.
- Em NeoForge 1.21.1, use a [consulta local](references/neoforge-1.21.1/api.md) antes de adotar uma API incerta. Reaproveite o mesmo classpath para os sinais de versão e dependências durante o QA.
- Execute [qa.py](scripts/qa.py) para tarefas Gradle verificadas, compilação e inspeção de JAR. Para assets use `mc-asset-craft`. Para diagnóstico interativo leia [adaptadores](references/adapters.md).
- Havendo mudança visual, exija aprovação Vanilla+ pela [ficha da arte](../mc-asset-craft/templates/revisao-vanilla.md) e pelo [laboratório visual](references/neoforge-1.21.1/art-lab.md). Abra as imagens, confira âncoras e arquivos finais e devolva para correção quando forma, luz, material ou integração falharem. A compilação e a validação sintática dos assets são evidências de funcionamento. A inspeção em jogo decide a aprovação visual.
- Para cenários MCTest, spark, consultas MCDev ou testes Jupiter, abra [QA externo 1.21.1](references/neoforge-1.21.1/external-qa.md). Para testar bibliotecas de render, UI ou animação, abra [runtime externo 1.21.1](references/neoforge-1.21.1/external-runtime.md).
- Registre o comando, a configuração, o observável real, o resultado e um caminho da evidência. Use o [contrato de evidências](references/evidence.schema.json) para reunir resultados. Separe qualidade audiovisual, estabilidade funcional e limites de desempenho. Registre como `skip` os casos que faltam.
