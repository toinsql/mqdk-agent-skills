# Integração com animação e VFX

Quando disponíveis, use `minecraft-neoforge-animation` para rig, Blockbench, GeckoLib 4, PAL e primeira/terceira pessoa. Use `minecraft-neoforge-vfx` para atlas, HUD, partículas, bloom, material e receitas de efeitos. Ambas são skills pessoais para 1.21.1. Recursos do Atlas e laboratório podem ficar fora do projeto atual. Confirme os caminhos reais antes de usá-los e aproveite as referências internas quando os recursos locais estiverem ausentes.

Entregue à skill visual a intenção, evento autoritativo, âncora, sequência por tick, câmera, material, orçamento de instâncias e dependências que o mod já utiliza. O resultado volta como recursos, pontos de hook, nomes dos clipes, curva, semântica de cancelamento e cenas a capturar. Use `mc-game-feel` para verificar timing perceptível e `mc-quality-assurance` para cruzar câmera, cliente observador e servidor. Confirme se um cliente que começa a rastrear a entidade no meio do efeito deve receber a fase corrente.

Quando uma dessas skills estiver ausente, mantenha o pipeline nativo e apresente a prova do comportamento. Use bibliotecas externas somente se houver ganho de autoria, qualidade ou desempenho mensurável para o recurso em questão.
